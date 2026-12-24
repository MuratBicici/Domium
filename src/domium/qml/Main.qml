import QtQuick
import Ium

// Domium: the start menu. A moving cover, folders, pinned apps, recent files, and the computer's own buttons.
Item {
    id: root
    readonly property var t: i18n.t
    readonly property var c: theme.colors
    readonly property var s: menu.state
    readonly property string iconFont: ["Segoe Fluent Icons", "Segoe MDL2 Assets"].find(f => Qt.fontFamilies().indexOf(f) >= 0) || "Segoe MDL2 Assets"
    property string panel: ""                 // "" or "settings"
    property string place: "bottom"           // "bottom" or "left", set before it opens
    property bool active: false
    property real shown: 0
    property real arrival: 0
    property string page: ""                  // "", "folder" or "apps"
    property string lastPage: "folder"
    property var trail: []                    // the folders gone through, to go back up
    property real slide: 0
    property string marked: ""                // the pinned app whose cross is showing
    readonly property bool picking: !!picker.item && picker.item.visible

    Behavior on slide { id: sliding; NumberAnimation { duration: 340; easing.type: Easing.OutQuint } }
    function faded(hex, a) { const q = Qt.color(hex); return Qt.rgba(q.r, q.g, q.b, a) }
    function late(i) { const k = Math.max(0, Math.min(1, (arrival - i * 0.055) / 0.6)); return Math.pow(1 - k, 3) }

    // --- called by the window ---
    function prepare() {
        closing.stop(); shown = 0; arrival = 0; sliding.enabled = false; slide = 0; sliding.enabled = true
        page = ""; panel = ""; marked = ""; handing = false; active = true; forceActiveFocus(); opening.restart()
    }
    function dismiss() { if (!active || picking) return; active = false; opening.stop(); closing.restart() }
    function focusLost() { if (active && shown > 0.9 && !picking) dismiss() }

    function openPage(p) { lastPage = p; page = p; slide = 1; marked = "" }
    function browse(path, name) { trail = []; menu.browse(path, name); openPage("folder") }
    function back() {
        if (page === "folder" && trail.length) { const l = Array.from(trail), up = l.pop(); trail = l; menu.browse(up[0], up[1]); return }
        page = ""; slide = 0; forceActiveFocus()
    }

    ParallelAnimation {
        id: opening
        NumberAnimation { target: root; property: "shown"; to: 1; duration: 420; easing.type: Easing.OutQuint }
        NumberAnimation { target: root; property: "arrival"; from: 0; to: 1; duration: 780 }
    }
    SequentialAnimation {
        id: closing
        NumberAnimation { target: root; property: "shown"; to: 0; duration: 180; easing.type: Easing.InCubic }
        ScriptAction { script: domium.closed() }
    }
    Loader {
        id: picker
        function show() { if (item) tryIt(); else { source = "FolderPicker.qml"; if (status === Loader.Error) menu.pickFolder() } }
        function tryIt() { item.open(); if (!item.visible) menu.pickFolder() }  // when it cannot open, Windows' old picker
        onLoaded: tryIt()
        Connections { target: picker.item; ignoreUnknownSignals: true; function onAccepted() { menu.addFolder(picker.item.selectedFolder) } }
    }

    // Glyphs of Windows' own icon font, by name
    readonly property var glyphs: ({
        home: "", download: "", documents: "", pictures: "", folder: "", file: "", app: "",
        add: "", close: "", check: "", back: "", search: "", settings: "", tasks: "", about: "",
        lock: "", sleep: "", restart: "", shutdown: "", wallpapers: "", gear: ""
    })
    component Glyph: Text {
        property string name: ""
        text: root.glyphs[name] || root.glyphs.folder
        color: root.c.text
        font { family: root.iconFont; pixelSize: 16 }
        horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
    }
    component Heading: Label {
        property real order: 0
        x: 4; dim: true; opacity: 1 - root.late(order)
    }
    component Button: Rectangle {
        id: button
        property string text: ""
        property string glyph: ""
        property bool lit: false
        signal pressed()
        height: 38; radius: mouse.containsMouse ? 12 : 19
        color: lit ? (mouse.containsMouse ? root.c.accent2 : root.c.accent) : mouse.containsMouse ? root.c.hover : root.c.surface
        scale: mouse.pressed ? 0.95 : 1
        Behavior on radius { NumberAnimation { duration: 200 } }
        Behavior on color { ColorAnimation { duration: 150 } }
        Behavior on scale { NumberAnimation { duration: 200; easing.type: Easing.OutBack } }
        Row {
            anchors.centerIn: parent; spacing: 8
            Glyph { height: 20; visible: button.glyph !== ""; name: button.glyph; font.pixelSize: 14; color: button.lit ? root.c.base : root.c.accent }
            Label { height: 20; verticalAlignment: Text.AlignVCenter; visible: button.text !== ""; text: button.text; font.pixelSize: 12; color: button.lit ? root.c.base : root.c.text }
        }
        MouseArea { id: mouse; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: button.pressed() }
    }
    // Lock goes at a press; sleep, restart and shut down fill while held, so a slip does not switch the computer off
    component Power: Rectangle {
        id: power
        property string glyph
        property string kind
        property bool hold: false
        property string words
        property real fill: 0
        objectName: "power " + kind
        height: 42; radius: powerMouse.containsMouse ? 14 : 21; clip: true; color: powerMouse.containsMouse ? root.c.hover : root.c.surface
        Behavior on radius { NumberAnimation { duration: 200 } }
        Behavior on color { ColorAnimation { duration: 150 } }
        Rectangle {
            anchors.centerIn: parent; width: parent.width * power.fill; height: parent.height * power.fill
            radius: height / 2 * (1 - power.fill) + power.radius * power.fill; opacity: Math.min(1, power.fill * 5); color: root.c.accent2
        }
        Glyph { anchors.centerIn: parent; name: power.glyph; color: power.fill > 0.35 ? root.c.base : root.c.text }
        NumberAnimation { id: filling; target: power; property: "fill"; to: 1; duration: 850; easing.type: Easing.InOutSine; onFinished: menu.power(power.kind) }
        NumberAnimation { id: emptying; target: power; property: "fill"; to: 0; duration: 380; easing.type: Easing.OutCubic }
        Connections { target: root; function onActiveChanged() { if (root.active) { filling.stop(); emptying.stop(); power.fill = 0 } } }
        function letGo() { if (filling.running) { filling.stop(); emptying.restart() } }
        MouseArea {
            id: powerMouse
            anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
            onContainsMouseChanged: if (containsMouse) tip.show(power, power.words + (power.hold ? " · " + root.t.hold : "")); else tip.hide(power)
            onPressed: if (power.hold) { emptying.stop(); filling.restart() }
            onReleased: power.letGo()
            onCanceled: power.letGo()
            onClicked: if (!power.hold) menu.power(power.kind)
        }
    }
    // A grid ordered by dragging, with an add tile at its end
    component Tiles: Item {
        id: tiles
        property var rows
        property var order: []
        property string kind                   // "folder" or "app"
        property int columns: 3
        property real cellWidth: width / columns
        property real cellHeight: 78
        property real begin: 0
        property string dragged: ""
        property var trying: null              // the order being tried while dragging
        readonly property var layout: trying || order
        readonly property bool folders: kind === "folder"
        property bool plus: folders            // the tile that adds one, after the last
        signal add()
        height: Math.ceil((repeat.count + (plus ? 1 : 0)) / columns) * cellHeight
        Behavior on height { enabled: root.arrival === 1; NumberAnimation { duration: 260; easing.type: Easing.OutCubic } }
        Repeater {
            id: repeat
            model: tiles.rows
            Item {
                id: tile
                required property int index
                required property var model
                readonly property int place: { const i = tiles.layout.indexOf(model.key); return i < 0 ? index : i }
                readonly property bool moving: tiles.dragged === model.key
                readonly property bool marked: !tiles.folders && root.marked === model.key
                property real dragX: 0
                property real dragY: 0
                property bool made: false
                Component.onCompleted: made = true
                objectName: tiles.kind + " " + model.key
                width: tiles.cellWidth; height: tiles.cellHeight; z: moving ? 10 : 0
                x: moving ? dragX : (place % tiles.columns) * tiles.cellWidth
                y: moving ? dragY : Math.floor(place / tiles.columns) * tiles.cellHeight
                Behavior on x { enabled: tile.made && !tile.moving && root.active; NumberAnimation { duration: 260; easing.type: Easing.OutCubic } }
                Behavior on y { enabled: tile.made && !tile.moving && root.active; NumberAnimation { duration: 260; easing.type: Easing.OutCubic } }
                readonly property real come: 1 - root.late(tiles.begin + place * 0.35)
                opacity: come; scale: 0.8 + 0.2 * come
                Rectangle {
                    anchors { fill: parent; margins: 3 }
                    radius: tileMouse.pressed || tile.moving ? 24 : tileMouse.containsMouse ? 20 : 15
                    color: tile.moving ? root.faded(root.c.accent, 0.35) : tileMouse.containsMouse ? root.c.hover : tiles.folders ? root.faded(root.c.surface, 0.85) : root.faded(root.c.surface, 0)
                    scale: tile.moving ? 1.06 : tileMouse.pressed ? 0.95 : 1
                    Behavior on radius { NumberAnimation { duration: 180 } }
                    Behavior on color { ColorAnimation { duration: 140 } }
                    Behavior on scale { NumberAnimation { duration: 200; easing.type: Easing.OutCubic } }
                    Glyph {
                        visible: tiles.folders; anchors.horizontalCenter: parent.horizontalCenter; y: 13
                        name: tiles.folders ? tile.model.glyph : ""; font.pixelSize: 20; color: root.c.accent; opacity: tiles.folders && tile.model.there ? 1 : 0.35
                    }
                    Label {
                        visible: tiles.folders; x: 8; width: parent.width - 16; y: 44; horizontalAlignment: Text.AlignHCenter; elide: Text.ElideRight
                        text: tiles.folders ? tile.model.name : ""; font.pixelSize: 12; opacity: tiles.folders && tile.model.there ? 1 : 0.45
                    }
                    Crisp {
                        id: picture; visible: !tiles.folders; anchors.centerIn: parent; size: 30
                        source: tiles.folders ? "" : tile.model.icon; asynchronous: true; opacity: tile.marked ? 0.5 : 1
                    }
                    Glyph { visible: !tiles.folders && !picture.painted; anchors.centerIn: parent; name: "app"; font.pixelSize: 22; color: root.c.muted }
                }
                MouseArea {
                    id: tileMouse
                    anchors.fill: parent; hoverEnabled: true; preventStealing: true; cursorShape: Qt.PointingHandCursor; acceptedButtons: Qt.LeftButton | Qt.RightButton
                    property point from
                    property bool moved: false
                    onContainsMouseChanged: if (containsMouse && !tiles.folders) tip.show(tile, tile.model.name); else tip.hide(tile)
                    onPressed: e => { from = Qt.point(e.x, e.y); moved = false }
                    onPositionChanged: e => {
                        if (!pressed || !(e.buttons & Qt.LeftButton)) return
                        if (!moved && Math.abs(e.x - from.x) + Math.abs(e.y - from.y) < 9) return
                        const p = mapToItem(tiles, e.x, e.y)
                        tile.dragX = p.x - from.x; tile.dragY = p.y - from.y
                        if (!moved) { moved = true; root.marked = ""; tip.hide(tile); tiles.trying = Array.from(tiles.order); tiles.dragged = tile.model.key }
                        const column = Math.max(0, Math.min(tiles.columns - 1, Math.floor(p.x / tiles.cellWidth))), line = Math.max(0, Math.floor(p.y / tiles.cellHeight))
                        const to = Math.min(repeat.count - 1, line * tiles.columns + column)
                        if (to !== tile.place) { const l = Array.from(tiles.trying); l.splice(l.indexOf(tile.model.key), 1); l.splice(to, 0, tile.model.key); tiles.trying = l }
                    }
                    onReleased: if (moved) { const l = tiles.trying; tiles.dragged = ""; menu.reorder(tiles.kind, l); tiles.trying = null }
                    onCanceled: { tiles.dragged = ""; tiles.trying = null }
                    onClicked: e => {
                        if (moved) return
                        if (e.button === Qt.RightButton) { if (tiles.folders) root.browse(tile.model.key, tile.model.name); else root.marked = tile.marked ? "" : tile.model.key; return }
                        if (tile.marked) { root.marked = ""; return }
                        if (tiles.folders && !tile.model.there) { root.browse(tile.model.key, tile.model.name); return }
                        if (tiles.folders) menu.open(tile.model.key); else menu.openApp(tile.model.key)
                    }
                }
                Rectangle {  // unpin
                    objectName: "unpin " + tile.model.key
                    anchors { right: parent.right; top: parent.top; margins: 1 }
                    width: 22; height: 22; radius: 11; color: crossMouse.containsMouse ? root.c.text : root.c.accent2; scale: tile.marked ? 1 : 0
                    Behavior on scale { NumberAnimation { duration: 220; easing.type: Easing.OutBack } }
                    Glyph { anchors.centerIn: parent; name: "close"; font.pixelSize: 10; color: root.c.base }
                    MouseArea { id: crossMouse; anchors.fill: parent; enabled: tile.marked; hoverEnabled: enabled; cursorShape: Qt.PointingHandCursor; onClicked: { root.marked = ""; menu.togglePin(tile.model.key) } }
                }
            }
        }
        Item {
            visible: tiles.plus
            objectName: tiles.kind + " add"
            width: tiles.cellWidth; height: tiles.cellHeight
            x: (repeat.count % tiles.columns) * tiles.cellWidth; y: Math.floor(repeat.count / tiles.columns) * tiles.cellHeight
            opacity: 1 - root.late(tiles.begin + repeat.count * 0.35)
            Rectangle {
                anchors { fill: parent; margins: 3 } radius: plusMouse.containsMouse ? 20 : 15
                color: plusMouse.containsMouse ? root.c.hover : root.faded(root.c.surface, 0); border { width: 1; color: plusMouse.containsMouse ? root.c.accent : root.c.border }
                Behavior on radius { NumberAnimation { duration: 180 } }
                Behavior on color { ColorAnimation { duration: 140 } }
                Glyph { anchors.horizontalCenter: parent.horizontalCenter; y: 13; name: "add"; font.pixelSize: 15; color: root.c.muted }
                Label { anchors.horizontalCenter: parent.horizontalCenter; y: 44; text: root.t.add; font.pixelSize: 12; color: root.c.muted }
                MouseArea {
                    id: plusMouse; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                    onClicked: tiles.add()
                }
            }
        }
    }
    component FileRow: Rectangle {
        id: fileRow
        required property var model
        signal pressed()
        height: 44; radius: fileMouse.containsMouse ? 17 : 13; color: fileMouse.containsMouse ? root.c.hover : root.faded(root.c.hover, 0)
        Behavior on radius { NumberAnimation { duration: 180 } }
        Behavior on color { ColorAnimation { duration: 140 } }
        Crisp {
            id: fileIcon; x: 10; anchors.verticalCenter: parent.verticalCenter; size: 26
            source: fileRow.model.icon; fillMode: Image.PreserveAspectFit; asynchronous: true
        }
        Glyph { anchors.centerIn: fileIcon; visible: !fileIcon.painted; name: fileRow.model.glyph; font.pixelSize: 18; color: fileRow.model.folder ? root.c.accent : root.c.muted }
        Label { x: 48; width: when.x - x - 10; anchors.verticalCenter: parent.verticalCenter; text: fileRow.model.name; font.pixelSize: 13; elide: Text.ElideMiddle }
        Label { id: when; anchors { right: parent.right; rightMargin: 12; verticalCenter: parent.verticalCenter } text: fileRow.model.when; dim: true; font { pixelSize: 11; weight: Font.Normal } }
        MouseArea { id: fileMouse; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: fileRow.pressed() }
    }

    MouseArea { anchors.fill: parent; onClicked: root.dismiss() }
    Rectangle {
        id: card
        objectName: "card"
        width: 388; height: Math.min(root.height - 16, (root.panel ? settingsPage.wanted + 36 : body.height + foot.height + foot.spacing + 16))
        Behavior on height { enabled: root.arrival === 1; NumberAnimation { duration: 280; easing.type: Easing.OutCubic } }
        readonly property bool low: root.place === "bottom"  // in the middle, standing on the foot of the screen
        x: low ? (root.width - width) / 2 : 10
        y: low ? root.height - height - 10 + (1 - root.shown) * 30 : 8 - (1 - root.shown) * 30
        opacity: Math.min(1, root.shown * 1.4); scale: 0.92 + 0.08 * root.shown; transformOrigin: low ? Item.Bottom : Item.TopLeft
        radius: 26; color: root.c.base; border { width: 1; color: root.c.border }
        MouseArea { anchors.fill: parent; onClicked: root.marked = "" }
        Item {
            anchors { fill: parent; margins: 1 }
            clip: true
            opacity: root.panel ? 0 : 1; visible: opacity > 0
            Behavior on opacity { NumberAnimation { duration: 140 } }

            Edges { flick: first }
            Flickable {  // ---------- the first page ----------
                id: first
                objectName: "first"
                x: -root.slide * 90; width: parent.width; height: foot.y - foot.spacing
                opacity: 1 - root.slide; visible: opacity > 0.01; enabled: root.page === ""
                contentHeight: body.height; clip: contentHeight > height + 1; boundsBehavior: Flickable.StopAtBounds; acceptedButtons: Qt.NoButton
                Column {
                    id: body
                    width: parent.width; spacing: 8

                    Item {  // the cover
                        id: top
                        width: parent.width; height: 158
                        Cover {
                            id: cover
                            width: parent.width; height: parent.height + 30
                            running: root.active && root.page === ""; ready: root.arrival === 1; still: root.s.battery; scene: menu.scene
                        }
                        MouseArea {
                            anchors.fill: parent; cursorShape: Qt.PointingHandCursor
                            property real wheel: 0
                            onClicked: step(1)
                            onWheel: e => { wheel += e.angleDelta.y; if (Math.abs(wheel) >= 120) { step(wheel < 0 ? 1 : -1); wheel = 0 } }
                            function step(by) { root.marked = ""; menu.pickScene(menu.scene + by + menu.scenes.length); sceneName.show() }
                        }
                        Rectangle {  // the scene's name, for a moment after it changes
                            id: sceneName
                            function show() { opacity = 1; fade.restart() }
                            anchors { right: parent.right; rightMargin: 16 } y: 122
                            width: sceneText.implicitWidth + 24; height: 26; radius: 13; color: root.faded(root.c.base, 0.72); opacity: 0
                            Behavior on opacity { NumberAnimation { duration: 260 } }
                            Timer { id: fade; interval: 1500; onTriggered: sceneName.opacity = 0 }
                            Label { id: sceneText; anchors.centerIn: parent; text: root.t.scenes[menu.scenes[menu.scene]] || ""; font.pixelSize: 12; color: root.c.accent }
                        }
                        Label { x: 20; y: 96; text: root.s.greeting + ","; font.pixelSize: 14; opacity: 1 - root.late(0.6) }
                        Label {
                            objectName: "name"
                            x: 19; y: 112; text: root.s.name; font { pixelSize: 30; weight: Font.Bold }
                            opacity: 1 - root.late(0.9); transform: Translate { y: root.late(0.9) * 14 }
                        }
                        Row {
                            anchors { right: parent.right; top: parent.top; margins: 14 }
                            spacing: 6
                            Repeater {
                                model: [{ name: "wallpapers", shown: root.s.wallpapers }, { name: "gear", shown: true }]
                                Rectangle {
                                    id: corner
                                    required property var modelData
                                    objectName: modelData.name + "Button"
                                    visible: modelData.shown
                                    width: 36; height: 36; radius: cornerMouse.containsMouse ? 12 : 18; color: root.faded(root.c.base, cornerMouse.containsMouse ? 0.85 : 0.6)
                                    Behavior on radius { NumberAnimation { duration: 180 } }
                                    Glyph { anchors.centerIn: parent; name: corner.modelData.name; font.pixelSize: 15; color: cornerMouse.containsMouse ? root.c.accent : root.c.text }
                                    MouseArea {
                                        id: cornerMouse; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                                        onContainsMouseChanged: if (containsMouse) tip.show(corner, corner.modelData.name === "gear" ? root.t.settings : root.t.wallpapers); else tip.hide(corner)
                                        onClicked: if (corner.modelData.name === "gear") { root.panel = "settings"; root.forceActiveFocus() } else menu.wallpapers()
                                    }
                                }
                            }
                        }
                    }
                    Column {
                        id: main
                        x: 14; width: parent.width - 28; spacing: 8
                        Heading { order: 1; text: root.t.folders }
                        Tiles {
                            x: -3; width: parent.width + 6; kind: "folder"; rows: menu.folderRows; order: menu.folderOrder; begin: 1.2; cellHeight: 76
                            onAdd: picker.show()
                        }
                        Item {
                            width: parent.width; height: 24; opacity: 1 - root.late(2.4)
                            Label { x: 4; anchors.verticalCenter: parent.verticalCenter; dim: true; text: root.t.apps }
                            Rectangle {  // the way to every app, where one is pinned
                                objectName: "app add"
                                anchors { right: parent.right; verticalCenter: parent.verticalCenter }
                                width: allText.implicitWidth + 34; height: 24; radius: allMouse.containsMouse ? 8 : 12
                                color: allMouse.containsMouse ? root.c.hover : root.faded(root.c.hover, 0)
                                Behavior on radius { NumberAnimation { duration: 180 } }
                                Behavior on color { ColorAnimation { duration: 140 } }
                                Label { id: allText; x: 10; anchors.verticalCenter: parent.verticalCenter; text: root.t.all_apps; font.pixelSize: 12; color: root.c.accent }
                                Icon { anchors { right: parent.right; rightMargin: 6; verticalCenter: parent.verticalCenter } name: "back"; rotation: 180; size: 13; color: root.c.accent }
                                MouseArea {
                                    id: allMouse; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                                    onClicked: { search.text = ""; menu.lookFor(""); root.openPage("apps"); search.forceActiveFocus() }
                                }
                            }
                        }
                        Tiles {
                            x: -3; width: parent.width + 6; kind: "app"; rows: menu.pinnedRows; order: menu.pinnedOrder; columns: 6; begin: 2.6; cellHeight: 60
                        }
                        Heading { order: 4; text: root.t.recent; visible: settings.values.recents && root.s.recentRead && recent.count > 0 }
                        Column {
                            width: parent.width; visible: settings.values.recents && recent.count > 0
                            Repeater {
                                id: recent
                                model: menu.recentRows
                                FileRow { required property int index; width: main.width; opacity: 1 - root.late(4.2 + index * 0.4); onPressed: menu.open(model.key) }
                            }
                        }
                    }
                }
            }
            // What closes the computer is always in sight: on a short screen only what stands above it scrolls
            Column {
                id: foot
                objectName: "foot"
                x: first.x + 14; y: parent.height - height - 14; width: parent.width - 2 * 14; spacing: 8
                opacity: first.opacity; visible: first.visible; enabled: first.enabled
                Row {
                    width: parent.width; spacing: 6; opacity: 1 - root.late(5.6)
                    Button { width: (parent.width - 12) * 0.28; glyph: "settings"; text: root.t.windows_settings; onPressed: menu.openSystem("settings") }
                    Button { width: (parent.width - 12) * 0.42; glyph: "tasks"; text: root.t.task_manager; onPressed: menu.openSystem("tasks") }
                    Button { width: (parent.width - 12) * 0.30; glyph: "about"; text: root.t.about; onPressed: menu.openSystem("about") }
                }
                Row {
                    width: parent.width; spacing: 6; opacity: 1 - root.late(6.2)
                    readonly property real each: (width - 18) / 4
                    Power { width: parent.each; glyph: "lock"; kind: "lock"; words: root.t.lock }
                    Power { width: parent.each; glyph: "sleep"; kind: "sleep"; words: root.t.sleep; hold: true }
                    Power { width: parent.each; glyph: "restart"; kind: "restart"; words: root.t.restart; hold: true }
                    Power { width: parent.each; glyph: "shutdown"; kind: "shutdown"; words: root.t.shutdown; hold: true }
                }
            }

            // ---------- a folder's contents / every app ----------
            Item {
                id: second
                x: 15 + (1 - root.slide) * parent.width; y: 15; width: parent.width - 30; height: parent.height - 30
                opacity: Math.min(1, root.slide * 1.3); visible: root.slide > 0.001; enabled: root.page !== ""
                readonly property bool folder: root.lastPage === "folder"
                Pill { objectName: "backButton"; icon: "back"; implicitHeight: 40; onClicked: root.back() }
                Label {
                    x: 54; width: parent.width - 54; height: 40; verticalAlignment: Text.AlignVCenter; elide: Text.ElideMiddle
                    text: second.folder ? root.s.pathName : root.t.all_apps; font { pixelSize: 20; weight: Font.Bold }
                }

                Item {  // a folder
                    anchors { fill: parent; topMargin: 52 } visible: second.folder
                    Edges { flick: inside }
                    ListView {
                        id: inside
                        objectName: "contents"
                        anchors { fill: parent; bottomMargin: 48 } clip: true; boundsBehavior: Flickable.StopAtBounds; model: menu.contentRows
                        delegate: FileRow {
                            width: inside.width
                            onPressed: if (model.folder) { root.trail = [...root.trail, [root.s.path, root.s.pathName]]; menu.browse(model.key, model.name) } else menu.open(model.key)
                        }
                        add: Transition { NumberAnimation { property: "opacity"; from: 0; to: 1; duration: 200 } }
                    }
                    Label { anchors.centerIn: inside; visible: root.s.empty; text: root.t.folder_empty; color: root.c.muted }
                    Row {
                        anchors.bottom: parent.bottom; width: parent.width; spacing: 6
                        readonly property bool inMenu: root.trail.length === 0
                        Button { width: parent.inMenu ? (parent.width - 6) * 0.55 : parent.width; lit: true; text: root.t.open_folder; onPressed: menu.open(root.s.path) }
                        Button {
                            objectName: "removeFolder"
                            width: (parent.width - 6) * 0.45; visible: parent.inMenu; text: root.t.remove_folder
                            onPressed: { const p = root.s.path; root.back(); menu.removeFolder(p) }
                        }
                    }
                }
                Item {  // every app
                    anchors { fill: parent; topMargin: 52 } visible: !second.folder
                    Rectangle {
                        width: parent.width; height: 40; radius: 14; color: root.c.surface; border { width: 1.5; color: search.activeFocus ? root.c.accent : root.c.border }
                        Glyph { x: 14; height: parent.height; name: "search"; font.pixelSize: 13; color: root.c.muted }
                        TextInput {
                            id: search
                            objectName: "appSearch"
                            anchors { left: parent.left; leftMargin: 40; right: parent.right; rightMargin: 14; verticalCenter: parent.verticalCenter }
                            clip: true; color: root.c.text; selectionColor: root.c.accent; selectedTextColor: root.c.base; selectByMouse: true
                            font { family: "Segoe UI Variable"; pixelSize: 14 }
                            onTextChanged: if (root.page === "apps") { menu.lookFor(text); apps.positionViewAtBeginning() }
                            Keys.onEscapePressed: root.back()
                            Keys.onReturnPressed: if (apps.count) menu.openApp(apps.itemAtIndex(0).appKey)
                            Label { visible: !search.text; text: root.t.find_app; font { pixelSize: 14; weight: Font.Normal } color: root.c.muted }
                        }
                    }
                    Label { anchors { centerIn: apps; verticalCenterOffset: -20 } visible: !apps.count; text: root.t.no_app; color: root.c.muted }
                    Edges { flick: apps }
                    ListView {
                        id: apps
                        objectName: "apps"
                        anchors { fill: parent; topMargin: 50 } clip: true; boundsBehavior: Flickable.StopAtBounds; model: menu.appRows; spacing: 2; cacheBuffer: 400
                        delegate: Rectangle {
                            id: appRow
                            required property var model
                            readonly property string appKey: model.key
                            objectName: "appRow " + model.key
                            width: apps.width; height: 44; radius: rowMouse.containsMouse ? 17 : 13
                            color: rowMouse.containsMouse ? root.c.hover : root.faded(root.c.hover, 0)
                            Behavior on radius { NumberAnimation { duration: 180 } }
                            Behavior on color { ColorAnimation { duration: 140 } }
                            Crisp { id: appIcon; x: 10; anchors.verticalCenter: parent.verticalCenter; size: 26; source: appRow.model.icon; asynchronous: true }
                            Glyph { anchors.centerIn: appIcon; visible: !appIcon.painted; name: "app"; color: root.c.muted }
                            Label { x: 48; width: parent.width - 100; anchors.verticalCenter: parent.verticalCenter; elide: Text.ElideRight; text: appRow.model.name; font.pixelSize: 13 }
                            MouseArea { id: rowMouse; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: menu.openApp(appRow.model.key) }
                            Rectangle {  // pin or unpin, without opening the app
                                objectName: "pin " + appRow.model.key
                                anchors { right: parent.right; rightMargin: 6; verticalCenter: parent.verticalCenter }
                                width: 32; height: 32; radius: 16
                                color: appRow.model.pinnedHere ? root.faded(root.c.accent, pinMouse.containsMouse ? 0.32 : 0.18) : pinMouse.containsMouse ? root.c.surface : "transparent"
                                Behavior on color { ColorAnimation { duration: 140 } }
                                Glyph { anchors.centerIn: parent; name: appRow.model.pinnedHere ? "check" : "add"; font.pixelSize: 12; color: appRow.model.pinnedHere ? root.c.accent : root.c.muted }
                                MouseArea {
                                    id: pinMouse; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                                    onContainsMouseChanged: if (containsMouse) tip.show(parent, appRow.model.pinnedHere ? root.t.unpin_app : root.t.pin_app); else tip.hide(parent)
                                    onClicked: { menu.togglePin(appRow.model.key); tip.hide(parent) }
                                }
                            }
                        }
                        move: Transition { NumberAnimation { property: "y"; duration: 260; easing.type: Easing.OutCubic } }
                        displaced: Transition { NumberAnimation { property: "y"; duration: 260; easing.type: Easing.OutCubic } }
                    }
                }
            }
        }

        SettingsPage {  // ---------- settings ----------
            id: settingsPage
            objectName: "settingsPage"
            x: 20; y: 18; width: parent.width - 40; height: parent.height - 36; settingsCorner: 16
            opacity: root.panel ? 1 : 0; visible: opacity > 0
            Behavior on opacity { NumberAnimation { duration: 160 } }
            onBack: { root.panel = ""; root.forceActiveFocus() }
            SettingsGroup {
                title: root.t.menu_settings
                SettingChoice { key: "position"; text: root.t.position; options: ["bottom", "left"].map(p => ({ id: p, name: root.t["position_" + p] })) }
                SettingSwitch { key: "recents"; text: root.t.show_recents; hint: root.t.show_recents_hint }
                SettingSwitch { key: "win_key"; text: root.t.win_key; hint: root.t.win_key_hint }
            }
        }
    }

    Rectangle {  // a name over what the pointer rests on
        id: tip
        property Item over: null
        property string text: ""
        property point at
        property real high: 0
        function show(item, words) { over = item; text = words; at = item.mapToItem(root, item.width / 2, 0); high = item.height }
        function hide(item) { if (over === item) over = null }
        width: Math.min(tipText.implicitWidth, card.width - 60) + 22; height: 26; radius: 13; color: root.c.text
        opacity: over && root.active && !root.panel ? 1 : 0; visible: opacity > 0
        x: Math.max(card.x + 4, Math.min(card.x + card.width - width - 4, at.x - width / 2)); y: at.y < 28 ? at.y + high + 4 : at.y - 24  // under it at the top of the screen
        Behavior on opacity { NumberAnimation { duration: 140 } }
        Label { id: tipText; anchors.centerIn: parent; width: parent.width - 22; horizontalAlignment: Text.AlignHCenter; elide: Text.ElideRight; text: tip.text; font.pixelSize: 12; color: root.c.base }
    }

    focus: true
    Keys.onEscapePressed: if (panel) { panel = ""; forceActiveFocus() } else if (page !== "") back(); else if (marked) marked = ""; else dismiss()
    // A letter typed on the first page: the search takes over with it (when Questium runs in the same Corium).
    // Until the search box is in front, every key that still comes here goes on to it, so quick typing loses nothing.
    property bool handing: false
    Keys.onPressed: e => {
        if (!s.search || !(handing || (page === "" && !panel)) || (e.modifiers & (Qt.ControlModifier | Qt.AltModifier))) return
        if (handing && e.key === Qt.Key_Backspace) { menu.erase(); e.accepted = true; return }
        const code = e.text.length === 1 ? e.text.charCodeAt(0) : 0
        if (code > 32 && code !== 127 || handing && code === 32) { handing = true; menu.typed(e.text); e.accepted = true }
    }
}
