import QtQuick
import QtQuick3D
import QtQuick3D.AssetUtils
import "character_asset"

Rectangle {
    id: sceneRoot
    // States: "idle", "walking", "listening", "talking"
    property string animationState: "idle"
    property string expressionState: "neutral"
    // Mouse gaze (PRD §11.2 look towards the mouse), set by the app timer
    property real lookYaw: 0
    property real lookPitch: 0
    // Horizontal walk facing direction in degrees (-14..14), set by app
    property real walkYaw: 0
    property bool useBalsamComponent: true
    property var activeCharacter: useBalsamComponent ? character : runtimeCharacter
    property string assetStatus: useBalsamComponent
        ? "balsam-component loaded"
        : (runtimeCharacter.status === RuntimeLoader.Success
            ? "loaded"
            : (runtimeCharacter.status === RuntimeLoader.Error ? runtimeCharacter.errorString : "loading"))
    color: "transparent"

    function applyOrientation() {
        if (!sceneRoot.useBalsamComponent)
            return
        if (sceneRoot.animationState === "walking") {
            character.eulerRotation = Qt.vector3d(0, sceneRoot.walkYaw, 0)
        } else {
            character.eulerRotation = Qt.vector3d(sceneRoot.lookPitch, sceneRoot.lookYaw, 0)
        }
    }

    onLookYawChanged: applyOrientation()
    onLookPitchChanged: applyOrientation()
    onWalkYawChanged: applyOrientation()

    onAnimationStateChanged: {
        if (sceneRoot.useBalsamComponent) {
            character.leftLegPivotNode.eulerRotation = Qt.vector3d(0, 0, 0)
            character.rightLegPivotNode.eulerRotation = Qt.vector3d(0, 0, 0)
            character.leftKneePivotNode.eulerRotation = Qt.vector3d(0, 0, 0)
            character.rightKneePivotNode.eulerRotation = Qt.vector3d(0, 0, 0)
            character.leftArmPivotNode.eulerRotation = Qt.vector3d(0, 0, 0)
            character.rightArmPivotNode.eulerRotation = Qt.vector3d(0, 0, 0)
        }
        activeCharacter.position = Qt.vector3d(0, 0, 0)
        activeCharacter.scale = Qt.vector3d(0.68, 0.68, 0.68)
        applyOrientation()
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
        character.leftBrowPivotNode.position = Qt.vector3d(-0.30, expressionState === "curious" ? 5.18 : 5.13, 0.545)
        character.rightBrowPivotNode.position = Qt.vector3d(0.30, 5.13, 0.545)
        var eyeHeight = expressionState === "concerned" ? 0.72 : (expressionState === "happy" ? 0.82 : 1.0)
        character.leftEyePivotNode.scale = Qt.vector3d(1, eyeHeight, 1)
        character.rightEyePivotNode.scale = Qt.vector3d(1, eyeHeight, 1)
    }

    // Natural blinking while calm
    SequentialAnimation {
        running: sceneRoot.useBalsamComponent
            && sceneRoot.animationState === "idle"
            && sceneRoot.expressionState === "neutral"
        loops: Animation.Infinite
        PauseAnimation { duration: 3800 }
        ParallelAnimation {
            Vector3dAnimation { target: character.leftEyePivotNode; property: "scale"; from: Qt.vector3d(1, 1, 1); to: Qt.vector3d(1, 0.12, 1); duration: 85; easing.type: Easing.InOutQuad }
            Vector3dAnimation { target: character.rightEyePivotNode; property: "scale"; from: Qt.vector3d(1, 1, 1); to: Qt.vector3d(1, 0.12, 1); duration: 85; easing.type: Easing.InOutQuad }
        }
        ParallelAnimation {
            Vector3dAnimation { target: character.leftEyePivotNode; property: "scale"; from: Qt.vector3d(1, 0.12, 1); to: Qt.vector3d(1, 1, 1); duration: 105; easing.type: Easing.OutQuad }
            Vector3dAnimation { target: character.rightEyePivotNode; property: "scale"; from: Qt.vector3d(1, 0.12, 1); to: Qt.vector3d(1, 1, 1); duration: 105; easing.type: Easing.OutQuad }
        }
    }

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
            position: Qt.vector3d(0, 2.0, 10.0)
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
            scale: Qt.vector3d(0.68, 0.68, 0.68)

            Behavior on position { Vector3dAnimation { duration: 300; easing.type: Easing.InOutCubic } }
            Behavior on eulerRotation { Vector3dAnimation { duration: 320; easing.type: Easing.InOutCubic } }

            Model {
                id: expressionMouth
                source: "#Sphere"
                position: Qt.vector3d(0, 4.40, 0.575)
                scale: Qt.vector3d(0.0011, sceneRoot.animationState === "talking" ? 0.00075 : 0.00018, 0.00025)
                materials: PrincipledMaterial {
                    baseColor: "#321c18"
                    roughness: 0.8
                }
                Behavior on scale { Vector3dAnimation { duration: 180; easing.type: Easing.InOutSine } }
            }

            // Casual walk cycle: legs alternate, arms swing gently at the sides
            SequentialAnimation {
                running: sceneRoot.animationState === "walking"
                loops: Animation.Infinite
                ParallelAnimation {
                    NumberAnimation { target: activeCharacter; property: "position.y"; from: 0; to: 0.07; duration: 300; easing.type: Easing.OutQuad }
                    NumberAnimation { target: character.leftLegPivotNode; property: "eulerRotation.x"; from: -26; to: 26; duration: 300; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character.rightLegPivotNode; property: "eulerRotation.x"; from: 26; to: -26; duration: 300; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character.leftKneePivotNode; property: "eulerRotation.x"; from: 4; to: 18; duration: 300; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character.rightKneePivotNode; property: "eulerRotation.x"; from: 18; to: 4; duration: 300; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character.leftArmPivotNode; property: "eulerRotation.x"; from: -10; to: 10; duration: 300; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character.rightArmPivotNode; property: "eulerRotation.x"; from: 10; to: -10; duration: 300; easing.type: Easing.InOutSine }
                }
                ParallelAnimation {
                    NumberAnimation { target: activeCharacter; property: "position.y"; from: 0.07; to: 0; duration: 300; easing.type: Easing.InQuad }
                    NumberAnimation { target: character.leftLegPivotNode; property: "eulerRotation.x"; from: 26; to: -26; duration: 300; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character.rightLegPivotNode; property: "eulerRotation.x"; from: -26; to: 26; duration: 300; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character.leftKneePivotNode; property: "eulerRotation.x"; from: 18; to: 4; duration: 300; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character.rightKneePivotNode; property: "eulerRotation.x"; from: 4; to: 18; duration: 300; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character.leftArmPivotNode; property: "eulerRotation.x"; from: 10; to: -10; duration: 300; easing.type: Easing.InOutSine }
                    NumberAnimation { target: character.rightArmPivotNode; property: "eulerRotation.x"; from: -10; to: 10; duration: 300; easing.type: Easing.InOutSine }
                }
            }
        }

        // Direct GLB loading fallback (useBalsamComponent=false)
        RuntimeLoader {
            id: runtimeCharacter
            objectName: "characterRuntimeLoader"
            visible: !sceneRoot.useBalsamComponent
            source: characterModelUrl
            scale: Qt.vector3d(0.68, 0.68, 0.68)

            Model {
                source: "#Sphere"
                visible: sceneRoot.animationState === "talking"
                position: Qt.vector3d(0, 4.40, 0.575)
                scale: Qt.vector3d(0.0011, sceneRoot.animationState === "talking" ? 0.00075 : 0.00018, 0.00025)
                materials: PrincipledMaterial { baseColor: "#321c18"; roughness: 0.8 }
                Behavior on scale { Vector3dAnimation { duration: 180; easing.type: Easing.InOutSine } }
            }
        }
    }

    Rectangle {
        visible: sceneRoot.animationState === "listening" || sceneRoot.animationState === "talking"
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: parent.top
        anchors.topMargin: 8
        radius: 10
        color: "#dd111820"
        width: stateCue.implicitWidth + 20
        height: stateCue.implicitHeight + 8
        Text {
            id: stateCue
            anchors.centerIn: parent
            color: "white"
            font.pixelSize: 14
            text: sceneRoot.animationState === "listening" ? "Listening…" : "Speaking…"
        }
    }
}
