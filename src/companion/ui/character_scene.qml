import QtQuick
import QtQuick3D
import QtQuick3D.AssetUtils
import "character_asset"

Rectangle {
    id: sceneRoot
    property string animationState: "idle"
    property string expressionState: "neutral"
    property bool useBalsamComponent: true
    property var activeCharacter: useBalsamComponent ? character : runtimeCharacter
    property string assetStatus: useBalsamComponent
        ? "balsam-component loaded"
        : (runtimeCharacter.status === RuntimeLoader.Success
            ? "loaded"
            : (runtimeCharacter.status === RuntimeLoader.Error ? runtimeCharacter.errorString : "loading"))
    color: "transparent"

    onAnimationStateChanged: {
        if (sceneRoot.useBalsamComponent)
            character.seatPivotNode.visible = animationState === "sitting"
        if (animationState === "idle" || animationState === "walking"
                || animationState === "listening" || animationState === "talking") {
            activeCharacter.position = Qt.vector3d(0, 0, 0)
            activeCharacter.eulerRotation = Qt.vector3d(0, 0, 0)
            activeCharacter.scale = Qt.vector3d(0.95, 0.95, 0.95)
            if (sceneRoot.useBalsamComponent) {
                character.leftLegPivotNode.eulerRotation = Qt.vector3d(0, 0, 0)
                character.rightLegPivotNode.eulerRotation = Qt.vector3d(0, 0, 0)
                character.leftKneePivotNode.eulerRotation = Qt.vector3d(0, 0, 0)
                character.rightKneePivotNode.eulerRotation = Qt.vector3d(0, 0, 0)
                character.lowerArmPivotNode.eulerRotation = Qt.vector3d(0, 0, 0)
                character.raisedArmPivotNode.eulerRotation = Qt.vector3d(0, 0, 0)
            }
        } else if (animationState === "sitting") {
            activeCharacter.position = Qt.vector3d(0, -0.18, 0)
            activeCharacter.eulerRotation = Qt.vector3d(0, 0, 0)
            activeCharacter.scale = Qt.vector3d(0.95, 0.95, 0.95)
            if (sceneRoot.useBalsamComponent) {
                character.leftLegPivotNode.eulerRotation = Qt.vector3d(45, 0, -12)
                character.rightLegPivotNode.eulerRotation = Qt.vector3d(35, 0, 12)
                character.leftKneePivotNode.eulerRotation = Qt.vector3d(-62, 0, 0)
                character.rightKneePivotNode.eulerRotation = Qt.vector3d(-62, 0, 0)
            }
        } else if (animationState === "sleeping") {
            activeCharacter.position = Qt.vector3d(0, 0, 0)
            activeCharacter.eulerRotation = Qt.vector3d(0, 0, 82)
            activeCharacter.scale = Qt.vector3d(0.95, 0.95, 0.95)
            if (sceneRoot.useBalsamComponent) {
                character.leftLegPivotNode.eulerRotation = Qt.vector3d(0, 0, 0)
                character.rightLegPivotNode.eulerRotation = Qt.vector3d(0, 0, 0)
                character.leftKneePivotNode.eulerRotation = Qt.vector3d(0, 0, 0)
                character.rightKneePivotNode.eulerRotation = Qt.vector3d(0, 0, 0)
            }
        } else if (animationState === "waking") {
            activeCharacter.position = Qt.vector3d(0, 0, 0)
            activeCharacter.eulerRotation = Qt.vector3d(0, 0, 82)
            activeCharacter.scale = Qt.vector3d(0.95, 0.95, 0.95)
            if (sceneRoot.useBalsamComponent) {
                character.leftLegPivotNode.eulerRotation = Qt.vector3d(0, 0, 0)
                character.rightLegPivotNode.eulerRotation = Qt.vector3d(0, 0, 0)
                character.leftKneePivotNode.eulerRotation = Qt.vector3d(0, 0, 0)
                character.rightKneePivotNode.eulerRotation = Qt.vector3d(0, 0, 0)
            }
        }
    }

    onExpressionStateChanged: {
        if (!sceneRoot.useBalsamComponent)
            return
        var leftAngle = 0
        var rightAngle = 0
        if (expressionState === "happy") {
            leftAngle = -15
            rightAngle = 15
        } else if (expressionState === "concerned") {
            leftAngle = 15
            rightAngle = -15
        } else if (expressionState === "curious") {
            leftAngle = -18
        }
        character.leftBrowPivotNode.eulerRotation = Qt.vector3d(0, 0, leftAngle)
        character.rightBrowPivotNode.eulerRotation = Qt.vector3d(0, 0, rightAngle)
        character.leftBrowPivotNode.position = Qt.vector3d(-0.15, expressionState === "curious" ? 3.49 : 3.46, 0.29)
        character.rightBrowPivotNode.position = Qt.vector3d(0.15, 3.46, 0.29)
        var eyeHeight = expressionState === "sleepy" ? 0.12
            : (expressionState === "concerned" ? 0.72 : (expressionState === "happy" ? 0.82 : 1.0))
        character.leftEyePivotNode.scale = Qt.vector3d(1, eyeHeight, 1)
        character.rightEyePivotNode.scale = Qt.vector3d(1, eyeHeight, 1)
    }

    SequentialAnimation {
        running: sceneRoot.useBalsamComponent
            && sceneRoot.animationState === "idle"
            && sceneRoot.expressionState === "neutral"
        loops: Animation.Infinite
        PauseAnimation { duration: 3600 }
        ParallelAnimation {
            Vector3dAnimation { target: character.leftEyePivotNode; property: "scale"; from: Qt.vector3d(1, 1, 1); to: Qt.vector3d(1, 0.12, 1); duration: 85; easing.type: Easing.InOutQuad }
            Vector3dAnimation { target: character.rightEyePivotNode; property: "scale"; from: Qt.vector3d(1, 1, 1); to: Qt.vector3d(1, 0.12, 1); duration: 85; easing.type: Easing.InOutQuad }
        }
        ParallelAnimation {
            Vector3dAnimation { target: character.leftEyePivotNode; property: "scale"; from: Qt.vector3d(1, 0.12, 1); to: Qt.vector3d(1, 1, 1); duration: 105; easing.type: Easing.OutQuad }
            Vector3dAnimation { target: character.rightEyePivotNode; property: "scale"; from: Qt.vector3d(1, 0.12, 1); to: Qt.vector3d(1, 1, 1); duration: 105; easing.type: Easing.OutQuad }
        }
    }

    Behavior on x { NumberAnimation { duration: 350; easing.type: Easing.InOutSine } }
    Behavior on y { NumberAnimation { duration: 350; easing.type: Easing.InOutSine } }

    View3D {
        anchors.fill: parent
        camera: camera
        environment: SceneEnvironment {
            clearColor: "transparent"
            backgroundMode: SceneEnvironment.Color
            antialiasingMode: SceneEnvironment.MSAA
            antialiasingQuality: SceneEnvironment.Medium
        }

        PerspectiveCamera {
            id: camera
            objectName: "previewCamera"
            position: Qt.vector3d(0, 2.0, 10.5)
            clipNear: 0.1
            clipFar: 100
            fieldOfView: 32
        }

        DirectionalLight {
            eulerRotation: Qt.vector3d(-25, -25, 0)
            brightness: 1.5
        }
        DirectionalLight {
            eulerRotation: Qt.vector3d(15, 155, 0)
            brightness: 0.7
        }

        Shubh_companion {
            id: character
            objectName: "balsamCharacter"
            visible: sceneRoot.useBalsamComponent
            scale: Qt.vector3d(0.95, 0.95, 0.95)

            Behavior on position { Vector3dAnimation { duration: 450; easing.type: Easing.InOutCubic } }
            Behavior on eulerRotation { Vector3dAnimation { duration: 450; easing.type: Easing.InOutCubic } }
            Behavior on scale { Vector3dAnimation { duration: 450; easing.type: Easing.InOutCubic } }

            Model {
                id: expressionMouth
                source: "#Sphere"
                position: Qt.vector3d(0, 3.02, 0.385)
                scale: Qt.vector3d(0.0011, sceneRoot.animationState === "talking" ? 0.00075 : 0.00018, 0.00025)
                materials: PrincipledMaterial {
                    baseColor: "#321c18"
                    roughness: 0.8
                }
                Behavior on scale { Vector3dAnimation { duration: 180; easing.type: Easing.InOutSine } }
            }

            SequentialAnimation {
                running: sceneRoot.useBalsamComponent && sceneRoot.animationState === "idle"
                loops: Animation.Infinite
                NumberAnimation { target: character; property: "eulerRotation.y"; from: -2; to: 2; duration: 1800; easing.type: Easing.InOutSine }
                NumberAnimation { target: character; property: "eulerRotation.y"; from: 2; to: -2; duration: 1800; easing.type: Easing.InOutSine }
            }

            SequentialAnimation {
                running: sceneRoot.animationState === "walking"
                loops: Animation.Infinite
                ParallelAnimation {
                    NumberAnimation { target: activeCharacter; property: "position.x"; from: -0.06; to: 0.06; duration: 320; easing.type: Easing.InOutSine }
                    NumberAnimation { target: activeCharacter; property: "position.y"; from: 0; to: 0.09; duration: 320; easing.type: Easing.OutQuad }
                    NumberAnimation { target: activeCharacter; property: "eulerRotation.x"; from: -2.5; to: 2.5; duration: 320; easing.type: Easing.InOutSine }
                    NumberAnimation { target: activeCharacter; property: "eulerRotation.z"; from: -2; to: 2; duration: 320; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character.leftLegPivotNode; property: "eulerRotation.x"; from: -28; to: 28; duration: 320; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character.rightLegPivotNode; property: "eulerRotation.x"; from: 28; to: -28; duration: 320; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character.leftKneePivotNode; property: "eulerRotation.x"; from: 4; to: 17; duration: 320; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character.rightKneePivotNode; property: "eulerRotation.x"; from: 17; to: 4; duration: 320; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character.lowerArmPivotNode; property: "eulerRotation.x"; from: -15; to: 15; duration: 320; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character.raisedArmPivotNode; property: "eulerRotation.x"; from: 4; to: -4; duration: 320; easing.type: Easing.InOutSine }
                }
                ParallelAnimation {
                    NumberAnimation { target: activeCharacter; property: "position.x"; from: 0.06; to: -0.06; duration: 320; easing.type: Easing.InOutSine }
                    NumberAnimation { target: activeCharacter; property: "position.y"; from: 0.09; to: 0; duration: 320; easing.type: Easing.InQuad }
                    NumberAnimation { target: activeCharacter; property: "eulerRotation.x"; from: 2.5; to: -2.5; duration: 320; easing.type: Easing.InOutSine }
                    NumberAnimation { target: activeCharacter; property: "eulerRotation.z"; from: 2; to: -2; duration: 320; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character.leftLegPivotNode; property: "eulerRotation.x"; from: 28; to: -28; duration: 320; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character.rightLegPivotNode; property: "eulerRotation.x"; from: -28; to: 28; duration: 320; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character.leftKneePivotNode; property: "eulerRotation.x"; from: 17; to: 4; duration: 320; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character.rightKneePivotNode; property: "eulerRotation.x"; from: 4; to: 17; duration: 320; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character.lowerArmPivotNode; property: "eulerRotation.x"; from: 15; to: -15; duration: 320; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character.raisedArmPivotNode; property: "eulerRotation.x"; from: -4; to: 4; duration: 320; easing.type: Easing.InOutSine }
                }
            }

            SequentialAnimation {
                running: sceneRoot.animationState === "waking"
                ParallelAnimation {
                    NumberAnimation { target: activeCharacter; property: "position.y"; from: 0; to: 0; duration: 1100; easing.type: Easing.OutCubic }
                    NumberAnimation { target: activeCharacter; property: "eulerRotation.z"; from: 82; to: 0; duration: 1100; easing.type: Easing.OutCubic }
                }
                ScriptAction { script: sceneRoot.animationState = "idle" }
            }

            SequentialAnimation {
                running: sceneRoot.useBalsamComponent && (sceneRoot.animationState === "listening"
                    || sceneRoot.animationState === "talking"
                )
                loops: Animation.Infinite
                NumberAnimation { target: character; property: "eulerRotation.y"; from: -1.5; to: 1.5; duration: 700; easing.type: Easing.InOutSine }
                NumberAnimation { target: character; property: "eulerRotation.y"; from: 1.5; to: -1.5; duration: 700; easing.type: Easing.InOutSine }
            }
        }

        // Keep direct GLB loading available until the generated component is
        // proven in-app. It can be selected by setting useBalsamComponent=false.
        RuntimeLoader {
            id: runtimeCharacter
            objectName: "characterRuntimeLoader"
            visible: !sceneRoot.useBalsamComponent
            source: characterModelUrl
            scale: Qt.vector3d(0.95, 0.95, 0.95)

            Model {
                source: "#Sphere"
                visible: sceneRoot.animationState === "talking"
                position: Qt.vector3d(0, 3.02, 0.385)
                scale: Qt.vector3d(0.0011, sceneRoot.animationState === "talking" ? 0.00075 : 0.00018, 0.00025)
                materials: PrincipledMaterial { baseColor: "#321c18"; roughness: 0.8 }
                Behavior on scale { Vector3dAnimation { duration: 180; easing.type: Easing.InOutSine } }
            }
            SequentialAnimation {
                running: sceneRoot.animationState === "idle"
                loops: Animation.Infinite
                NumberAnimation { target: runtimeCharacter; property: "eulerRotation.y"; from: -2; to: 2; duration: 1800; easing.type: Easing.InOutSine }
                NumberAnimation { target: runtimeCharacter; property: "eulerRotation.y"; from: 2; to: -2; duration: 1800; easing.type: Easing.InOutSine }
            }
            SequentialAnimation {
                running: sceneRoot.animationState === "listening" || sceneRoot.animationState === "talking"
                loops: Animation.Infinite
                NumberAnimation { target: runtimeCharacter; property: "eulerRotation.y"; from: -1.5; to: 1.5; duration: 700; easing.type: Easing.InOutSine }
                NumberAnimation { target: runtimeCharacter; property: "eulerRotation.y"; from: 1.5; to: -1.5; duration: 700; easing.type: Easing.InOutSine }
            }
        }
    }

    Rectangle {
        visible: sceneRoot.animationState !== "idle" || sceneRoot.expressionState !== "neutral"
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
                if (sceneRoot.animationState === "idle" && sceneRoot.expressionState !== "neutral")
                    return sceneRoot.expressionState.charAt(0).toUpperCase() + sceneRoot.expressionState.slice(1)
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
