"""What the menu shows and does: the folders, the pinned apps, every app, the recent files, a folder's contents, the cover.

Windows is asked on worker threads; the answers come back through a signal. Saved in menu.json: the folders, the pinned
apps and the cover's scene.
"""

import hashlib
import json
import logging
import os
import sys
import threading
import time
from pathlib import Path

from iumkit import registry
from PySide6.QtCore import Property, QAbstractListModel, QByteArray, QDateTime, QLocale, QModelIndex, QObject, QStandardPaths, Qt, QUrl, Signal, Slot

from .match import fold

log = logging.getLogger("domium")
SCENES = ("sakura", "rain", "stars", "sunset", "fireflies", "snow")
GALLERY_SCENES = {"sakura": "sakura", "yagmur": "rain", "yildiz": "stars", "deniz": "sunset", "orman": "fireflies", "kar": "snow"}
SYSTEM = {"settings": "ms-settings:", "tasks": "taskmgr.exe", "about": "ms-settings:about"}
DEFAULT_APPS = 6
PICTURE_FILES = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".heic"}
OWN_ICONS = {".exe", ".lnk", ".ico", ".url", ".appref-ms"}


class Rows(QAbstractListModel):
    """A list for QML whose rows are moved, changed and taken out one by one, so it animates instead of being rebuilt."""

    def __init__(self, roles: tuple[str, ...]) -> None:
        super().__init__()
        self.roles, self.rows = roles, []

    def roleNames(self):
        return {Qt.ItemDataRole.UserRole + i: QByteArray(role.encode()) for i, role in enumerate(self.roles)}

    def rowCount(self, parent=QModelIndex()):  # noqa: B008
        return 0 if parent.isValid() else len(self.rows)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or not 0 <= index.row() < len(self.rows):
            return None
        number = role - Qt.ItemDataRole.UserRole
        return self.rows[index.row()].get(self.roles[number], "") if 0 <= number < len(self.roles) else None

    def apply(self, rows: list[dict]) -> None:
        wanted = {r["key"] for r in rows}
        for i in reversed(range(len(self.rows))):
            if self.rows[i]["key"] not in wanted:
                self.beginRemoveRows(QModelIndex(), i, i)
                del self.rows[i]
                self.endRemoveRows()
        for i, row in enumerate(rows):
            at = next((j for j in range(i, len(self.rows)) if self.rows[j]["key"] == row["key"]), -1)
            if at < 0:
                self.beginInsertRows(QModelIndex(), i, i)
                self.rows.insert(i, row)
                self.endInsertRows()
                continue
            if at != i:
                self.beginMoveRows(QModelIndex(), at, at, QModelIndex(), i)
                self.rows.insert(i, self.rows.pop(at))
                self.endMoveRows()
            if self.rows[i] != row:
                self.rows[i] = row
                self.dataChanged.emit(self.index(i), self.index(i))

    def picture(self, key: str, url: str) -> None:
        for i, row in enumerate(self.rows):
            if row.get("picture") == key and row.get("icon") != url:
                self.rows[i] = {**row, "icon": url}
                self.dataChanged.emit(self.index(i), self.index(i))


