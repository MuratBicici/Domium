"""The menu without a window and without Windows."""

import json
import time
from pathlib import Path

import pytest
from fake import FakeBackend, ago
from iumkit.i18n import I18n

from domium import system
from domium.menu import SCENES, Menu, known_folders, module_command

HERE = Path(__file__).resolve().parents[1] / "src" / "domium"
APPS = [("Visual Studio Code", "VSC"), ("Spotify", "SpotifyAB.Spotify"), ("Steam", "C:\\Steam\\steam.exe"), ("Paint", "Microsoft.Paint!App"),
        ("Firefox", "Firefox"), ("Discord", "Discord"), ("Notepad", "Notepad"), ("Hesap Makinesi", "Calc")]
SEED = {"vsc": 90, "firefox": 80, "spotifyab.spotify": 50, "discord": 40, "calc": 30, "notepad": 20, "microsoft.paint!app": 10}


def wait(qt, until, seconds=3.0):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        qt.processEvents()
        if until():
            return True
        time.sleep(0.005)
    return False


class Neighbour:
    def __init__(self):
        self.done = []

    def handle(self, command):
        self.done.append(("handle", command))

    def search_for(self, text):
        self.done.append(("search_for", text))


@pytest.fixture
def make(qt, tmp_path):
    made = []

    def build(neighbours=None, modules=(), gallery=None, **backend):
        fake = FakeBackend(apps=backend.pop("apps", APPS), seed=backend.pop("seed", SEED), **backend)
        menu = Menu(I18n(HERE / "lang", "tr"), tmp_path / "data", backend=fake, neighbour=lambda i: (neighbours or {}).get(i),
                    modules=lambda: list(modules), gallery=gallery)
        made.append(menu)
        assert wait(qt, lambda: menu._apps)
        return menu, fake

    yield build
    for menu in made:
        menu.stop()


def keys(rows):
    return [r["key"] for r in rows.rows]


def test_a_shortcut_file_gives_its_target():
    def link(path: str, folder: bool) -> bytes:
        wide = path.encode("utf-16-le") + b"\0\0"
        header = bytearray(76)
        header[0:4] = (0x4C).to_bytes(4, "little")
        header[20:24] = (2).to_bytes(4, "little")                         # it has link info
        header[24:28] = (0x10 if folder else 0x20).to_bytes(4, "little")  # a folder, or a file
        info = bytearray(36)
        info[4:8] = (36).to_bytes(4, "little")                            # a header that has the wide paths
        info[8:12] = (1).to_bytes(4, "little")                            # a local path
        info[16:20] = (36).to_bytes(4, "little")
        info[28:32] = (36).to_bytes(4, "little")                          # the wide path, right after the header
        info[32:36] = (36 + len(wide) - 2).to_bytes(4, "little")          # an empty suffix
        info[0:4] = (len(info) + len(wide)).to_bytes(4, "little")
        return bytes(header + info + wide)

    assert system.shortcut_target(link("C:\\Users\\m\\Belgeler\\rapor.pdf", False)) == ("C:\\Users\\m\\Belgeler\\rapor.pdf", False)
    assert system.shortcut_target(link("D:\\Projeler", True)) == ("D:\\Projeler", True)
    assert system.shortcut_target(b"not a shortcut") is None


def test_the_users_own_folders_come_first():
    folders = known_folders()
    assert [f["glyph"] for f in folders] == ["home", "download", "documents", "pictures"]
    assert all(Path(f["path"]).is_absolute() for f in folders)


def test_until_apps_are_pinned_the_most_started_ones_stand_in(make):
    menu, _ = make()
    assert keys(menu.pinned) == ["VSC", "Firefox", "SpotifyAB.Spotify", "Discord", "Calc", "Notepad"]
    assert menu.pinned.rows[0]["name"] == "Visual Studio Code"
    menu.togglePin("Notepad")  # the first change makes the list the user's own
    menu.togglePin("Microsoft.Paint!App")
    assert keys(menu.pinned) == ["VSC", "Firefox", "SpotifyAB.Spotify", "Discord", "Calc", "Microsoft.Paint!App"]
    menu.reorder("app", ["Microsoft.Paint!App", "VSC"])
    assert keys(menu.pinned)[:2] == ["Microsoft.Paint!App", "VSC"]
    saved = json.loads((menu.folder / "menu.json").read_text(encoding="utf-8"))
    assert saved["apps"][0] == "Microsoft.Paint!App"


def test_every_app_can_be_found_and_pinned_from_its_page(make):
    menu, _ = make()
    menu.lookFor("")
    assert keys(menu.everything)[:2] == ["Discord", "Firefox"]
    assert len(menu.everything.rows) == len(APPS)
    menu.lookFor("hesap")
    assert keys(menu.everything) == ["Calc"] and menu.everything.rows[0]["pinnedHere"]
    menu.togglePin("Calc")
    assert not menu.everything.rows[0]["pinnedHere"] and "Calc" not in keys(menu.pinned)


