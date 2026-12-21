"""Puts the engine, the menu, the Windows-key helper and the window together."""

import logging
import subprocess
import sys
import threading
from pathlib import Path
from typing import ClassVar

from iumkit.manifest import Manifest
from iumkit.module import Module, run
from iumkit.paths import module_root
from PySide6.QtCore import QObject, QRect, QTimer, Signal, Slot
from PySide6.QtGui import QCursor, QGuiApplication

from .menu import Menu

HERE = Path(__file__).resolve().parent
log = logging.getLogger("domium")
TRIES = 3            # a helper that keeps stopping is given up after this many starts
TRY_AGAIN = 5000     # ms
WIDTH = 420
GALLERY = Path.home() / ".config" / "yasb" / "galeri" / "baslangic.json"  # the menu Domium grew from; read once, never written


def place(screen: QRect, position: str = "bottom") -> tuple[QRect, dict]:
    """The free part of the screen, its whole height: along its left edge, or in the middle with the card at its foot."""
    width = min(WIDTH, screen.width())
    left = screen.left() if position == "left" else screen.left() + (screen.width() - width) // 2
    return QRect(left, screen.top(), width, screen.height()), {"place": "left" if position == "left" else "bottom"}


class WinKey(QObject):
    """The Windows-key helper (winkey.py) as a process, while the setting is on. `tapped` comes on this thread."""

    tapped = Signal()
    _line = Signal(str)

    def __init__(self, start=None) -> None:
        super().__init__()
        self._start = start or self._process
        self._process_now = None
        self._wanted = False
        self._tries = 0
        self._line.connect(self._took)
        self._again = QTimer(self, singleShot=True, interval=TRY_AGAIN)
        self._again.timeout.connect(self._open)

    @staticmethod
    def _process():
        command = [sys.executable, "--win-key"] if getattr(sys, "frozen", False) else [sys.executable, "-I", str(HERE / "winkey.py")]
        return subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8",
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

    def use(self, on: bool) -> None:
        self._wanted, self._tries = on, 0
        self._again.stop()
        self._close()
        if on:
            self._open()

    def _open(self) -> None:
        if not self._wanted or self._process_now is not None:
            return
        self._tries += 1
        try:
            process = self._start()
        except OSError as error:
            log.warning("The Windows-key helper could not be started: %s", error)
            return
        self._process_now = process

        def read() -> None:
            for line in process.stdout:
                self._line.emit(line.strip())
            self._line.emit(f"stopped {process.wait()}")

        threading.Thread(target=read, daemon=True, name="Domium Windows key").start()

    def _took(self, line: str) -> None:
        if line == "tap":
            self.tapped.emit()
        elif line == "ready":
            log.info("The Windows key opens Domium")
        elif line.startswith(("error", "stopped")):
            log.warning("Windows-key helper: %s", line)
            if line.startswith("stopped") and self._process_now is not None and self._process_now.poll() is not None:
                self._process_now = None
                if self._wanted and self._tries < TRIES:
                    self._again.start()

    def _close(self) -> None:
        process, self._process_now = self._process_now, None
        if process is None:
            return
        try:
            process.stdin.close()  # its input ends: it lets the hook go and stops
            process.wait(2)
        except (OSError, subprocess.TimeoutExpired):
            process.kill()

    def stop(self) -> None:
        self._wanted = False
        self._again.stop()
        self._close()


class Domium(Module):
    defaults: ClassVar[dict] = {"shortcut": "ctrl+alt+d", "position": "bottom", "win_key": False}

    def __init__(self, qt, manifest=None, folder=HERE, host=None, backend=None, gallery=GALLERY, win_key=None) -> None:
        super().__init__(qt, manifest or Manifest.load(HERE / "module.json"), folder, host=host)
        self.menu = Menu(self.i18n, module_root(self.manifest.id), backend=backend, neighbour=self.neighbour, gallery=gallery)
        self.menu.closing.connect(self._close)
        self.win_key = WinKey(win_key)
        self.win_key.tapped.connect(self._tapped)
        self.settings.changed.connect(self._setting)
        if sys.platform == "win32" or win_key is not None:
            self.win_key.use(bool(self.settings.get("win_key")))

    def _setting(self, key: str) -> None:
        if key == "win_key":
            self.win_key.use(bool(self.settings.get("win_key")))

    def _tapped(self) -> None:
        self.handle("show")

    def context(self):
        return {"menu": self.menu, "domium": self}

    def area(self, command: str):
        point = self.anchor.center() if self.anchor is not None else QCursor.pos()
        screen = QGuiApplication.screenAt(point) or QGuiApplication.primaryScreen()
        if command != "settings":
            self.menu.opening()
        return place(screen.availableGeometry(), self.settings.get("position"))

    def _close(self) -> None:
        if self.window and self.window.isVisible():
            self.window.call("dismiss")

    @Slot()
    def closed(self) -> None:
        super().closed()
        self.menu.closed()

    def stop(self) -> None:
        self.win_key.stop()
        self.menu.stop()
        super().stop()


def main() -> int:
    return run(Domium, HERE)
