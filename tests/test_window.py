"""Domium's menu and bar button inside a host, on Qt's offscreen platform, with a made-up Windows: nothing is opened or switched off."""

import json
import os
import subprocess
import sys
import textwrap
from pathlib import Path

SCRIPT = """
    import json, sys, time
    from pathlib import Path
    import iumkit
    import iumkit.outside
    from PySide6.QtCore import Property, QObject, QPoint, QPointF, Qt, QUrl, qInstallMessageHandler
    from PySide6.QtGui import QGuiApplication
    from PySide6.QtQml import QQmlComponent, QQmlContext, QQmlEngine
    from PySide6.QtQuick import QQuickWindow
    from PySide6.QtTest import QTest
    app = QGuiApplication([])
    warnings = []
    qInstallMessageHandler(lambda kind, where, text: warnings.append(text))
    sys.path.insert(0, sys.argv[1])
    iumkit.outside.OutsideClicks.start = lambda self: None  # it reads the real mouse: a click on the real screen would close this window
    from fake import FakeBackend, ago
    from iumkit.theme import Theme
    from domium.main import HERE, Domium

    class Questium:
        def __init__(self):
            self.typed = []
        def search_for(self, text):
            self.typed.append(text)

    questium = Questium()

    class Host:
        theme = Theme()
        def neighbour(self, module_id):
            return questium if module_id == "questium" else None

    def events(seconds):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            app.processEvents()

    def tree(item):
        yield item
        for child in item.childItems():
            yield from tree(child)

    apps = [("Visual Studio Code", "VSC"), ("Spotify", "Spotify"), ("Steam", "Steam"), ("Paint", "Paint")]
    fake = FakeBackend(apps=apps, seed={"vsc": 90, "spotify": 50, "steam": 30}, recent=[("C:\\\\a\\\\rapor.pdf", ago(30))])
    module = Domium(app, host=Host(), backend=fake, gallery=None)
    downloads = module.menu.folders.rows[1]["key"]  # the user's own Downloads folder; its contents are made up
    fake.folders = {downloads: [(downloads + "\\\\setup.exe", ago(100), False)]}
    module.settings.set("language", "tr")
    events(0.5)
"""


def run(tmp_path, body: str, tall: int = 0) -> dict:
    script = tmp_path / "offscreen.py"
    script.write_text(textwrap.dedent(SCRIPT) + textwrap.dedent(body), encoding="utf-8")
    env = {**os.environ, "QT_QPA_PLATFORM": "offscreen", "IUM_HOME": str(tmp_path / "ium"), "PYTHONIOENCODING": "utf-8"}
    if tall:  # Qt finds the file only by a path without a drive letter
        (tmp_path / "screen.json").write_text(json.dumps({"screens": [{"name": "one", "x": 0, "y": 0, "width": 1280, "height": tall, "logicalDpi": 96, "logicalBaseDpi": 96, "dpr": 1}]}))
        env["QT_QPA_PLATFORM"] = "offscreen:configfile=screen.json"
    done = subprocess.run([sys.executable, str(script), str(Path(__file__).parent)], cwd=tmp_path, env=env, capture_output=True, text=True, encoding="utf-8", timeout=90, check=False)
    assert done.returncode == 0, done.stderr
    result = json.loads(done.stdout.strip().splitlines()[-1])
    assert result.pop("warnings") == [], done.stdout
    return result


