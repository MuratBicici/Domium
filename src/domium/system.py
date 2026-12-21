"""The Windows side of the menu: the apps, the recent files, a folder's contents, pictures, battery and power.

Calls that use COM run on Domium's own single-threaded worker threads, never on Qt's. The app list and the pictures are
asked of Windows as YASB does it (see THIRD_PARTY.md); the code is ours.
"""

import codecs
import ctypes
import logging
import os
import stat
import struct
import subprocess
import sys
import threading
import zlib
from pathlib import Path
from typing import ClassVar

log = logging.getLogger("domium")
RECENT = 4
_com_lock = threading.Lock()


def com(sta: bool = False) -> None:
    """Opens COM on the calling thread. comtypes sets up only the thread that imports it first, with the flags it finds then."""
    with _com_lock:
        first = "comtypes" not in sys.modules
        if first:
            sys.coinit_flags = 2 if sta else 0
        import comtypes

        if not first:
            comtypes.CoInitializeEx(2 if sta else 0)


def png(bgra: bytes, width: int, height: int) -> bytes:
    """Premultiplied BGRA rows, top first, to a PNG (straight alpha). No alpha at all means opaque. Qt is not used on this thread."""
    rgba = bytearray(len(bgra))
    opaque = not any(bgra[3::4])
    for i in range(0, len(bgra), 4):
        b, g, r, a = bgra[i:i + 4]
        if opaque:
            a = 255
        elif 0 < a < 255:
            r, g, b = (min(255, c * 255 // a) for c in (r, g, b))
        rgba[i:i + 4] = (r, g, b, a)
    rows = b"".join(b"\0" + bytes(rgba[y * width * 4:(y + 1) * width * 4]) for y in range(height))

    def chunk(kind: bytes, body: bytes) -> bytes:
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows, 6)) + chunk(b"IEND", b"")


def shell_picture(name: str, size: int = 64, icon_only: bool = True) -> tuple[bytes, int, int] | None:
    """BGRA pixels of a shell item's icon, or of a picture file's thumbnail (IShellItemImageFactory), or None."""
    from ctypes import wintypes as w

    import comtypes
    from comtypes import COMMETHOD, GUID, HRESULT

    class SIZE(ctypes.Structure):
        _fields_ = [("cx", ctypes.c_long), ("cy", ctypes.c_long)]

    class IShellItemImageFactory(comtypes.IUnknown):
        _iid_ = GUID("{BCC18B79-BA16-442F-80C4-8A59C30C463B}")
        _methods_: ClassVar[list] = [COMMETHOD([], HRESULT, "GetImage", (["in"], SIZE, "size"), (["in"], ctypes.c_int, "flags"), (["out"], ctypes.POINTER(w.HBITMAP), "bitmap"))]

    class BITMAP(ctypes.Structure):
        _fields_ = [("type", ctypes.c_long), ("width", ctypes.c_long), ("height", ctypes.c_long), ("stride", ctypes.c_long),
                    ("planes", w.WORD), ("bits_per_pixel", w.WORD), ("bits", ctypes.c_void_p)]

    class BITMAPINFOHEADER(ctypes.Structure):
        _fields_ = [("size", w.DWORD), ("width", ctypes.c_long), ("height", ctypes.c_long), ("planes", w.WORD), ("bit_count", w.WORD),
                    ("compression", w.DWORD), ("image_size", w.DWORD), ("x", ctypes.c_long), ("y", ctypes.c_long), ("used", w.DWORD), ("important", w.DWORD),
                    ("colors", w.DWORD * 3)]  # room for the colour table GetDIBits may write after the header

    shell, gdi, user = ctypes.WinDLL("shell32"), ctypes.WinDLL("gdi32"), ctypes.WinDLL("user32")
    shell.SHCreateItemFromParsingName.argtypes = [w.LPCWSTR, ctypes.c_void_p, ctypes.POINTER(GUID), ctypes.POINTER(ctypes.POINTER(IShellItemImageFactory))]
    shell.SHCreateItemFromParsingName.restype = ctypes.c_long
    gdi.GetObjectW.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p]
    gdi.GetDIBits.argtypes = [w.HDC, w.HBITMAP, w.UINT, w.UINT, ctypes.c_void_p, ctypes.c_void_p, w.UINT]
    gdi.DeleteObject.argtypes = [w.HANDLE]
    user.GetDC.argtypes, user.GetDC.restype = [w.HWND], w.HDC
    user.ReleaseDC.argtypes = [w.HWND, w.HDC]
    factory = ctypes.POINTER(IShellItemImageFactory)()
    if shell.SHCreateItemFromParsingName(name, None, ctypes.byref(IShellItemImageFactory._iid_), ctypes.byref(factory)) or not factory:
        return None
    bitmap = factory.GetImage(SIZE(size, size), 4 if icon_only else 0)  # SIIGBF_ICONONLY
    if not bitmap:
        return None
    dc = user.GetDC(None)
    try:
        b = BITMAP()
        if not gdi.GetObjectW(bitmap, ctypes.sizeof(b), ctypes.byref(b)) or not 0 < b.width <= 1024 or not 0 < abs(b.height) <= 1024:
            return None
        width, height = b.width, abs(b.height)
        header = BITMAPINFOHEADER(size=40, width=width, height=-height, planes=1, bit_count=32)
        pixels = ctypes.create_string_buffer(width * height * 4)
        if not gdi.GetDIBits(dc, bitmap, 0, height, pixels, ctypes.byref(header), 0):
            return None
        return pixels.raw, width, height
    finally:
        user.ReleaseDC(None, dc)
        gdi.DeleteObject(bitmap)



