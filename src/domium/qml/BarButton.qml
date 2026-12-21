import QtQuick
import Ium

// Domium's button, first in the bar's left capsule: opens the menu along the left edge
Item {
    id: button
    objectName: "domiumButton"
    implicitWidth: 30
    height: bar.height
    HoverHandler { id: hover }
    Text {
        anchors.centerIn: parent
        text: "家"  // "home": the menu's mark since the gallery
        color: hover.hovered ? theme.colors.accent : theme.colors.text
        font { family: "Yu Gothic UI"; pixelSize: 16; weight: Font.Bold }
        scale: mouse.pressed ? 0.88 : 1
        Behavior on scale { NumberAnimation { duration: 120; easing.type: Easing.OutCubic } }
        Behavior on color { ColorAnimation { duration: 140 } }
    }
    MouseArea {
        id: mouse
        anchors.fill: parent
        cursorShape: Qt.PointingHandCursor
        onClicked: {
            const p = button.mapToGlobal(0, 0)
            module.open("show", p.x, p.y, button.width, button.height)
        }
    }
}
