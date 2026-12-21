"""Domium's Windows-key helper: a press of the Windows key on its own opens Domium instead of Windows' Start menu.

It runs in a process of its own, without Qt: Windows waits for a keyboard hook before every key goes on, and removes a hook
that keeps it waiting. Python busy elsewhere in the same process would hold up every key on the computer.

How: a low-level keyboard hook (WH_KEYBOARD_LL) watches the Windows keys. When one is let go with no other key pressed since it
went down, that release is held back and sent again after an unassigned key (0xE8): Windows then takes it for a shortcut
like Win+E and opens no menu, and the helper writes "tap". Win+E, Win+R, Win+X and the others are left as they are.
Keys sent by programs (our own included) are passed on untouched. A window running as administrator in front keeps its keys
from the hook: there the Windows key opens Windows' own menu.

Lines written: "ready" once the hook is in place, "tap" for every press, "error <text>" when it cannot start.
The end of the input stops the helper.

python -I winkey.py
"""

import ctypes
import queue
import sys
import threading
from ctypes import wintypes

WH_KEYBOARD_LL = 13
WM_KEYDOWN, WM_KEYUP, WM_SYSKEYDOWN, WM_SYSKEYUP, WM_QUIT = 0x100, 0x101, 0x104, 0x105, 0x12
VK_LWIN, VK_RWIN = 0x5B, 0x5C
MASK = 0xE8                       # a key code Windows gives to nothing
LLKHF_INJECTED = 0x10
INPUT_KEYBOARD = 1
KEYEVENTF_EXTENDEDKEY, KEYEVENTF_KEYUP = 0x1, 0x2
WINDOWS_KEYS = (VK_LWIN, VK_RWIN)


class Taps:
    """Decides, key by key, whether a Windows key was pressed on its own. `send(keys)` sends (key code, up) pairs."""

    def __init__(self, send, tapped) -> None:
        self.send, self.tapped = send, tapped
        self.held = 0          # the Windows key that is down
        self.other = False     # another key went down since

    def key(self, code: int, down: bool) -> bool:
        """True when this key is to be held back."""
        if code in WINDOWS_KEYS:
            if down:
                if not self.held:  # a key held down repeats its press: only the first one counts
                    self.held, self.other = code, False
                return False
            alone = self.held and not self.other
            self.held = 0
            if alone:
                self.send([(MASK, False), (MASK, True), (code, True)])
                self.tapped()
                return True
            return False
        if down and self.held:
            self.other = True
        return False


def main(argv=None) -> int:
    if sys.platform != "win32":
        print("error only on Windows", flush=True)
        return 1
    user = ctypes.WinDLL("user32", use_last_error=True)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)

    class KBDLLHOOKSTRUCT(ctypes.Structure):
        _fields_ = (("vkCode", wintypes.DWORD), ("scanCode", wintypes.DWORD), ("flags", wintypes.DWORD), ("time", wintypes.DWORD),
                    ("dwExtraInfo", ctypes.c_size_t))

    class KEYBDINPUT(ctypes.Structure):
        _fields_ = (("wVk", wintypes.WORD), ("wScan", wintypes.WORD), ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD),
                    ("dwExtraInfo", ctypes.c_size_t))

    class MOUSEINPUT(ctypes.Structure):  # only so the union has Windows' size
        _fields_ = (("dx", wintypes.LONG), ("dy", wintypes.LONG), ("mouseData", wintypes.DWORD), ("dwFlags", wintypes.DWORD),
                    ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t))

    class INPUT(ctypes.Structure):
        class _U(ctypes.Union):
            _fields_ = (("ki", KEYBDINPUT), ("mi", MOUSEINPUT))
        _anonymous_ = ("u",)
        _fields_ = (("type", wintypes.DWORD), ("u", _U))

    HOOKPROC = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM)
    user.SetWindowsHookExW.argtypes = (ctypes.c_int, HOOKPROC, wintypes.HINSTANCE, wintypes.DWORD)
    user.SetWindowsHookExW.restype = wintypes.HHOOK
    user.CallNextHookEx.argtypes = (wintypes.HHOOK, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM)
    user.CallNextHookEx.restype = ctypes.c_ssize_t
    user.UnhookWindowsHookEx.argtypes = (wintypes.HHOOK,)
    user.SendInput.argtypes = (wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int)
    user.GetMessageW.argtypes = (ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT)
    user.PostThreadMessageW.argtypes = (wintypes.DWORD, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
    kernel.GetModuleHandleW.restype = wintypes.HMODULE

    lines: queue.Queue[str | None] = queue.Queue()

    def write() -> None:  # off the hook's thread: a slow reader must never hold up a key
        while (line := lines.get()) is not None:
            try:
                sys.stdout.write(line + "\n")
                sys.stdout.flush()
            except (OSError, ValueError):
                return

    def send(keys) -> None:
        events = (INPUT * len(keys))()
        for event, (code, up) in zip(events, keys, strict=True):
            event.type = INPUT_KEYBOARD
            event.ki.wVk = code
            event.ki.dwFlags = (KEYEVENTF_KEYUP if up else 0) | (KEYEVENTF_EXTENDEDKEY if code in WINDOWS_KEYS else 0)
        user.SendInput(len(keys), events, ctypes.sizeof(INPUT))

    taps = Taps(send, lambda: lines.put("tap"))

    @HOOKPROC
    def hook(code, wparam, lparam):
        if code == 0 and wparam in (WM_KEYDOWN, WM_KEYUP, WM_SYSKEYDOWN, WM_SYSKEYUP):
            key = ctypes.cast(lparam, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
            if not key.flags & LLKHF_INJECTED and taps.key(key.vkCode, wparam in (WM_KEYDOWN, WM_SYSKEYDOWN)):
                return 1
        return user.CallNextHookEx(None, code, wparam, lparam)

    threading.Thread(target=write, daemon=True, name="lines").start()
    handle = user.SetWindowsHookExW(WH_KEYBOARD_LL, hook, kernel.GetModuleHandleW(None), 0)
    if not handle:
        lines.put(f"error the keyboard hook could not be set ({ctypes.get_last_error()})")
        lines.put(None)
        return 1
    own = kernel.GetCurrentThreadId()

    def read() -> None:  # the end of the input: whoever started us has gone
        for _line in sys.stdin:
            pass
        user.PostThreadMessageW(own, WM_QUIT, 0, 0)

    threading.Thread(target=read, daemon=True, name="input").start()
    lines.put("ready")
    message = wintypes.MSG()
    while user.GetMessageW(ctypes.byref(message), None, 0, 0) > 0:
        user.TranslateMessage(ctypes.byref(message))
        user.DispatchMessageW(ctypes.byref(message))
    user.UnhookWindowsHookEx(handle)
    return 0


if __name__ == "__main__":
    sys.exit(main())