def apps() -> list[tuple[str, str]]:
    """(name, app id) of everything in the Start menu's app list, packaged apps included. On a single-threaded COM thread."""
    import comtypes.client

    com(sta=True)
    shell = comtypes.client.CreateObject("Shell.Application", dynamic=True)
    return [(item.Name, item.Path) for item in shell.NameSpace("shell:AppsFolder").Items()]


def usage_seed() -> dict[str, int]:
    """How often Windows saw each program started (UserAssist), so the search is not empty on the first day."""
    import winreg

    key_path = r"Software\Microsoft\Windows\CurrentVersion\Explorer\UserAssist\{CEBFF5CD-ACE2-4F4F-9178-9926F41749EA}\Count"
    found = {}
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path) as key:
            for i in range(winreg.QueryInfoKey(key)[1]):
                name, data, _ = winreg.EnumValue(key, i)
                if isinstance(data, bytes) and len(data) >= 8:
                    count = int.from_bytes(data[4:8], "little")
                    if 0 < count < 100000:
                        found[codecs.decode(name, "rot13").lower()] = count
    except OSError:
        pass
    return found


def power(kind: str) -> None:
    if kind == "lock":
        ctypes.windll.user32.LockWorkStation()
    elif kind == "sleep":
        ctypes.windll.powrprof.SetSuspendState(0, 0, 0)
    elif kind in ("restart", "shutdown"):
        subprocess.Popen(["shutdown.exe", "/r" if kind == "restart" else "/s", "/t", "0"], creationflags=0x08000000)  # CREATE_NO_WINDOW


def shortcut_target(data: bytes) -> tuple[str, bool] | None:
    """The contents of a .lnk file -> (target path, is a folder). None for shortcuts that are not to a local file or folder."""
    try:
        if struct.unpack_from("<I", data, 0)[0] != 0x4C:
            return None
        flags, attributes = struct.unpack_from("<II", data, 20)
        at = 76
        if flags & 1:  # an item id list
            at += 2 + struct.unpack_from("<H", data, at)[0]
        if not flags & 2:  # no link info: not a file
            return None
        _, header, info, _, local, _, suffix = struct.unpack_from("<7I", data, at)
        if not info & 1:  # only a network path
            return None

        def narrow(offset: int) -> str:
            return data[at + offset:data.index(b"\0", at + offset)].decode("mbcs" if sys.platform == "win32" else "cp1254", "replace")

        def wide(offset: int) -> str:
            end = at + offset
            while data[end:end + 2] not in (b"\0\0", b""):
                end += 2
            return data[at + offset:end].decode("utf-16-le", "replace")

        if header >= 0x24:
            a, b = struct.unpack_from("<II", data, at + 28)
            path = wide(a) + wide(b)
        else:
            path = narrow(local) + narrow(suffix)
        return (path, bool(attributes & 0x10)) if path else None
    except (struct.error, ValueError, IndexError):
        return None