def test_folders_are_added_ordered_browsed_and_removed(make, qt, tmp_path):
    inside = str(tmp_path / "Projects")
    menu, fake = make(folders={inside: [(inside + "\\ium", ago(100), True), (inside + "\\notes.txt", ago(4000), False)]})
    start = len(menu.folders.rows)
    from PySide6.QtCore import QUrl

    menu.addFolder(QUrl.fromLocalFile(inside))
    menu.addFolder(QUrl.fromLocalFile(inside))  # once is enough
    assert len(menu.folders.rows) == start + 1 and menu.folders.rows[-1]["name"] == "Projects"
    menu.reorder("folder", [str(Path(inside))])
    assert menu.folders.rows[0]["key"] == str(Path(inside))
    menu.browse(inside, "")
    assert wait(qt, lambda: len(menu.contents.rows) == 2)
    assert menu.state["pathName"] == "Projects"
    assert [r["name"] for r in menu.contents.rows] == ["ium", "notes.txt"] and menu.contents.rows[0]["folder"]
    assert menu.contents.rows[0]["when"] == "1 dk önce"
    menu.browse("C:\\nowhere", "")
    assert wait(qt, lambda: menu.state["empty"])
    menu.removeFolder(str(Path(inside)))
    assert len(menu.folders.rows) == start
    fake.picked = "C:\\Picked"
    menu.pickFolder()
    assert wait(qt, lambda: menu.folders.rows[-1]["key"] == "C:\\Picked")


def test_recent_files_and_the_state_when_it_opens(make, qt):
    menu, _ = make(recent=[("C:\\a\\rapor.pdf", ago(30)), ("C:\\a\\foto.png", ago(90000))], battery=True)
    menu.opening()
    assert wait(qt, lambda: menu.state["recentRead"])
    assert [r["name"] for r in menu.recent.rows] == ["rapor.pdf", "foto.png"]
    assert menu.recent.rows[0]["when"] == "az önce"
    assert menu.recent.rows[1]["picture"].startswith("thumb|C:\\a\\foto.png|")
    assert menu.state["battery"] and menu.state["greeting"] in ("İyi geceler", "Günaydın", "İyi günler", "İyi akşamlar")
    assert not menu.state["search"] and not menu.state["wallpapers"]


def test_opening_things_closes_the_menu_and_power_waits_for_it(make):
    menu, fake = make()
    closings = []
    menu.closing.connect(lambda: closings.append(1))
    menu.open("C:\\a\\rapor.pdf")
    menu.openApp("SpotifyAB.Spotify")
    menu.openSystem("settings")
    menu.openSystem("tasks")
    assert fake.done == [("open", "C:\\a\\rapor.pdf"), ("open", "shell:AppsFolder\\SpotifyAB.Spotify"), ("open", "ms-settings:"), ("run", ["taskmgr.exe"])]
    menu.power("shutdown")
    assert ("power", "shutdown") not in fake.done  # not while the window is still on the screen
    menu.closed()
    assert fake.done[-1] == ("power", "shutdown")
    menu.power("format c:")
    menu.closed()
    assert fake.done[-1] == ("power", "shutdown") and len(closings) == 5


def test_typing_hands_over_to_the_search_and_the_wallpapers_open_where_they_run(make):
    questium, tapetium = Neighbour(), Neighbour()
    menu, fake = make(neighbours={"questium": questium, "tapetium": tapetium})
    menu.opening()
    assert menu.state["search"] and menu.state["wallpapers"]
    menu.typed("s")             # at once, while the menu closes...
    menu.typed("t")             # ...and the keys that still come here go on, with the ones before them
    menu.erase()
    menu.typed("p")
    assert questium.done == [("search_for", "s"), ("search_for", "st"), ("search_for", "s"), ("search_for", "sp")]
    menu.closed()
    menu.opening()              # the next time it starts afresh
    menu.typed("a")
    assert questium.done[-1] == ("search_for", "a")
    questium.done.clear()
    menu.wallpapers()
    menu.closed()
    assert tapetium.done == [("handle", "show")]
    entries = [{"id": "tapetium", "name": "Tapetium", "executable": "C:\\ium\\.venv\\Scripts\\pythonw.exe"}]
    menu, fake = make(modules=entries)
    menu.opening()
    assert menu.state["wallpapers"] and not menu.state["search"]
    menu.typed("s")  # without the search nothing happens
    menu.wallpapers()
    assert fake.done == [("run", ["C:\\ium\\.venv\\Scripts\\pythonw.exe", "-m", "tapetium"])]
    assert module_command({"id": "x", "executable": "C:\\X\\X.exe"}) == ["C:\\X\\X.exe"]


def test_the_scene_is_kept_and_turns_round(make):
    menu, _ = make()
    menu.pickScene(len(SCENES) + 2)
    assert menu.scene == 2
    assert json.loads((menu.folder / "menu.json").read_text(encoding="utf-8"))["scene"] == SCENES[2]


