import QtQuick
import QtQuick3D
import QtQuick3D.AssetUtils

Rectangle {
    id: sceneRoot
    property string animationState: "idle"
    property string assetStatus: character.status === RuntimeLoader.Success
        ? "loaded"
        : (character.status === RuntimeLoader.Error ? character.errorString : "loading")
    color: "#25282d"

    onAnimationStateChanged: {
        if (animationState === "idle" || animationState === "walking"
                || animationState === "listening" || animationState === "talking") {
            character.position = Qt.vector3d(0, 0, 0)
            character.eulerRotation = Qt.vector3d(0, 0, 0)
            character.scale = Qt.vector3d(0.82, 0.82, 0.82)
        } else if (animationState === "sitting") {
            character.position = Qt.vector3d(0, 0, -0.42)
            character.eulerRotation = Qt.vector3d(8, 0, 0)
            character.scale = Qt.vector3d(0.82, 0.82, 0.70)
        } else if (animationState === "sleeping") {
            character.position = Qt.vector3d(0, 0, -1.28)
            character.eulerRotation = Qt.vector3d(0, 82, 0)
            character.scale = Qt.vector3d(0.82, 0.82, 0.82)
        } else if (animationState === "waking") {
            character.position = Qt.vector3d(0, 0, -1.28)
            character.eulerRotation = Qt.vector3d(0, 82, 0)
            character.scale = Qt.vector3d(0.82, 0.82, 0.82)
        }
    }

    Behavior on x { NumberAnimation { duration: 350; easing.type: Easing.InOutSine } }
    Behavior on y { NumberAnimation { duration: 350; easing.type: Easing.InOutSine } }

    View3D {
        anchors.fill: parent
        environment: SceneEnvironment {
            clearColor: "#25282d"
            backgroundMode: SceneEnvironment.Color
            antialiasingMode: SceneEnvironment.MSAA
            antialiasingQuality: SceneEnvironment.High
        }

        PerspectiveCamera {
            id: camera
            position: Qt.vector3d(0, -6.5, 2.3)
            clipNear: 0.1
            clipFar: 100
            fieldOfView: 36
            eulerRotation.x: 90
        }

        DirectionalLight {
            eulerRotation: Qt.vector3d(-25, -25, 0)
            brightness: 1.5
        }
        DirectionalLight {
            eulerRotation: Qt.vector3d(15, 155, 0)
            brightness: 0.7
        }

        RuntimeLoader {
            id: character
            objectName: "characterRuntimeLoader"
            source: characterModelUrl
            scale: Qt.vector3d(0.82, 0.82, 0.82)

            Behavior on position { Vector3dAnimation { duration: 450; easing.type: Easing.InOutCubic } }
            Behavior on eulerRotation { Vector3dAnimation { duration: 450; easing.type: Easing.InOutCubic } }
            Behavior on scale { Vector3dAnimation { duration: 450; easing.type: Easing.InOutCubic } }

            Model {
                id: expressionMouth
                source: "#Sphere"
                position: Qt.vector3d(0, -0.385, 3.02)
                scale: Qt.vector3d(0.11, 0.025, sceneRoot.animationState === "talking" ? 0.075 : 0.018)
                materials: PrincipledMaterial {
                    baseColor: "#321c18"
                    roughness: 0.8
                }
                Behavior on scale { Vector3dAnimation { duration: 180; easing.type: Easing.InOutSine } }
            }

            SequentialAnimation on eulerRotation.y {
                running: sceneRoot.animationState === "idle"
                loops: Animation.Infinite
                NumberAnimation { from: -2; to: 2; duration: 1800; easing.type: Easing.InOutSine }
                NumberAnimation { from: 2; to: -2; duration: 1800; easing.type: Easing.InOutSine }
            }

            SequentialAnimation {
                running: sceneRoot.animationState === "walking"
                loops: Animation.Infinite
                ParallelAnimation {
                    NumberAnimation { target: character; property: "position.x"; from: -0.055; to: 0.055; duration: 250; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character; property: "position.z"; from: 0; to: 0.075; duration: 250; easing.type: Easing.OutQuad }
                    NumberAnimation { target: character; property: "eulerRotation.x"; from: -2; to: 2; duration: 250; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character; property: "eulerRotation.z"; from: -1.5; to: 1.5; duration: 250; easing.type: Easing.InOutSine }
                }
                ParallelAnimation {
                    NumberAnimation { target: character; property: "position.x"; from: 0.055; to: -0.055; duration: 250; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character; property: "position.z"; from: 0.075; to: 0; duration: 250; easing.type: Easing.InQuad }
                    NumberAnimation { target: character; property: "eulerRotation.x"; from: 2; to: -2; duration: 250; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character; property: "eulerRotation.z"; from: 1.5; to: -1.5; duration: 250; easing.type: Easing.InOutSine }
                }
            }

            SequentialAnimation {
                running: sceneRoot.animationState === "waking"
                ParallelAnimation {
                    NumberAnimation { target: character; property: "position.z"; from: -1.28; to: 0; duration: 1100; easing.type: Easing.OutCubic }
                    NumberAnimation { target: character; property: "eulerRotation.y"; from: 82; to: 0; duration: 1100; easing.type: Easing.OutCubic }
                }
                ScriptAction { script: sceneRoot.animationState = "idle" }
            }

            SequentialAnimation on eulerRotation.y {
                running: sceneRoot.animationState === "listening"
                    || sceneRoot.animationState === "talking"
                loops: Animation.Infinite
                NumberAnimation { from: -1.5; to: 1.5; duration: 700; easing.type: Easing.InOutSine }
                NumberAnimation { from: 1.5; to: -1.5; duration: 700; easing.type: Easing.InOutSine }
            }
        }
    }

    Rectangle {
        visible: sceneRoot.animationState !== "idle"
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: parent.top
        anchors.topMargin: 12
        radius: 12
        color: "#dd111820"
        width: stateCue.implicitWidth + 24
        height: stateCue.implicitHeight + 12
        Text {
            id: stateCue
            anchors.centerIn: parent
            color: "white"
            font.pixelSize: 16
            text: {
                switch (sceneRoot.animationState) {
                case "walking": return "Walking"
                case "sitting": return "Sitting"
                case "sleeping": return "Zzz…"
                case "waking": return "Waking…"
                case "listening": return "Listening…"
                case "talking": return "Speaking…"
                default: return ""
                }
            }
        }
    }
}