def recent_files(most: int = RECENT) -> list[tuple[str, float]]:
    """[(path, when it was opened)] from Windows' "Recent" list: only files that are still there, the newest first."""
    try:
        links = sorted(((e.stat().st_mtime, e.path) for e in os.scandir(Path(os.environ["APPDATA"], "Microsoft", "Windows", "Recent"))
                        if e.name.lower().endswith(".lnk")), reverse=True)
    except (OSError, KeyError) as error:
        log.info("The recent files could not be read: %s", error)
        return []
    found, seen = [], set()
    for when, link in links[:80]:
        try:
            target = shortcut_target(Path(link).read_bytes())
        except OSError:
            continue
        if target is None or target[1] or target[0].startswith("\\\\") or target[0].lower() in seen or not os.path.isfile(target[0]):
            continue
        seen.add(target[0].lower())
        found.append((target[0], when))
        if len(found) == most:
            break
    return found


def folder_contents(path: str, most: int = 60) -> list[tuple[str, float, bool]] | None:
    """[(path, changed, is a folder)], the newest first, hidden and system files left out. None when it cannot be read."""
    found = []
    try:
        with os.scandir(path) as entries:
            for entry in entries:
                try:
                    info = entry.stat()
                    if getattr(info, "st_file_attributes", 0) & (stat.FILE_ATTRIBUTE_HIDDEN | stat.FILE_ATTRIBUTE_SYSTEM) or entry.name.startswith("."):
                        continue
                    found.append((entry.path, info.st_mtime, entry.is_dir()))
                except OSError:
                    continue
    except OSError as error:
        log.info("The folder could not be read: %s", error)
        return None
    return sorted(found, key=lambda f: -f[1])[:most]


def on_battery() -> bool:
    """True when the computer runs on its battery: the cover then stays still, so the graphics card can sleep."""
    if sys.platform != "win32":
        return False

    class Status(ctypes.Structure):
        _fields_: ClassVar[list] = [("ac", ctypes.c_byte), ("flag", ctypes.c_byte), ("percent", ctypes.c_byte), ("saver", ctypes.c_byte),
                                    ("left", ctypes.c_ulong), ("full", ctypes.c_ulong)]

    status = Status()
    return bool(ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(status))) and status.ac == 0


def pick_folder(title: str) -> str:
    """Windows' old folder picker, for when the new one cannot open. Waits for the user: run it on a thread of its own."""
    import comtypes.client

    com(sta=True)
    chosen = comtypes.client.CreateObject("Shell.Application", dynamic=True).BrowseForFolder(0, title, 0x51, 0)
    return chosen.Self.Path if chosen else ""


class Backend:
    """Everything the menu asks of Windows, in one place, so the tests can put a stand-in here."""

    apps = staticmethod(apps)
    usage_seed = staticmethod(usage_seed)
    recent_files = staticmethod(recent_files)
    folder_contents = staticmethod(folder_contents)
    on_battery = staticmethod(on_battery)
    pick_folder = staticmethod(pick_folder)

    @staticmethod
    def picture(name: str, icon_only: bool = True) -> bytes | None:
        data = shell_picture(name, 64, icon_only)
        return png(*data) if data else None

    @staticmethod
    def open(target: str) -> None:
        _let_front()
        _later(lambda: os.startfile(target))

    @staticmethod
    def run(arguments: list[str]) -> None:
        _let_front()
        _later(lambda: subprocess.Popen(arguments))

    @staticmethod
    def power(kind: str) -> None:
        power(kind)


def _let_front() -> None:
    if sys.platform == "win32":
        ctypes.windll.user32.AllowSetForegroundWindow(0xFFFFFFFF)  # ASFW_ANY: what we open may come to the front


def _later(job) -> None:
    """Opening a program can take a while: never on Qt's thread."""
    def run() -> None:
        try:
            job()
        except OSError as error:
            log.warning("Could not open it: %s", error)

    threading.Thread(target=run, daemon=True, name="Questium open").start()
