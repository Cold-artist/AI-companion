import QtQuick
import QtQuick3D

Node {
    id: root
    objectName: "Root"
    property alias leftLegPivotNode: leftLegPivot
    property alias rightLegPivotNode: rightLegPivot
    property alias lowerArmPivotNode: lowerArmPivot
    property alias raisedArmPivotNode: raisedArmPivot
    property alias leftBrowPivotNode: leftBrowPivot
    property alias rightBrowPivotNode: rightBrowPivot
    property alias leftEyePivotNode: leftEyePivot
    property alias rightEyePivotNode: rightEyePivot
    property alias seatPivotNode: seatPivot
    property alias leftKneePivotNode: leftKneePivot
    property alias rightKneePivotNode: rightKneePivot

    // Resources
    PrincipledMaterial {
        id: charcoal_bomber_jacket_material
        objectName: "charcoal bomber jacket"
        baseColor: "#ff3f4348"
        roughness: 0.7200000286102295
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: soft_cheek_material
        objectName: "soft cheek"
        baseColor: "#ffe7bfa9"
        roughness: 0.7200000286102295
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: warm_skin_material
        objectName: "warm skin"
        baseColor: "#ffefcbb1"
        roughness: 0.7200000286102295
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: white_sneaker_soles_material
        objectName: "white sneaker soles"
        baseColor: "#fff7f7f3"
        roughness: 0.7200000286102295
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: dark_wavy_hair_material
        objectName: "dark wavy hair"
        baseColor: "#ff352f2d"
        roughness: 0.7200000286102295
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: dark_hoodie_material
        objectName: "dark hoodie"
        baseColor: "#ff27292b"
        roughness: 0.7200000286102295
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: subtle_jacket_details_material
        objectName: "subtle jacket details"
        baseColor: "#ff81868b"
        metalness: 0.15000000596046448
        roughness: 0.5
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: zipper_material
        objectName: "zipper"
        baseColor: "#ffb3b4b6"
        metalness: 0.5
        roughness: 0.3499999940395355
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: sweatpant_cuff_material
        objectName: "sweatpant cuff"
        baseColor: "#ffc3c7c8"
        roughness: 0.7200000286102295
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: light_grey_sweatpants_material
        objectName: "light grey sweatpants"
        baseColor: "#ffced1d3"
        roughness: 0.7200000286102295
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: black_sneakers_material
        objectName: "black sneakers"
        baseColor: "#ff27292d"
        roughness: 0.7200000286102295
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: stool_wood_material
        objectName: "stool wood"
        baseColor: "#ff907661"
        roughness: 0.7200000286102295
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: smile_material
        objectName: "smile"
        baseColor: "#ff905550"
        roughness: 0.7200000286102295
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: black_sunglasses_material
        objectName: "black sunglasses"
        baseColor: "#ff12161c"
        metalness: 0.10000000149011612
        roughness: 0.18000000715255737
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: dark_sunglass_lens_material
        objectName: "dark sunglass lens"
        baseColor: "#ff322b27"
        roughness: 0.11999999731779099
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: dark_eyes_material
        objectName: "dark eyes"
        baseColor: "#ff30241c"
        roughness: 0.20000000298023224
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }

    // Nodes:
    Node {
        id: root1
        objectName: "ROOT"
        Model {
            id: bomber_jacket_body
            objectName: "bomber jacket body"
            position: Qt.vector3d(0, 3.03, 0.01)
            source: "meshes/cube_015_mesh.mesh"
            materials: [
                charcoal_bomber_jacket_material
            ]
        }
        Model {
            id: cheek
            objectName: "cheek"
            position: Qt.vector3d(-0.37, 4.36, 0.47)
            scale: Qt.vector3d(0.1, 0.065, 0.045)
            source: "meshes/sphere_031_mesh.mesh"
            materials: [
                soft_cheek_material
            ]
        }
        Model {
            id: cheek_001
            objectName: "cheek.001"
            position: Qt.vector3d(0.37, 4.36, 0.47)
            scale: Qt.vector3d(0.1, 0.065, 0.045)
            source: "meshes/sphere_033_mesh.mesh"
            materials: [
                soft_cheek_material
            ]
        }
        Model {
            id: ear
            objectName: "ear"
            position: Qt.vector3d(-0.64, 4.5, 0.02)
            scale: Qt.vector3d(0.11, 0.17, 0.12)
            source: "meshes/sphere_030_mesh.mesh"
            materials: [
                warm_skin_material
            ]
        }
        Model {
            id: ear_001
            objectName: "ear.001"
            position: Qt.vector3d(0.64, 4.5, 0.02)
            scale: Qt.vector3d(0.11, 0.17, 0.12)
            source: "meshes/sphere_032_mesh.mesh"
            materials: [
                warm_skin_material
            ]
        }
        Node {
            id: leftEyePivot
            objectName: "leftEyePivot"
            position: Qt.vector3d(-0.29, 4.67, 0.682)
            Model {
                id: visible_eye_behind_lens
                objectName: "visible eye behind lens"
                position: Qt.vector3d(0, 0, 0)
                scale: Qt.vector3d(0.085, 0.075, 0.02)
                source: "meshes/sphere_039_mesh.mesh"
                materials: [
                    dark_eyes_material
                ]
            }
            Model {
                id: eye_glint
                objectName: "eye glint"
                position: Qt.vector3d(0.025, 0.03, 0.014)
                scale: Qt.vector3d(0.018, 0.019, 0.01)
                source: "meshes/sphere_040_mesh.mesh"
                materials: [
                    white_sneaker_soles_material
                ]
            }
        }
        Node {
            id: rightEyePivot
            objectName: "rightEyePivot"
            position: Qt.vector3d(0.29, 4.67, 0.682)
            Model {
                id: visible_eye_behind_lens_001
                objectName: "visible eye behind lens.001"
                position: Qt.vector3d(0, 0, 0)
                scale: Qt.vector3d(0.085, 0.075, 0.02)
                source: "meshes/sphere_042_mesh.mesh"
                materials: [
                    dark_eyes_material
                ]
            }
            Model {
                id: eye_glint_001
                objectName: "eye glint.001"
                position: Qt.vector3d(-0.025, 0.03, 0.014)
                scale: Qt.vector3d(0.018, 0.019, 0.01)
                source: "meshes/sphere_043_mesh.mesh"
                materials: [
                    white_sneaker_soles_material
                ]
            }
        }
        Node {
            id: leftBrowPivot
            objectName: "leftBrowPivot"
            position: Qt.vector3d(-0.29, 4.94, 0.5)
            Model {
                id: eyebrow
                objectName: "eyebrow"
                position: Qt.vector3d(0, 0, 0)
                scale: Qt.vector3d(0.19, 0.06, 0.05)
                source: "meshes/sphere_041_mesh.mesh"
                materials: [
                    dark_wavy_hair_material
                ]
            }
        }
        Node {
            id: rightBrowPivot
            objectName: "rightBrowPivot"
            position: Qt.vector3d(0.29, 4.94, 0.5)
            Model {
                id: eyebrow_001
                objectName: "eyebrow.001"
                position: Qt.vector3d(0, 0, 0)
                scale: Qt.vector3d(0.19, 0.06, 0.05)
                source: "meshes/sphere_044_mesh.mesh"
                materials: [
                    dark_wavy_hair_material
                ]
            }
        }
        Model {
            id: face
            objectName: "face"
            position: Qt.vector3d(0, 4.58, 0.04)
            scale: Qt.vector3d(0.64, 0.62, 0.54)
            source: "meshes/sphere_028_mesh.mesh"
            materials: [
                warm_skin_material
            ]
        }
        Model {
            id: hair_back
            objectName: "hair back"
            position: Qt.vector3d(0, 4.66, -0.28)
            scale: Qt.vector3d(0.62, 0.48, 0.42)
            source: "meshes/sphere_036_mesh.mesh"
            materials: [
                dark_wavy_hair_material
            ]
        }
        Model {
            id: hair_back_wave
            objectName: "hair back wave"
            source: "meshes/hair_back_wave_mesh.mesh"
            materials: [
                dark_wavy_hair_material
            ]
        }
        Model {
            id: hair_back_wave_001
            objectName: "hair back wave.001"
            source: "meshes/hair_back_wave_001_mesh.mesh"
            materials: [
                dark_wavy_hair_material
            ]
        }
        Model {
            id: hair_cap
            objectName: "hair cap"
            position: Qt.vector3d(0, 5.05, -0.08)
            scale: Qt.vector3d(0.68, 0.48, 0.6)
            source: "meshes/sphere_035_mesh.mesh"
            materials: [
                dark_wavy_hair_material
            ]
        }
        Model {
            id: hair_curl
            objectName: "hair curl"
            source: "meshes/hair_curl_mesh.mesh"
            materials: [
                dark_wavy_hair_material
            ]
        }
        Model {
            id: hair_curl_001
            objectName: "hair curl.001"
            source: "meshes/hair_curl_001_mesh.mesh"
            materials: [
                dark_wavy_hair_material
            ]
        }
        Model {
            id: hair_side_left
            objectName: "hair side left"
            position: Qt.vector3d(-0.56, 4.72, -0.02)
            scale: Qt.vector3d(0.24, 0.42, 0.38)
            source: "meshes/sphere_037_mesh.mesh"
            materials: [
                dark_wavy_hair_material
            ]
        }
        Model {
            id: hair_side_right
            objectName: "hair side right"
            position: Qt.vector3d(0.56, 4.72, -0.02)
            scale: Qt.vector3d(0.24, 0.42, 0.38)
            source: "meshes/sphere_038_mesh.mesh"
            materials: [
                dark_wavy_hair_material
            ]
        }
        Model {
            id: hair_wave_fringe
            objectName: "hair wave fringe"
            source: "meshes/hair_wave_fringe_mesh.mesh"
            materials: [
                dark_wavy_hair_material
            ]
        }
        Model {
            id: hair_wave_fringe_001
            objectName: "hair wave fringe.001"
            source: "meshes/hair_wave_fringe_001_mesh.mesh"
            materials: [
                dark_wavy_hair_material
            ]
        }
        Model {
            id: hair_wave_middle
            objectName: "hair wave middle"
            source: "meshes/hair_wave_middle_mesh.mesh"
            materials: [
                dark_wavy_hair_material
            ]
        }
        Model {
            id: hair_wave_middle_001
            objectName: "hair wave middle.001"
            source: "meshes/hair_wave_middle_001_mesh.mesh"
            materials: [
                dark_wavy_hair_material
            ]
        }
        Model {
            id: hair_wave_top
            objectName: "hair wave top"
            source: "meshes/hair_wave_top_mesh.mesh"
            materials: [
                dark_wavy_hair_material
            ]
        }
        Model {
            id: hair_wave_top_001
            objectName: "hair wave top.001"
            source: "meshes/hair_wave_top_001_mesh.mesh"
            materials: [
                dark_wavy_hair_material
            ]
        }
        Node {
            id: lowerArmPivot
            objectName: "lowerArmPivot"
            position: Qt.vector3d(0.66, 3.6, 0.0)
            Model {
                id: lower_upper_sleeve
                objectName: "lower upper sleeve"
                position: Qt.vector3d(0.12, -0.275, 0.01)
                rotation: Qt.quaternion(0.150783, 0.720269, 0.138741, -0.662743)
                scale: Qt.vector3d(1, 1, 1)
                source: "meshes/cylinder_004_mesh.mesh"
                materials: [
                    charcoal_bomber_jacket_material
                ]
            }
            Model {
                id: lower_shoulder
                objectName: "lower shoulder"
                position: Qt.vector3d(0, 0, 0)
                scale: Qt.vector3d(0.24, 0.24, 0.23)
                source: "meshes/sphere_018_mesh.mesh"
                materials: [
                    charcoal_bomber_jacket_material
                ]
            }
            Model {
                id: lower_forearm
                objectName: "lower forearm"
                position: Qt.vector3d(0.1, -0.715, 0.08)
                rotation: Qt.quaternion(0.304009, 0.77752, -0.200463, 0.512694)
                scale: Qt.vector3d(1, 1, 1)
                source: "meshes/cylinder_005_mesh.mesh"
                materials: [
                    charcoal_bomber_jacket_material
                ]
            }
            Model {
                id: lower_cuff
                objectName: "lower cuff"
                position: Qt.vector3d(-0.05, -0.89, 0.15)
                rotation: Qt.quaternion(0.969686, 0.171449, -0.171449, 0.0303136)
                scale: Qt.vector3d(1, 1, 1)
                source: "meshes/cube_026_mesh.mesh"
                materials: [
                    subtle_jacket_details_material
                ]
            }
            Model {
                id: hand_resting_at_pocket
                objectName: "hand resting at pocket"
                position: Qt.vector3d(-0.14, -1.06, 0.3)
                scale: Qt.vector3d(0.13, 0.16, 0.1)
                source: "meshes/sphere_019_mesh.mesh"
                materials: [
                    warm_skin_material
                ]
            }
        }
        Model {
            id: hood
            objectName: "hood"
            position: Qt.vector3d(0, 3.82, -0.3)
            scale: Qt.vector3d(0.48, 0.34, 0.3)
            source: "meshes/sphere_014_mesh.mesh"
            materials: [
                dark_hoodie_material
            ]
        }
        Model {
            id: hood_drawstring
            objectName: "hood drawstring"
            position: Qt.vector3d(-0.11, 3.4, 0.445)
            rotation: Qt.quaternion(0.0156203, 0.999878, 0, 0)
            scale: Qt.vector3d(1, 1, 1)
            source: "meshes/cylinder_002_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: hood_drawstring_tip
            objectName: "hood drawstring tip"
            position: Qt.vector3d(-0.11, 3.21, 0.45)
            scale: Qt.vector3d(0.026, 0.042, 0.026)
            source: "meshes/sphere_016_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: hood_drawstring_tip_001
            objectName: "hood drawstring tip.001"
            position: Qt.vector3d(0.11, 3.21, 0.45)
            scale: Qt.vector3d(0.026, 0.042, 0.026)
            source: "meshes/sphere_017_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: hood_drawstring_001
            objectName: "hood drawstring.001"
            position: Qt.vector3d(0.11, 3.4, 0.445)
            rotation: Qt.quaternion(0.0156203, 0.999878, 0, 0)
            scale: Qt.vector3d(1, 1, 1)
            source: "meshes/cylinder_003_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: hoodie_body
            objectName: "hoodie body"
            position: Qt.vector3d(0, 3.05, 0)
            scale: Qt.vector3d(0.57, 0.72, 0.34)
            source: "meshes/sphere_013_mesh.mesh"
            materials: [
                dark_hoodie_material
            ]
        }
        Model {
            id: hoodie_collar
            objectName: "hoodie collar"
            position: Qt.vector3d(0, 3.66, 0.3)
            scale: Qt.vector3d(0.26, 0.22, 0.14)
            source: "meshes/sphere_015_mesh.mesh"
            materials: [
                dark_hoodie_material
            ]
        }
        Model {
            id: jacket_chest_patch
            objectName: "jacket chest patch"
            position: Qt.vector3d(0.33, 3.44, 0.385)
            source: "meshes/cube_019_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: jacket_collar
            objectName: "jacket collar"
            position: Qt.vector3d(-0.3, 3.76, 0.32)
            rotation: Qt.quaternion(0.993956, 0, -0.109778, 0)
            scale: Qt.vector3d(1, 1, 1)
            source: "meshes/cube_022_mesh.mesh"
            materials: [
                charcoal_bomber_jacket_material
            ]
        }
        Model {
            id: jacket_collar_001
            objectName: "jacket collar.001"
            position: Qt.vector3d(0.3, 3.76, 0.32)
            rotation: Qt.quaternion(0.993956, 0, 0.109778, 0)
            scale: Qt.vector3d(1, 1, 1)
            source: "meshes/cube_025_mesh.mesh"
            materials: [
                charcoal_bomber_jacket_material
            ]
        }
        Model {
            id: jacket_pocket
            objectName: "jacket pocket"
            position: Qt.vector3d(-0.33, 2.8, 0.35)
            source: "meshes/cube_020_mesh.mesh"
            materials: [
                charcoal_bomber_jacket_material
            ]
        }
        Model {
            id: jacket_pocket_welt
            objectName: "jacket pocket welt"
            position: Qt.vector3d(-0.33, 2.93, 0.385)
            source: "meshes/cube_021_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: jacket_pocket_welt_001
            objectName: "jacket pocket welt.001"
            position: Qt.vector3d(0.33, 2.93, 0.385)
            source: "meshes/cube_024_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: jacket_pocket_001
            objectName: "jacket pocket.001"
            position: Qt.vector3d(0.33, 2.8, 0.35)
            source: "meshes/cube_023_mesh.mesh"
            materials: [
                charcoal_bomber_jacket_material
            ]
        }
        Model {
            id: jacket_ribbed_hem
            objectName: "jacket ribbed hem"
            position: Qt.vector3d(0, 2.42, 0.01)
            source: "meshes/cube_016_mesh.mesh"
            materials: [
                charcoal_bomber_jacket_material
            ]
        }
        Model {
            id: jacket_zip_pull
            objectName: "jacket zip pull"
            position: Qt.vector3d(0, 2.86, 0.415)
            source: "meshes/cube_018_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: jacket_zipper
            objectName: "jacket zipper"
            position: Qt.vector3d(0, 3.08, 0.385)
            source: "meshes/cube_017_mesh.mesh"
            materials: [
                zipper_material
            ]
        }
        Model {
            id: jaw
            objectName: "jaw"
            position: Qt.vector3d(0, 4.28, 0.1)
            scale: Qt.vector3d(0.5, 0.42, 0.42)
            source: "meshes/sphere_029_mesh.mesh"
            materials: [
                warm_skin_material
            ]
        }
        Node {
            id: leftLegPivot
            objectName: "leftLegPivot"
            position: Qt.vector3d(-0.29, 2.2, 0.0)
            Model {
                id: left_upper_trouser
                objectName: "left upper trouser"
                position: Qt.vector3d(0, -0.6, 0)
                scale: Qt.vector3d(0.37, 0.74, 0.41)
                source: "meshes/sphere_003_mesh.mesh"
                materials: [
                    light_grey_sweatpants_material
                ]
            }
            Node {
                id: leftKneePivot
                objectName: "leftKneePivot"
                position: Qt.vector3d(0.0, -0.8800000000000001, 0.0)
                Model {
                    id: left_lower_trouser
                    objectName: "left lower trouser"
                    position: Qt.vector3d(0, -0.44, 0)
                    scale: Qt.vector3d(0.35, 0.56, 0.39)
                    source: "meshes/sphere_004_mesh.mesh"
                    materials: [
                        light_grey_sweatpants_material
                    ]
                }
                Model {
                    id: left_ankle_cuff
                    objectName: "left ankle cuff"
                    position: Qt.vector3d(0, -0.75, 0)
                    scale: Qt.vector3d(0.27, 0.15, 0.29)
                    source: "meshes/sphere_005_mesh.mesh"
                    materials: [
                        sweatpant_cuff_material
                    ]
                }
                Model {
                    id: left_sneaker
                    objectName: "left sneaker"
                    position: Qt.vector3d(0, -0.97, 0.05)
                    source: "meshes/cube_002_mesh.mesh"
                    materials: [
                        black_sneakers_material
                    ]
                }
                Model {
                    id: left_sneaker_sole
                    objectName: "left sneaker sole"
                    position: Qt.vector3d(0, -1.19, 0.1)
                    source: "meshes/cube_001_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: left_sneaker_toe
                    objectName: "left sneaker toe"
                    position: Qt.vector3d(0, -1.04, 0.45)
                    scale: Qt.vector3d(0.25, 0.16, 0.24)
                    source: "meshes/sphere_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: left_sneaker_tongue
                    objectName: "left sneaker tongue"
                    position: Qt.vector3d(0, -0.79, 0.08)
                    source: "meshes/cube_003_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: left_sneaker_flash
                    objectName: "left sneaker flash"
                    position: Qt.vector3d(-0.255, -1, 0.12)
                    source: "meshes/cube_007_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: left_lace_1
                    objectName: "left lace 1"
                    position: Qt.vector3d(0, -0.78, 0.34)
                    source: "meshes/cube_004_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: left_lace_2
                    objectName: "left lace 2"
                    position: Qt.vector3d(0, -0.81, 0.19)
                    source: "meshes/cube_005_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: left_lace_3
                    objectName: "left lace 3"
                    position: Qt.vector3d(0, -0.84, 0.04)
                    source: "meshes/cube_006_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
            }
        }














        Model {
            id: neck
            objectName: "neck"
            position: Qt.vector3d(0, 3.92, 0)
            scale: Qt.vector3d(0.22, 0.22, 0.22)
            source: "meshes/sphere_027_mesh.mesh"
            materials: [
                warm_skin_material
            ]
        }
        Model {
            id: nose
            objectName: "nose"
            position: Qt.vector3d(0, 4.45, 0.57)
            scale: Qt.vector3d(0.065, 0.06, 0.08)
            source: "meshes/sphere_034_mesh.mesh"
            materials: [
                warm_skin_material
            ]
        }
        Node {
            id: raisedArmPivot
            objectName: "raisedArmPivot"
            position: Qt.vector3d(-0.66, 3.6, 0.0)
            Model {
                id: raised_upper_sleeve
                objectName: "raised upper sleeve"
                position: Qt.vector3d(-0.18, -0.08, 0.03)
                rotation: Qt.quaternion(0.417398, 0.638732, -0.353589, 0.541087)
                source: "meshes/cylinder_006_mesh.mesh"
                materials: [
                    charcoal_bomber_jacket_material
                ]
            }
            Model {
                id: raised_shoulder
                objectName: "raised shoulder"
                position: Qt.vector3d(0, 0, 0)
                scale: Qt.vector3d(0.24, 0.24, 0.23)
                source: "meshes/sphere_020_mesh.mesh"
                materials: [
                    charcoal_bomber_jacket_material
                ]
            }
            Model {
                id: raised_forearm
                objectName: "raised forearm"
                position: Qt.vector3d(-0.4, 0.1, 0.08)
                rotation: Qt.quaternion(0.847567, 0.0723617, -0.523826, 0.044722)
                source: "meshes/cylinder_007_mesh.mesh"
                materials: [
                    charcoal_bomber_jacket_material
                ]
            }
            Model {
                id: raised_cuff
                objectName: "raised cuff"
                position: Qt.vector3d(-0.44, 0.38, 0.1)
                source: "meshes/cube_027_mesh.mesh"
                materials: [
                    subtle_jacket_details_material
                ]
            }
            Model {
                id: waving_palm
                objectName: "waving palm"
                position: Qt.vector3d(-0.45, 0.56, 0.12)
                scale: Qt.vector3d(0.17, 0.21, 0.11)
                source: "meshes/sphere_021_mesh.mesh"
                materials: [
                    warm_skin_material
                ]
            }
            Model {
                id: wave_finger_1
                objectName: "wave finger 1"
                position: Qt.vector3d(-0.6005, 0.79, 0.12)
                rotation: Qt.quaternion(0.706533, 0.0284871, -0.706533, 0.0284864)
                source: "meshes/cylinder_008_mesh.mesh"
                materials: [
                    warm_skin_material
                ]
            }
            Model {
                id: wave_finger_2
                objectName: "wave finger 2"
                position: Qt.vector3d(-0.50375, 0.83, 0.12)
                rotation: Qt.quaternion(0.707064, 0.007798, -0.707064, 0.00779723)
                scale: Qt.vector3d(1, 1, 1)
                source: "meshes/cylinder_009_mesh.mesh"
                materials: [
                    warm_skin_material
                ]
            }
            Model {
                id: wave_finger_3
                objectName: "wave finger 3"
                position: Qt.vector3d(-0.407, 0.82, 0.12)
                rotation: Qt.quaternion(0.707076, 0.00662874, 0.707076, -0.00662787)
                source: "meshes/cylinder_010_mesh.mesh"
                materials: [
                    warm_skin_material
                ]
            }
            Model {
                id: wave_finger_4
                objectName: "wave finger 4"
                position: Qt.vector3d(-0.31025, 0.75, 0.12)
                rotation: Qt.quaternion(0.706078, 0.0381343, 0.706078, -0.0381344)
                source: "meshes/cylinder_011_mesh.mesh"
                materials: [
                    warm_skin_material
                ]
            }
            Model {
                id: wave_fingertip_1
                objectName: "wave fingertip 1"
                position: Qt.vector3d(-0.611, 0.92, 0.12)
                scale: Qt.vector3d(0.048, 0.055, 0.042)
                source: "meshes/sphere_022_mesh.mesh"
                materials: [
                    warm_skin_material
                ]
            }
            Model {
                id: wave_fingertip_2
                objectName: "wave fingertip 2"
                position: Qt.vector3d(-0.5075, 1, 0.12)
                scale: Qt.vector3d(0.048, 0.055, 0.042)
                source: "meshes/sphere_023_mesh.mesh"
                materials: [
                    warm_skin_material
                ]
            }
            Model {
                id: wave_fingertip_3
                objectName: "wave fingertip 3"
                position: Qt.vector3d(-0.404, 0.98, 0.12)
                scale: Qt.vector3d(0.048, 0.055, 0.042)
                source: "meshes/sphere_024_mesh.mesh"
                materials: [
                    warm_skin_material
                ]
            }
            Model {
                id: wave_fingertip_4
                objectName: "wave fingertip 4"
                position: Qt.vector3d(-0.3005, 0.84, 0.12)
                scale: Qt.vector3d(0.048, 0.055, 0.042)
                source: "meshes/sphere_025_mesh.mesh"
                materials: [
                    warm_skin_material
                ]
            }
            Model {
                id: wave_thumb
                objectName: "wave thumb"
                position: Qt.vector3d(-0.635, 0.55, 0.135)
                rotation: Qt.quaternion(0.669582, 0.291409, -0.62643, 0.272628)
                source: "meshes/cylinder_012_mesh.mesh"
                materials: [
                    warm_skin_material
                ]
            }
            Model {
                id: wave_thumb_tip
                objectName: "wave thumb tip"
                position: Qt.vector3d(-0.72, 0.64, 0.14)
                scale: Qt.vector3d(0.055, 0.06, 0.048)
                source: "meshes/sphere_026_mesh.mesh"
                materials: [
                    warm_skin_material
                ]
            }
        }



        Node {
            id: rightLegPivot
            objectName: "rightLegPivot"
            position: Qt.vector3d(0.29, 2.2, 0.0)
            Model {
                id: right_upper_trouser
                objectName: "right upper trouser"
                position: Qt.vector3d(0, -0.6, 0)
                scale: Qt.vector3d(0.37, 0.74, 0.41)
                source: "meshes/sphere_006_mesh.mesh"
                materials: [
                    light_grey_sweatpants_material
                ]
            }
            Model {
                id: swoosh_main
                objectName: "swoosh main"
                position: Qt.vector3d(-0.29, -2.2, 0)
                source: "meshes/swoosh_main_mesh.mesh"
                materials: [
                    white_sneaker_soles_material
                ]
            }
            Model {
                id: swoosh_tail
                objectName: "swoosh tail"
                position: Qt.vector3d(-0.29, -2.2, 0)
                source: "meshes/swoosh_tail_mesh.mesh"
                materials: [
                    white_sneaker_soles_material
                ]
            }
            Node {
                id: rightKneePivot
                objectName: "rightKneePivot"
                position: Qt.vector3d(0.0, -0.8800000000000001, 0.0)
                Model {
                    id: right_lower_trouser
                    objectName: "right lower trouser"
                    position: Qt.vector3d(0, -0.44, 0)
                    scale: Qt.vector3d(0.35, 0.56, 0.39)
                    source: "meshes/sphere_007_mesh.mesh"
                    materials: [
                        light_grey_sweatpants_material
                    ]
                }
                Model {
                    id: right_ankle_cuff
                    objectName: "right ankle cuff"
                    position: Qt.vector3d(0, -0.75, 0)
                    scale: Qt.vector3d(0.27, 0.15, 0.29)
                    source: "meshes/sphere_008_mesh.mesh"
                    materials: [
                        sweatpant_cuff_material
                    ]
                }
                Model {
                    id: right_sneaker
                    objectName: "right sneaker"
                    position: Qt.vector3d(0, -0.97, 0.05)
                    source: "meshes/cube_009_mesh.mesh"
                    materials: [
                        black_sneakers_material
                    ]
                }
                Model {
                    id: right_sneaker_sole
                    objectName: "right sneaker sole"
                    position: Qt.vector3d(0, -1.19, 0.1)
                    source: "meshes/cube_008_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: right_sneaker_toe
                    objectName: "right sneaker toe"
                    position: Qt.vector3d(0, -1.04, 0.45)
                    scale: Qt.vector3d(0.25, 0.16, 0.24)
                    source: "meshes/sphere_001_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: right_sneaker_tongue
                    objectName: "right sneaker tongue"
                    position: Qt.vector3d(0, -0.79, 0.08)
                    source: "meshes/cube_010_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: right_sneaker_flash
                    objectName: "right sneaker flash"
                    position: Qt.vector3d(0.255, -1, 0.12)
                    source: "meshes/cube_014_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: right_lace_1
                    objectName: "right lace 1"
                    position: Qt.vector3d(0, -0.78, 0.34)
                    source: "meshes/cube_011_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: right_lace_2
                    objectName: "right lace 2"
                    position: Qt.vector3d(0, -0.81, 0.19)
                    source: "meshes/cube_012_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: right_lace_3
                    objectName: "right lace 3"
                    position: Qt.vector3d(0, -0.84, 0.04)
                    source: "meshes/cube_013_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
            }
        }










        Node {
            id: seatPivot
            objectName: "seatPivot"
            position: Qt.vector3d(0.0, 1.45, 0.0)
            visible: false
            Model {
                id: seat_cushion
                objectName: "seat cushion"
                position: Qt.vector3d(0, 0, 0)
                source: "meshes/cube_035_mesh.mesh"
                materials: [
                    stool_wood_material
                ]
            }
            Model {
                id: seat_leg_1
                objectName: "seat leg 1"
                position: Qt.vector3d(-0.34, -0.73, 0.22)
                source: "meshes/cube_036_mesh.mesh"
                materials: [
                    stool_wood_material
                ]
            }
            Model {
                id: seat_leg_2
                objectName: "seat leg 2"
                position: Qt.vector3d(0.34, -0.73, 0.22)
                source: "meshes/cube_037_mesh.mesh"
                materials: [
                    stool_wood_material
                ]
            }
            Model {
                id: seat_leg_3
                objectName: "seat leg 3"
                position: Qt.vector3d(-0.34, -0.73, -0.22)
                source: "meshes/cube_038_mesh.mesh"
                materials: [
                    stool_wood_material
                ]
            }
            Model {
                id: seat_leg_4
                objectName: "seat leg 4"
                position: Qt.vector3d(0.34, -0.73, -0.22)
                source: "meshes/cube_039_mesh.mesh"
                materials: [
                    stool_wood_material
                ]
            }
        }




        Model {
            id: smile
            objectName: "smile"
            source: "meshes/smile_mesh.mesh"
            materials: [
                smile_material
            ]
        }
        Model {
            id: sunglasses_bridge
            objectName: "sunglasses bridge"
            position: Qt.vector3d(0, 4.69, 0.625)
            source: "meshes/cube_034_mesh.mesh"
            materials: [
                black_sunglasses_material
            ]
        }
        Model {
            id: sunglasses_frame
            objectName: "sunglasses frame"
            position: Qt.vector3d(-0.29, 4.67, 0.605)
            source: "meshes/cube_028_mesh.mesh"
            materials: [
                black_sunglasses_material
            ]
        }
        Model {
            id: sunglasses_frame_001
            objectName: "sunglasses frame.001"
            position: Qt.vector3d(0.29, 4.67, 0.605)
            source: "meshes/cube_031_mesh.mesh"
            materials: [
                black_sunglasses_material
            ]
        }
        Model {
            id: sunglasses_lens
            objectName: "sunglasses lens"
            position: Qt.vector3d(-0.29, 4.67, 0.648)
            source: "meshes/cube_029_mesh.mesh"
            materials: [
                dark_sunglass_lens_material
            ]
        }
        Model {
            id: sunglasses_lens_001
            objectName: "sunglasses lens.001"
            position: Qt.vector3d(0.29, 4.67, 0.648)
            source: "meshes/cube_032_mesh.mesh"
            materials: [
                dark_sunglass_lens_material
            ]
        }
        Model {
            id: sunglasses_temple
            objectName: "sunglasses temple"
            position: Qt.vector3d(-0.57, 4.68, 0.3)
            source: "meshes/cube_030_mesh.mesh"
            materials: [
                black_sunglasses_material
            ]
        }
        Model {
            id: sunglasses_temple_001
            objectName: "sunglasses temple.001"
            position: Qt.vector3d(0.57, 4.68, 0.3)
            source: "meshes/cube_033_mesh.mesh"
            materials: [
                black_sunglasses_material
            ]
        }
        Model {
            id: sweatpant_drawstring
            objectName: "sweatpant drawstring"
            position: Qt.vector3d(-0.07, 2.285, 0.39)
            rotation: Qt.quaternion(0.036961, 0.999317, 0, 0)
            scale: Qt.vector3d(1, 1, 1)
            source: "meshes/cylinder_mesh.mesh"
            materials: [
                white_sneaker_soles_material
            ]
        }
        Model {
            id: sweatpant_drawstring_tip
            objectName: "sweatpant drawstring tip"
            position: Qt.vector3d(-0.07, 2.12, 0.4)
            scale: Qt.vector3d(0.028, 0.045, 0.028)
            source: "meshes/sphere_009_mesh.mesh"
            materials: [
                white_sneaker_soles_material
            ]
        }
        Model {
            id: sweatpant_drawstring_tip_001
            objectName: "sweatpant drawstring tip.001"
            position: Qt.vector3d(0.07, 2.12, 0.4)
            scale: Qt.vector3d(0.028, 0.045, 0.028)
            source: "meshes/sphere_011_mesh.mesh"
            materials: [
                white_sneaker_soles_material
            ]
        }
        Model {
            id: sweatpant_drawstring_001
            objectName: "sweatpant drawstring.001"
            position: Qt.vector3d(0.07, 2.285, 0.39)
            rotation: Qt.quaternion(0.036961, 0.999317, 0, 0)
            scale: Qt.vector3d(1, 1, 1)
            source: "meshes/cylinder_001_mesh.mesh"
            materials: [
                white_sneaker_soles_material
            ]
        }
        Model {
            id: sweatpant_pocket
            objectName: "sweatpant pocket"
            position: Qt.vector3d(-0.43, 2.2, 0.16)
            scale: Qt.vector3d(0.16, 0.16, 0.2)
            source: "meshes/sphere_010_mesh.mesh"
            materials: [
                light_grey_sweatpants_material
            ]
        }
        Model {
            id: sweatpant_pocket_001
            objectName: "sweatpant pocket.001"
            position: Qt.vector3d(0.43, 2.2, 0.16)
            scale: Qt.vector3d(0.16, 0.16, 0.2)
            source: "meshes/sphere_012_mesh.mesh"
            materials: [
                light_grey_sweatpants_material
            ]
        }
        Model {
            id: sweatpants_hips
            objectName: "sweatpants hips"
            position: Qt.vector3d(0, 2.38, 0)
            scale: Qt.vector3d(0.54, 0.3, 0.37)
            source: "meshes/sphere_002_mesh.mesh"
            materials: [
                light_grey_sweatpants_material
            ]
        }















    }

    // Animations:
}
