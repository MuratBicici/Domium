import sys

if "--win-key" in sys.argv:  # the Windows-key helper, started by the program itself (see domium/winkey.py)
    from domium.winkey import main as watch_win_key

    sys.exit(watch_win_key())

from domium.main import main

sys.exit(main())
