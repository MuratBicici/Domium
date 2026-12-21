import QtQuick

// The moving cover at the top of the menu. The graphics card draws the scenes (scenes/*.qsb) in the wallpaper's colours.
// On battery, and until the menu has finished opening, a still gradient stands in: the card may sleep, the opening stays smooth.
Item {
    id: cover
    property bool running: false              // the menu is open on its first page
    property bool ready: false                // the menu has finished opening
    property bool still: false                // on battery
    property int scene: 0
    readonly property string name: menu.scenes[scene]
    property bool warmed: false
    property bool upper: false
    property real clock: 20 + Math.random() * 200
    function load() {
        if (still || (!warmed && !ready)) return
        warmed = true
        const shown = upper ? b : a
        if (shown.scene === name) return
        upper = !upper
        ;(upper ? b : a).scene = name
    }
    onNameChanged: load()
    onReadyChanged: load()
    onStillChanged: load()
    FrameAnimation { running: cover.running && !cover.still && (a.visible || b.visible); onTriggered: cover.clock += Math.min(frameTime, 0.05) }

    Rectangle {  // until a scene is there, and on battery
        anchors.fill: parent; radius: 25
        gradient: Gradient {
            GradientStop { position: 0; color: Qt.tint(theme.colors.base, Qt.alpha(theme.colors.accent, 0.30)) }
            GradientStop { position: 0.85; color: theme.colors.base }
        }
    }
    // The shaders were compiled with these uniform names (see scenes/source): they are the scenes' own, not ours to rename here
    component Scene: ShaderEffect {
        property string scene: ""
        property bool front: false
        property var source: null  // only for Qt's own shader, which an empty layer has until its scene comes
        property real zaman: cover.clock
        property real kose: 25 * Screen.devicePixelRatio
        property real bos: 0
        property color zemin: theme.colors.base
        property color vurgu: theme.colors.accent
        property color vurgu2: theme.colors.accent2
        property color metin: theme.colors.text
        property size boyut: Qt.size(width * Screen.devicePixelRatio, height * Screen.devicePixelRatio)
        anchors.fill: parent
        fragmentShader: scene ? Qt.resolvedUrl("../scenes/" + scene + ".qsb") : ""
        opacity: front && scene && !cover.still && status !== ShaderEffect.Error ? 1 : 0
        visible: opacity > 0
        Behavior on opacity { NumberAnimation { duration: 620; easing.type: Easing.InOutSine } }
    }
    Scene { id: a; objectName: "sceneA"; front: !cover.upper; z: front ? 0 : 1 }
    Scene { id: b; objectName: "sceneB"; front: cover.upper; z: front ? 0 : 1 }
}