def test_the_gallerys_menu_is_taken_over_once_and_left_alone(make, tmp_path):
    gallery = tmp_path / "baslangic.json"
    text = json.dumps({"klasorler": [{"yol": "C:\\Users\\m", "ad": "Kullanıcı", "glif": "x"}, {"yol": "D:\\Duvar", "ad": "Duvar kağıtları", "glif": "y"}],
                       "uygulamalar": ["Steam-id", "VSC"], "sahne": "yagmur"}, ensure_ascii=False)
    gallery.write_text(text, encoding="utf-8")
    menu, _ = make(gallery=gallery)
    assert [r["name"] for r in menu.folders.rows] == ["Kullanıcı", "Duvar kağıtları"]
    assert keys(menu.pinned) == ["VSC"]  # an app that is no longer installed is left out
    assert SCENES[menu.scene] == "rain"
    assert gallery.read_text(encoding="utf-8") == text
    menu.removeFolder("D:\\Duvar")
    menu, _ = make(gallery=gallery)  # its own file wins from now on
    assert [r["name"] for r in menu.folders.rows] == ["Kullanıcı"]


def test_both_language_files_have_the_same_texts():
    en, tr = (json.loads((HERE / "lang" / f"{n}.json").read_text(encoding="utf-8")) for n in ("en", "tr"))
    assert set(en) == set(tr) and set(en["scenes"]) == set(tr["scenes"]) == set(SCENES)


def test_every_scene_is_there_with_its_source():
    for scene in SCENES:
        assert (HERE / "scenes" / f"{scene}.qsb").stat().st_size > 10000
        assert "void main()" in (HERE / "scenes" / "source" / f"{scene}.frag").read_text(encoding="utf-8")


def test_the_manifest_can_be_hosted_and_brings_its_bar_button():
    import importlib

    from iumkit.manifest import Manifest

    manifest = Manifest.load(HERE / "module.json")
    module_name, _, class_name = manifest.entry.partition(":")
    assert getattr(importlib.import_module(module_name), class_name).__name__ == "Domium"
    assert [(p.id, p.capsule, p.order) for p in manifest.bar] == [("button", "left", 5)]


def test_only_the_windows_key_on_its_own_is_taken():
    from domium.winkey import MASK, VK_LWIN, VK_RWIN, Taps

    sent, taps = [], []
    keys = Taps(sent.append, lambda: taps.append(1))
    assert keys.key(VK_LWIN, True) is False      # its press goes on to Windows
    assert keys.key(VK_LWIN, True) is False      # held down: the press repeats
    assert keys.key(VK_LWIN, False) is True      # its release is held back...
    assert sent == [[(MASK, False), (MASK, True), (VK_LWIN, True)]] and taps == [1]  # ...and sent again after a key that means nothing
    keys.key(VK_RWIN, True)
    keys.key(0x45, True)                          # Win+E
    keys.key(0x45, False)
    assert keys.key(VK_RWIN, False) is False and len(taps) == 1
    keys.key(0x41, True)                          # a key held before the Windows key does not count against it
    keys.key(VK_LWIN, True)
    keys.key(0x41, False)
    assert keys.key(VK_LWIN, False) is True and len(taps) == 2
    assert keys.key(VK_LWIN, False) is False      # a release without its press is left alone


def test_the_menu_opens_along_the_left_or_at_the_foot_in_the_middle():
    from PySide6.QtCore import QRect

    from domium.main import place

    screen = QRect(0, 36, 1707, 1031)
    assert place(screen, "left") == (QRect(0, 36, 420, 1031), {"place": "left"})
    assert place(screen, "bottom") == (QRect(643, 36, 420, 1031), {"place": "bottom"})
    assert place(screen, "anything")[1] == {"place": "bottom"}


class FakeHelper:
    """A helper process that says its lines, then waits until its input ends, as the real one does."""

    def __init__(self, lines):
        import threading

        self._ended = threading.Event()
        self._lines = lines
        self.stdin = self
        self.closed = False
        self.code = None

    @property
    def stdout(self):
        yield from (line + "\n" for line in self._lines)
        self._ended.wait(5)

    def close(self):
        self.closed = True
        self._ended.set()

    def wait(self, timeout=None):
        self._ended.wait(timeout)
        self.code = 0
        return 0

    def poll(self):
        return self.code

    def kill(self):
        self.code = -9


def test_the_windows_key_helper_is_started_and_stopped(qt):
    from domium.main import WinKey

    started = []

    def start():
        started.append(FakeHelper(["ready", "tap"]))
        return started[-1]

    keys = WinKey(start)
    taps = []
    keys.tapped.connect(lambda: taps.append(1))
    keys.use(False)
    assert started == []
    keys.use(True)
    assert wait(qt, lambda: taps == [1]) and len(started) == 1
    keys.use(False)
    assert started[0].closed                      # its input ends: it stops
    keys.stop()


@pytest.mark.skipif(__import__("sys").platform != "win32", reason="Windows only")
def test_the_real_helper_sets_its_hook_and_lets_it_go():
    """Holds the keyboard hook for a moment only; it opens nothing and sends no keys unless the Windows key is pressed meanwhile."""
    import subprocess
    import sys

    helper = subprocess.Popen([sys.executable, "-I", str(HERE / "winkey.py")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    assert helper.stdout.readline().strip() == "ready"
    helper.stdin.close()
    assert helper.wait(5) == 0