def test_the_menu(tmp_path):
    result = run(tmp_path, """
        module.handle("show")
        events(1.6)
        root = module.window.root()
        window = root.window()
        named = lambda name: [i for i in tree(root) if i.objectName() == name and i.isVisible()]
        starting = lambda text: [i.objectName() for i in tree(root) if i.objectName().startswith(text) and i.isVisible()]
        centre = lambda item: item.mapToScene(QPointF(item.width() / 2, item.height() / 2)).toPoint()
        click = lambda item, button=Qt.MouseButton.LeftButton: QTest.mouseClick(window, button, Qt.KeyboardModifier.NoModifier, centre(item))
        result = {"apps": starting("app "), "folders": len(starting("folder ")), "name": bool(named("name")[0].property("text"))}

        click(named("app Spotify")[0])  # opens it; the menu closes
        events(0.6)
        result["opened"] = list(fake.done)
        result["closed"] = not module.window.isVisible()

        module.handle("show")
        events(1.6)
        a, b = named("app VSC")[0], named("app Steam")[0]  # VSC is dragged onto Steam's place
        start, end = centre(a), centre(b)  # where Steam is now: it moves aside while VSC is dragged
        QTest.mousePress(window, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, start)
        for step in range(1, 11):
            QTest.mouseMove(window, QPoint(start.x() + (end.x() - start.x()) * step // 10, start.y()))
            events(0.03)
        QTest.mouseRelease(window, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, end)
        events(0.5)
        result["order"] = list(module.menu.pinnedOrder)

        click(named("folder " + downloads)[0], Qt.MouseButton.RightButton)  # its contents, inside the menu
        events(0.8)
        result["contents"] = root.property("page"), module.menu.contents.rows[0]["name"]
        QTest.keyClick(window, Qt.Key.Key_Escape)
        events(0.5)
        result["back"] = root.property("page")

        click(named("app add")[0])  # every app
        events(0.6)
        result["all"] = starting("appRow ")
        click(named("pin Paint")[0])
        events(0.3)
        result["pinned"] = list(module.menu.pinnedOrder)
        QTest.keyClick(window, Qt.Key.Key_Escape)
        events(0.5)

        held = named("power shutdown")[0]
        QTest.mousePress(window, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, centre(held))
        events(0.3)
        QTest.mouseRelease(window, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, centre(held))  # let go too soon
        events(0.6)
        result["not_off"] = module.window.isVisible() and not any(d[0] == "power" for d in fake.done)
        QTest.mousePress(window, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, centre(held))
        events(1.4)
        result["off"] = fake.done[-1]
        QTest.mouseRelease(window, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, centre(held))
        events(0.2)

        module.handle("show")
        events(1.6)
        QTest.keyClick(window, "s")  # the search takes over at once...
        QTest.keyClick(window, "p")  # ...and keys typed quickly while the menu closes are not lost
        QTest.keyClick(window, Qt.Key.Key_Space)
        QTest.keyClick(window, "o")
        events(0.6)
        result["typed"] = questium.typed, module.window.isVisible()

        module.handle("show")
        events(1.6)
        click(named("gearButton")[0])
        events(0.4)
        result["settings"] = root.property("panel")
        QTest.keyClick(window, Qt.Key.Key_Escape)
        events(0.3)
        result["settings_back"] = root.property("panel"), module.window.isVisible()

        card = named("card")[0]  # at the foot of the screen, in the middle
        result["bottom"] = [round(card.x() + card.width() / 2 - root.width() / 2), round(root.height() - card.y() - card.height())]
        module.window.call("dismiss")
        events(0.5)
        module.handle("settings")
        events(1.0)
        click(named("position left")[0])
        events(0.2)
        result["position"] = module.settings.get("position")
        result["switch"] = len(named("switch win_key"))
        module.window.call("dismiss")
        events(0.5)
        module.handle("show")
        events(1.6)
        card = named("card")[0]
        result["left"] = [round(card.x()), round(card.y())]
        module.window.call("dismiss")
        events(0.5)

        class Helper:  # the setting starts the helper; this one only says "ready"
            import io
            stdout, stdin = ["ready"], io.StringIO()
            def wait(self, timeout=None): return 0
            def poll(self): return 0
            def kill(self): pass
        helpers = []
        module.win_key._start = lambda: helpers.append(Helper()) or helpers[-1]
        module.settings.write("win_key", True)
        events(0.2)
        result["helper"] = len(helpers)
        module.settings.write("win_key", False)
        result["helper_closed"] = module.win_key._process_now is None and not module.win_key._again.isActive()  # none runs, none waits to start
        result["warnings"] = [w for w in warnings if "qml" in w.lower() or "binding" in w.lower() or "undefined" in w.lower() or "shader" in w.lower()]
        module.stop()
        print(json.dumps(result, ensure_ascii=False))
    """)
    assert result["apps"] == ["app add", "app VSC", "app Spotify", "app Steam"], result
    assert result["folders"] == 5 and result["name"]  # four of the user's own folders and "Add"
    assert result["opened"] == [["open", "shell:AppsFolder\\Spotify"]] and result["closed"], result
    assert result["order"] == ["Spotify", "Steam", "VSC"], result
    assert result["contents"] == ["folder", "setup.exe"] and result["back"] == "", result
    assert result["all"] == ["appRow Paint", "appRow Spotify", "appRow Steam", "appRow VSC"], result
    assert result["pinned"] == ["Spotify", "Steam", "VSC", "Paint"], result
    assert result["not_off"] and result["off"] == ["power", "shutdown"], result
    assert result["typed"] == [["s", "sp", "sp ", "sp o"], False], result
    assert result["settings"] == "settings" and result["settings_back"] == ["", True], result
    assert result["bottom"] == [0, 10], result
    assert result["position"] == "left" and result["switch"] == 1 and result["left"] == [10, 8], result
    assert result["helper"] == 1 and result["helper_closed"], result


def test_on_a_short_screen_the_power_buttons_stay_in_sight(tmp_path):
    result = run(tmp_path, """
        module.handle("show")
        events(1.8)
        root = module.window.root()
        def named(name): return next(i for i in tree(root) if i.objectName() == name)
        def lower(item): return item.mapToScene(QPointF(0, item.height())).y()
        card, power, foot, first = named("card"), named("power shutdown"), named("foot"), named("first")
        result = {"below": lower(card) - lower(power), "over": foot.mapToScene(QPointF(0, 0)).y() - lower(first), "scrolls": first.property("contentHeight") > first.height() + 1}
        result["warnings"] = [w for w in warnings if "qml" in w.lower()]
        module.stop()
        print(json.dumps(result))
    """, tall=560)
    assert result == {"below": 15, "over": 8, "scrolls": True}


def test_the_bar_button_opens_the_menu_under_it(tmp_path):
    result = run(tmp_path, """
        class Bar(QObject):
            height = Property(int, lambda self: 28, constant=True)

        bar = Bar()
        opened = []
        module.open_at = lambda command, anchor: opened.append([command, anchor.x(), anchor.width()])
        engine = QQmlEngine()
        engine.addImportPath(str(Path(iumkit.__file__).parent / "qml"))
        context = QQmlContext(engine.rootContext())
        for name, value in {**module.piece_context(), "bar": bar}.items():
            context.setContextProperty(name, value)
        component = QQmlComponent(engine, QUrl.fromLocalFile(str(HERE / module.manifest.bar[0].qml)))
        piece = component.create(context)
        if piece is None:
            raise SystemExit(component.errorString())
        window = QQuickWindow()
        window.resize(200, 36)
        piece.setParentItem(window.contentItem())
        window.show()
        events(0.4)
        QTest.mouseClick(window, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, QPoint(15, 14))
        events(0.2)
        result = {"opened": opened, "width": piece.implicitWidth(), "warnings": [w for w in warnings if "qml" in w.lower()]}
        module.stop()
        print(json.dumps(result))
    """)
    assert [(c, w) for c, _x, w in result["opened"]] == [("show", 30)] and result["width"] == 30, result
