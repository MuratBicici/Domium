# Domium

A start menu for Windows. Part of the ium family; runs on its own or inside Corium, where its 家 button opens it from the bar.

- **A moving cover** with a greeting: six scenes drawn by the graphics card in the theme's colours (click it or turn the wheel to
  change the scene). On battery a still gradient stands in, so the graphics card can sleep.
- **Folders**: your home, Downloads, Documents and Pictures to begin with. A click opens one, a right click looks inside it
  without leaving the menu; "Add" puts any folder in. Drag them into the order you like.
- **Apps**: the ones you start most, until you pin your own. Drag to reorder, right-click for the cross that unpins.
  The "+" tile opens every app: a click starts one, the button at its end pins or unpins it.
- **Recent files**, when Windows keeps them (Settings › Personalisation › Start › "Show recently opened items").
- Windows' **Settings**, **Task Manager** and **About**; **Lock**, and **Sleep**, **Restart**, **Shut down**, which go only when held
  for a moment.
- With Questium in the same Corium, typing a letter hands it over to the search box. With Tapetium installed, the button in the
  cover's corner opens the wallpapers.

The first time, the menu of the author's YASB gallery (`baslangic.json`) is taken over if it is there; that file is only read.

Open it with Ctrl+Alt+D, from its tray icon, or with `domium --show`. It opens in the middle at the foot of the screen, or along
the left edge (Settings › Where it opens).

**The Windows key** can open it too (Settings, off to begin with): a press of the Windows key on its own then opens Domium instead
of Windows' Start menu, while Win+E, Win+R and the other shortcuts stay as they are. A small helper process (`winkey.py`, no Qt)
watches the key with a low-level keyboard hook, so the keyboard never waits for the menu. While a window running as
administrator is in front, Windows keeps that key from the helper and its own menu opens.

## Installing it

Windows 10 (1809) or later, 64-bit. With [Corium](https://github.com/MuratBicici/Corium), add Domium from Corium's list; that is the smallest download.
On its own: download `Domium-<version>-setup.exe` from the latest release and open it; no administrator rights are needed.
The files are not signed, so Windows may say that it does not know the publisher. The portable zip runs from any folder and keeps its data there.

## Settings and updates

Where the menu opens, the recent files, and the Windows key. Alone, the settings also hold the shortcut, the language, the look of the ium family (dark or light, the wallpaper's colours or your
own) and the updates; inside Corium those last two are in Corium's settings.

An installed Domium looks once a day on GitHub for a new version and changes over while its window is closed. The settings can turn that into a question, or off.
It is a plain download: nothing about you or your computer is sent. Run from source, it looks for nothing.

## Development

    py -3.12 -m venv .venv
    .venv\Scripts\pip install -e ..\iumkit -e .[dev]
    .venv\Scripts\python -m domium --show
    .venv\Scripts\python -m pytest -q
    .venv\Scripts\pyinstaller --noconfirm packaging\domium.spec

The tests use a made-up Windows: they open nothing, read no folders and switch nothing off. One test sets the real keyboard
hook for a moment and lets it go.
The scenes are compiled shaders; `scenes/source` has their GLSL text and how to compile them again.

MIT licence. See THIRD_PARTY.md for the software in the released files and the methods adapted from YASB.
