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

            SequentialAnimation on eulerRotation.y {
                running: sceneRoot.animationState === "idle"
                loops: Animation.Infinite
                NumberAnimation { from: -2; to: 2; duration: 1800; easing.type: Easing.InOutSine }
                NumberAnimation { from: 2; to: -2; duration: 1800; easing.type: Easing.InOutSine }
            }

            SequentialAnimation {
                running: sceneRoot.animationState === "walking"
                loops: Animation.Infinite
                NumberAnimation { target: character; property: "position.z"; from: 0; to: 0.075; duration: 230; easing.type: Easing.OutQuad }
                NumberAnimation { target: character; property: "position.z"; from: 0.075; to: 0; duration: 230; easing.type: Easing.InQuad }
            }
        }
    }
}