class Pictures:
    """App icons, file icons and thumbnails, saved as PNG once, made on a thread of their own (the shell wants a single-threaded one)."""

    def __init__(self, folder: Path, make, done) -> None:
        self.folder, self.make, self.done = folder, make, done  # make(source, icon only) -> PNG bytes; done(key, url) on this thread
        self._wanted: list[tuple[str, str, bool]] = []
        self._asked: set[str] = set()
        self._wake = threading.Event()
        self._stopped = False
        self._thread: threading.Thread | None = None

    def path(self, key: str) -> Path:
        return self.folder / (hashlib.sha1(key.encode("utf-8")).hexdigest()[:16] + ".png")

    def url(self, key: str, source: str, icon_only: bool = True) -> str:
        """The picture's address if it is there; otherwise it is made and done() says when."""
        path = self.path(key)
        if path.is_file():
            return path.as_uri()
        if key not in self._asked:
            self._asked.add(key)
            self._wanted.append((key, source, icon_only))
            if self._thread is None:
                self._thread = threading.Thread(target=self._run, daemon=True, name="Domium pictures")
                self._thread.start()
            self._wake.set()
        return ""

    def stop(self) -> None:
        self._stopped = True
        self._wake.set()
        if self._thread is not None:
            self._thread.join(1.0)  # the picture being written is finished, not cut in half

    def _run(self) -> None:
        if sys.platform == "win32":
            from .system import com

            com(sta=True)
        self.folder.mkdir(parents=True, exist_ok=True)
        while not self._stopped:
            self._wake.wait()
            self._wake.clear()
            while self._wanted and not self._stopped:
                key, source, icon_only = self._wanted.pop(0)
                try:
                    data = self.make(source, icon_only)
                except Exception as error:  # noqa: BLE001  (one picture that cannot be made leaves its glyph in place)
                    log.debug("No picture for %s: %s", source, error)
                    data = None
                if data:
                    path = self.path(key)
                    path.write_bytes(data)
                    self.done(key, path.as_uri())


def known_folders() -> list[dict]:
    """The user's own folders where Windows really keeps them, even when they were moved to OneDrive."""
    where, place = QStandardPaths.writableLocation, QStandardPaths.StandardLocation
    return [{"path": os.path.normpath(where(kind)), "name": "", "glyph": glyph} for kind, glyph in (
        (place.HomeLocation, "home"), (place.DownloadLocation, "download"), (place.DocumentsLocation, "documents"),
        (place.PicturesLocation, "pictures")) if where(kind)]


def module_command(entry: dict) -> list[str]:
    """How a registered module is started on its own: a packaged one is its .exe, one from source is `python -m id`."""
    exe = entry["executable"]
    return [exe] if not Path(exe).stem.lower().startswith("python") else [exe, "-m", entry["id"]]


class Menu(QObject):
    changed = Signal()
    closing = Signal()                  # something was opened: the window closes
    _came = Signal(str, object)         # from a worker: what, the answer
    _picture_came = Signal(str, str)

    def __init__(self, i18n, folder: Path, backend=None, neighbour=None, modules=registry.installed, gallery: Path | None = None, now=time.time) -> None:
        super().__init__()
        if backend is None:
            from .system import Backend

            backend = Backend()
        self.i18n, self.folder, self.backend, self._now = i18n, folder, backend, now
        self._neighbour = neighbour or (lambda _id: None)
        self._modules = modules
        self.folders = Rows(("key", "name", "glyph", "there"))
        self.pinned = Rows(("key", "name", "icon", "picture"))
        self.recent = Rows(("key", "name", "when", "icon", "glyph", "folder", "picture"))
        self.contents = Rows(("key", "name", "when", "icon", "glyph", "folder", "picture"))
        self.everything = Rows(("key", "name", "icon", "pinnedHere", "picture"))
        self._pictures = Pictures(folder / "pictures", backend.picture, lambda key, url: self._picture_came.emit(key, url))
        self._picture_came.connect(self._take_picture)
        self._came.connect(self._arrived)
        self._state = {"greeting": "", "name": "", "path": "", "pathName": "", "empty": False, "recentRead": False, "battery": False,
                       "search": False, "wallpapers": False}
        self._apps: dict[str, str] = {}       # app id -> name
        self._seed: dict[str, int] = {}
        self._raw_recent: list = []
        self._browsing = 0                    # which folder look is the latest; an older answer is thrown away
        self._looking_for: str | None = None  # None until the "All apps" page is first opened: its icons are made only then
        self._then = None                     # what waits until the window has gone: power, or another module's window
        self._handed = ""                     # what has been typed on the menu and handed to the search
        self._saved_path = folder / "menu.json"
        saved = self._load(gallery)
        self._folders: list[dict] = saved.get("folders") or known_folders()
        self._pins: list[str] | None = saved.get("apps")  # None: not chosen yet, the most started apps stand in
        self._scene = SCENES.index(saved["scene"]) if saved.get("scene") in SCENES else 0
        threading.Thread(target=self._read_apps, daemon=True, name="Domium apps").start()
        self._arrange()

    # --- saving ---
    def _load(self, gallery: Path | None) -> dict:
        try:
            return json.loads(self._saved_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
        if gallery is None:
            return {}
        try:  # the gallery's menu, taken over once; its file is only read
            old = json.loads(gallery.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}
        taken = {"folders": [{"path": f["yol"], "name": f.get("ad", ""), "glyph": "folder"} for f in old.get("klasorler", []) if f.get("yol")] or None,
                 "apps": old.get("uygulamalar"), "scene": GALLERY_SCENES.get(old.get("sahne", ""), "sakura")}
        log.info("Took over the gallery's menu: %d folders, %d apps", len(taken["folders"] or []), len(taken["apps"] or []))
        self._save(taken)
        return taken

    def _save(self, data: dict | None = None) -> None:
        data = data or {"folders": self._folders, "apps": self._pins, "scene": SCENES[self._scene]}
        try:
            self.folder.mkdir(parents=True, exist_ok=True)
            fresh = self._saved_path.with_suffix(".new")
            fresh.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
            fresh.replace(self._saved_path)
        except OSError as error:
            log.warning("The menu could not be saved: %s", error)

    def _set(self, **values) -> None:
        state = {**self._state, **values}
        if state != self._state:
            self._state = state
            self.changed.emit()

    # --- opening ---
    def opening(self) -> None:
        self._handed = ""
        hour = time.localtime(self._now()).tm_hour
        part = "night" if hour < 6 or hour >= 22 else "morning" if hour < 12 else "day" if hour < 18 else "evening"
        name = os.environ.get("USERNAME", "")
        self._set(greeting=self.i18n.text("greeting_" + part), name=name[:1].upper() + name[1:], path="", pathName="",
                  battery=self.backend.on_battery(), search=self._neighbour("questium") is not None,
                  wallpapers=self._neighbour("tapetium") is not None or any(e["id"] == "tapetium" for e in self._modules()))
        self._arrange()
        paths = [f["path"] for f in self._folders]

        def look() -> None:
            self._came.emit("there", {p: os.path.isdir(p) for p in paths})
            self._came.emit("recent", self.backend.recent_files())

        threading.Thread(target=look, daemon=True, name="Domium look").start()

    def closed(self) -> None:
        self._browsing += 1  # a folder still being read is no longer wanted
        then, self._then = self._then, None
        if then:
            then()

    def stop(self) -> None:
        self._pictures.stop()

    def _read_apps(self) -> None:
        try:
            from .system import com

            if sys.platform == "win32":
                com(sta=True)
            self._came.emit("apps", (self.backend.apps(), self.backend.usage_seed()))
        except Exception as error:  # noqa: BLE001  (without the app list the menu still has its folders)
            log.warning("The app list could not be read: %s", error)

    def _arrived(self, what: str, answer) -> None:
        if what == "apps":
            found, self._seed = answer
            self._apps = {}
            for name, app in found:
                if name and app:
                    self._apps.setdefault(app, name)
            self._arrange()
            self._refind()
        elif what == "there":
            for f in self._folders:
                f["there"] = answer.get(f["path"], True)
            self._arrange()
        elif what == "recent":
            self._raw_recent = answer
            self._set(recentRead=True)
            self.recent.apply(self._file_rows(answer))
        elif what == "picked":
            self._add_folder(answer)
        elif what == "contents":
            number, _path, found = answer
            if number == self._browsing:
                self.contents.apply(self._file_rows(found or []))
                self._set(empty=not found)

    # --- the lists ---
    def _pins_now(self) -> list[str]:
        if self._pins is not None:
            return [p for p in self._pins if p in self._apps or not self._apps]
        ranked = sorted(self._apps, key=lambda a: -self._seed.get(a.lower(), 0))
        return [a for a in ranked if self._seed.get(a.lower())][:DEFAULT_APPS]

    def _app_row(self, app: str) -> dict:
        key = f"app|{app}"
        return {"key": app, "name": self._apps.get(app, app.rsplit("\\", 1)[-1]), "picture": key, "icon": self._pictures.url(key, "shell:AppsFolder\\" + app)}

    def _arrange(self) -> None:
        names = {"home": "home", "download": "downloads", "documents": "documents", "pictures": "pictures"}
        self.folders.apply([{"key": f["path"], "name": f.get("name") or (self.i18n.text(names[f["glyph"]]) if f.get("glyph") in names else Path(f["path"]).name or f["path"]),
                             "glyph": f.get("glyph") or "folder", "there": f.get("there", True)} for f in self._folders])
        self.pinned.apply([self._app_row(a) for a in self._pins_now()])
        self.changed.emit()

    def _file_rows(self, found) -> list[dict]:
        now = self._now()
        rows = []
        for item in found:
            path, when, folder = (*item, False)[:3]
            name = path.rstrip("\\").rpartition("\\")[2] or path
            suffix = os.path.splitext(name)[1].lower()
            row = {"key": path, "name": name, "when": self._when(when, now), "glyph": "folder" if folder else "file", "folder": folder, "icon": "", "picture": ""}
            if not folder:
                if suffix in PICTURE_FILES:
                    row["picture"] = f"thumb|{path}|{int(when)}"
                    row["icon"] = self._pictures.url(row["picture"], path, icon_only=False)
                else:
                    row["picture"] = f"file|{path}" if suffix in OWN_ICONS or not suffix else f"type|{suffix}"
                    row["icon"] = self._pictures.url(row["picture"], path)
            rows.append(row)
        return rows

    def _when(self, then: float, now: float) -> str:
        if then <= 0:  # no time was written; and Windows' clock functions refuse what lies before 1970
            return ""
        gap = max(0.0, now - then)
        if gap < 60:
            return self.i18n.text("just_now")
        if gap < 3600:
            return self.i18n.text("minutes_ago", n=int(gap // 60))
        today = time.mktime((*time.localtime(now)[:3], 0, 0, 0, 0, 0, -1))
        moment = QDateTime.fromSecsSinceEpoch(int(then))
        locale = QLocale(self.i18n.language)
        if then >= today:
            return locale.toString(moment.time(), "HH:mm")
        if then >= today - 86400:
            return self.i18n.text("yesterday", time=locale.toString(moment.time(), "HH:mm"))
        same_year = time.localtime(then).tm_year == time.localtime(now).tm_year
        return locale.toString(moment.date(), "d MMM" if same_year else "d MMM yyyy")

    def _take_picture(self, key: str, url: str) -> None:
        for rows in (self.pinned, self.recent, self.contents, self.everything):
            rows.picture(key, url)

    # --- for QML ---
    state = Property("QVariantMap", lambda self: self._state, notify=changed)
    folderRows = Property(QObject, lambda self: self.folders, constant=True)
    pinnedRows = Property(QObject, lambda self: self.pinned, constant=True)
    recentRows = Property(QObject, lambda self: self.recent, constant=True)
    contentRows = Property(QObject, lambda self: self.contents, constant=True)
    appRows = Property(QObject, lambda self: self.everything, constant=True)
    folderOrder = Property("QVariantList", lambda self: [f["path"] for f in self._folders], notify=changed)
    pinnedOrder = Property("QVariantList", lambda self: self._pins_now(), notify=changed)
    scenes = Property("QVariantList", lambda self: list(SCENES), constant=True)
    scene = Property(int, lambda self: self._scene, notify=changed)

    @Slot(int)
    def pickScene(self, number: int) -> None:
        self._scene = number % len(SCENES)
        self._save()
        self.changed.emit()

    @Slot(str, "QVariantList")
    def reorder(self, kind: str, order: list) -> None:
        place = {key: i for i, key in enumerate(order)}
        if kind == "folder":
            self._folders.sort(key=lambda f: place.get(f["path"], 999))
        else:
            self._pins = sorted(self._pins_now(), key=lambda a: place.get(a, 999))
        self._save()
        self._arrange()

    @Slot(QUrl)
    def addFolder(self, url: QUrl) -> None:
        self._add_folder(os.path.normpath(url.toLocalFile()) if url.isLocalFile() else "")

    def _add_folder(self, path: str) -> None:
        if not path or any(os.path.normcase(f["path"]) == os.path.normcase(path) for f in self._folders):
            return
        self._folders.append({"path": path, "name": "", "glyph": "folder"})
        self._save()
        self._arrange()

    @Slot()
    def pickFolder(self) -> None:
        """The other way to add a folder, when Qt's folder dialog cannot open: Windows' old picker."""
        title = self.i18n.text("pick_folder")

        def pick() -> None:
            try:
                self._came.emit("picked", self.backend.pick_folder(title))
            except Exception as error:  # noqa: BLE001  (a picker that fails only means no folder is added)
                log.warning("No folder could be picked: %s", error)

        threading.Thread(target=pick, daemon=True, name="Domium folder").start()

    @Slot(str)
    def removeFolder(self, path: str) -> None:
        """Only from the menu: the folder itself is not touched."""
        self._folders = [f for f in self._folders if f["path"] != path]
        self._save()
        self._arrange()

    @Slot(str)
    def togglePin(self, app: str) -> None:
        pins = list(self._pins_now())
        pins.remove(app) if app in pins else pins.append(app)
        self._pins = pins
        self._save()
        self._arrange()
        self._refind()

    def _refind(self) -> None:
        if self._looking_for is not None:
            self.lookFor(self._looking_for)

    @Slot(str)
    def lookFor(self, text: str) -> None:
        """The "All apps" page: every app by name, or those whose name has the text."""
        self._looking_for = text
        typed, pins = fold(text.strip()), set(self._pins_now())
        found = sorted(((fold(n), a) for a, n in self._apps.items() if typed in fold(n)), key=lambda x: (not x[0].startswith(typed), x[0]) if typed else x[0])
        self.everything.apply([{**self._app_row(a), "pinnedHere": a in pins} for _f, a in found])

    @Slot(str, str)
    def browse(self, path: str, name: str) -> None:
        """A folder's contents, inside the menu."""
        self._browsing += 1
        number = self._browsing
        self.contents.apply([])
        self._set(path=path, pathName=name or os.path.basename(path.rstrip("\\").replace("\\", "/")) or path, empty=False)
        threading.Thread(target=lambda: self._came.emit("contents", (number, path, self.backend.folder_contents(path))), daemon=True, name="Domium folder").start()

    @Slot(str)
    def open(self, path: str) -> None:
        self.backend.open(path)
        self.closing.emit()

    @Slot(str)
    def openApp(self, app: str) -> None:
        self.backend.open("shell:AppsFolder\\" + app)
        self.closing.emit()

    @Slot(str)
    def openSystem(self, what: str) -> None:
        self.backend.open(SYSTEM[what]) if what != "tasks" else self.backend.run([SYSTEM[what]])
        self.closing.emit()

    @Slot(str)
    def power(self, kind: str) -> None:
        """After the window has gone, so the screen is clean when Windows locks it or the computer sleeps."""
        if kind in ("lock", "sleep", "restart", "shutdown"):
            self._then = lambda: self.backend.power(kind)
            self.closing.emit()

    @Slot()
    def wallpapers(self) -> None:
        self._open_module("tapetium")

    @Slot(str)
    def typed(self, text: str) -> None:
        """A letter typed on the menu: the search takes over with it at once, while our window closes.

        Until the search box is in front, the keys still come here: each one is handed on with the ones before it, so no
        letter typed quickly is lost.
        """
        questium = self._neighbour("questium")
        if questium is not None:
            self._handed += text
            questium.search_for(self._handed)
            self.closing.emit()

    @Slot()
    def erase(self) -> None:
        """Backspace before the search box is in front."""
        questium = self._neighbour("questium")
        if questium is not None and self._handed:
            self._handed = self._handed[:-1]
            questium.search_for(self._handed)

    def _open_module(self, module_id: str) -> None:
        neighbour = self._neighbour(module_id)
        entry = next((e for e in self._modules() if e["id"] == module_id), None)
        if neighbour is not None:
            self._then = lambda: neighbour.handle("show")
        elif entry:
            self.backend.run(module_command(entry))
        self.closing.emit()
