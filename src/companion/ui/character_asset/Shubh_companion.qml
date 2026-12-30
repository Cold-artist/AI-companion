import QtQuick
import QtQuick3D

Node {
    id: root
    objectName: "Root"
    property alias leftLegPivotNode: leftLegPivot
    property alias rightLegPivotNode: rightLegPivot
    property alias leftArmPivotNode: leftArmPivot
    property alias rightArmPivotNode: rightArmPivot
    property alias leftBrowPivotNode: leftBrowPivot
    property alias rightBrowPivotNode: rightBrowPivot
    property alias leftEyePivotNode: leftEyePivot
    property alias rightEyePivotNode: rightEyePivot
    property alias leftKneePivotNode: leftKneePivot
    property alias rightKneePivotNode: rightKneePivot

    // Resources
    PrincipledMaterial {
        id: charcoal_bomber_jacket_material
        objectName: "charcoal bomber jacket"
        baseColor: "#ff3e4246"
        roughness: 0.5799999833106995
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: warm_skin_material
        objectName: "warm skin"
        baseColor: "#fff2ceb4"
        roughness: 0.6800000071525574
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: white_sneaker_soles_material
        objectName: "white sneaker soles"
        baseColor: "#fff7f7f3"
        roughness: 0.6000000238418579
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: dark_wavy_hair_material
        objectName: "dark wavy hair"
        baseColor: "#ff2f2b2d"
        roughness: 0.47999998927116394
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: dark_hoodie_material
        objectName: "dark hoodie"
        baseColor: "#ff222427"
        roughness: 0.8500000238418579
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: subtle_jacket_details_material
        objectName: "subtle jacket details"
        baseColor: "#ff7b8186"
        metalness: 0.20000000298023224
        roughness: 0.44999998807907104
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: jacket_cuffs_and_hem_material
        objectName: "jacket cuffs and hem"
        baseColor: "#ff32353a"
        roughness: 0.800000011920929
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: zipper_material
        objectName: "zipper"
        baseColor: "#ffa9abaf"
        metalness: 0.5
        roughness: 0.3499999940395355
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: sweatpant_cuff_material
        objectName: "sweatpant cuff"
        baseColor: "#ffc5c8ca"
        roughness: 0.8500000238418579
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: light_grey_sweatpants_material
        objectName: "light grey sweatpants"
        baseColor: "#ffd0d3d4"
        roughness: 0.8500000238418579
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: black_sneakers_material
        objectName: "black sneakers"
        baseColor: "#ff27292d"
        roughness: 0.550000011920929
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: smile_material
        objectName: "smile"
        baseColor: "#ff8b504b"
        roughness: 0.699999988079071
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: black_sunglasses_material
        objectName: "black sunglasses"
        baseColor: "#ff16191f"
        metalness: 0.10000000149011612
        roughness: 0.2199999988079071
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: dark_brown_sunglass_lens_material
        objectName: "dark brown sunglass lens"
        baseColor: "#ff423732"
        roughness: 0.07999999821186066
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: dark_eyes_material
        objectName: "dark eyes"
        baseColor: "#ff271c19"
        roughness: 0.18000000715255737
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
            position: Qt.vector3d(0, 3.33, 0.01)
            source: "meshes/cube_015_mesh.mesh"
            materials: [
                charcoal_bomber_jacket_material
            ]
        }
        Model {
            id: ear
            objectName: "ear"
            position: Qt.vector3d(-0.66, 4.66, 0.02)
            scale: Qt.vector3d(0.1, 0.17, 0.12)
            source: "meshes/sphere_024_mesh.mesh"
            materials: [
                warm_skin_material
            ]
        }
        Model {
            id: ear_001
            objectName: "ear.001"
            position: Qt.vector3d(0.66, 4.66, 0.02)
            scale: Qt.vector3d(0.1, 0.17, 0.12)
            source: "meshes/sphere_025_mesh.mesh"
            materials: [
                warm_skin_material
            ]
        }
        Node {
            id: leftEyePivot
            objectName: "leftEyePivot"
            position: Qt.vector3d(-0.3, 4.8, 0.695)
            Model {
                id: visible_eye_behind_lens
                objectName: "visible eye behind lens"
                position: Qt.vector3d(0, 0, 0)
                scale: Qt.vector3d(0.105, 0.095, 0.024)
                source: "meshes/sphere_031_mesh.mesh"
                materials: [
                    dark_eyes_material
                ]
            }
            Model {
                id: eye_glint
                objectName: "eye glint"
                position: Qt.vector3d(0.032, 0.04, 0.015)
                scale: Qt.vector3d(0.022, 0.023, 0.01)
                source: "meshes/sphere_032_mesh.mesh"
                materials: [
                    white_sneaker_soles_material
                ]
            }
        }
        Node {
            id: rightEyePivot
            objectName: "rightEyePivot"
            position: Qt.vector3d(0.3, 4.8, 0.695)
            Model {
                id: visible_eye_behind_lens_001
                objectName: "visible eye behind lens.001"
                position: Qt.vector3d(0, 0, 0)
                scale: Qt.vector3d(0.105, 0.095, 0.024)
                source: "meshes/sphere_034_mesh.mesh"
                materials: [
                    dark_eyes_material
                ]
            }
            Model {
                id: eye_glint_001
                objectName: "eye glint.001"
                position: Qt.vector3d(-0.032, 0.04, 0.015)
                scale: Qt.vector3d(0.022, 0.023, 0.01)
                source: "meshes/sphere_035_mesh.mesh"
                materials: [
                    white_sneaker_soles_material
                ]
            }
        }
        Node {
            id: leftBrowPivot
            objectName: "leftBrowPivot"
            position: Qt.vector3d(-0.3, 5.13, 0.545)
            Model {
                id: eyebrow
                objectName: "eyebrow"
                position: Qt.vector3d(0, 0, 0)
                scale: Qt.vector3d(0.22, 0.065, 0.05)
                source: "meshes/sphere_033_mesh.mesh"
                materials: [
                    dark_wavy_hair_material
                ]
            }
        }
        Node {
            id: rightBrowPivot
            objectName: "rightBrowPivot"
            position: Qt.vector3d(0.3, 5.13, 0.545)
            Model {
                id: eyebrow_001
                objectName: "eyebrow.001"
                position: Qt.vector3d(0, 0, 0)
                scale: Qt.vector3d(0.22, 0.065, 0.05)
                source: "meshes/sphere_036_mesh.mesh"
                materials: [
                    dark_wavy_hair_material
                ]
            }
        }
        Model {
            id: face
            objectName: "face"
            position: Qt.vector3d(0, 4.72, 0.04)
            scale: Qt.vector3d(0.66, 0.6, 0.55)
            source: "meshes/sphere_022_mesh.mesh"
            materials: [
                warm_skin_material
            ]
        }
        Model {
            id: hair_back
            objectName: "hair back"
            position: Qt.vector3d(0, 4.82, -0.26)
            scale: Qt.vector3d(0.66, 0.55, 0.44)
            source: "meshes/sphere_028_mesh.mesh"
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
            position: Qt.vector3d(0, 5.3, -0.06)
            scale: Qt.vector3d(0.72, 0.46, 0.62)
            source: "meshes/sphere_027_mesh.mesh"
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
            position: Qt.vector3d(-0.6, 4.88, -0.04)
            scale: Qt.vector3d(0.22, 0.42, 0.4)
            source: "meshes/sphere_029_mesh.mesh"
            materials: [
                dark_wavy_hair_material
            ]
        }
        Model {
            id: hair_side_right
            objectName: "hair side right"
            position: Qt.vector3d(0.6, 4.88, -0.04)
            scale: Qt.vector3d(0.22, 0.42, 0.4)
            source: "meshes/sphere_030_mesh.mesh"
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
        Model {
            id: hood
            objectName: "hood"
            position: Qt.vector3d(0, 4.06, -0.32)
            scale: Qt.vector3d(0.5, 0.36, 0.32)
            source: "meshes/sphere_011_mesh.mesh"
            materials: [
                dark_hoodie_material
            ]
        }
        Model {
            id: hood_drawstring
            objectName: "hood drawstring"
            position: Qt.vector3d(-0.11, 3.66, 0.465)
            rotation: Qt.quaternion(0.0156203, 0.999878, 0, 0)
            scale: Qt.vector3d(1, 1, 1)
            source: "meshes/cone_006_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: hood_drawstring_tip
            objectName: "hood drawstring tip"
            position: Qt.vector3d(-0.11, 3.47, 0.47)
            scale: Qt.vector3d(0.026, 0.042, 0.026)
            source: "meshes/sphere_013_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: hood_drawstring_tip_001
            objectName: "hood drawstring tip.001"
            position: Qt.vector3d(0.11, 3.47, 0.47)
            scale: Qt.vector3d(0.026, 0.042, 0.026)
            source: "meshes/sphere_014_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: hood_drawstring_001
            objectName: "hood drawstring.001"
            position: Qt.vector3d(0.11, 3.66, 0.465)
            rotation: Qt.quaternion(0.0156203, 0.999878, 0, 0)
            scale: Qt.vector3d(1, 1, 1)
            source: "meshes/cone_007_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: hoodie_body
            objectName: "hoodie body"
            position: Qt.vector3d(0, 3.25, 0)
            scale: Qt.vector3d(0.58, 0.74, 0.36)
            source: "meshes/sphere_010_mesh.mesh"
            materials: [
                dark_hoodie_material
            ]
        }
        Model {
            id: hoodie_collar
            objectName: "hoodie collar"
            position: Qt.vector3d(0, 3.9, 0.32)
            scale: Qt.vector3d(0.28, 0.24, 0.15)
            source: "meshes/sphere_012_mesh.mesh"
            materials: [
                dark_hoodie_material
            ]
        }
        Model {
            id: jacket_chest_patch
            objectName: "jacket chest patch"
            position: Qt.vector3d(0.36, 3.68, 0.405)
            source: "meshes/cube_019_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: jacket_collar
            objectName: "jacket collar"
            position: Qt.vector3d(-0.26, 3.98, 0.34)
            rotation: Qt.quaternion(0.990216, 0, -0.139543, 0)
            source: "meshes/cube_022_mesh.mesh"
            materials: [
                charcoal_bomber_jacket_material
            ]
        }
        Model {
            id: jacket_collar_001
            objectName: "jacket collar.001"
            position: Qt.vector3d(0.26, 3.98, 0.34)
            rotation: Qt.quaternion(0.990216, 0, 0.139543, 0)
            source: "meshes/cube_025_mesh.mesh"
            materials: [
                charcoal_bomber_jacket_material
            ]
        }
        Model {
            id: jacket_pocket
            objectName: "jacket pocket"
            position: Qt.vector3d(-0.35, 2.96, 0.36)
            source: "meshes/cube_020_mesh.mesh"
            materials: [
                charcoal_bomber_jacket_material
            ]
        }
        Model {
            id: jacket_pocket_welt
            objectName: "jacket pocket welt"
            position: Qt.vector3d(-0.35, 3.1, 0.4)
            source: "meshes/cube_021_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: jacket_pocket_welt_001
            objectName: "jacket pocket welt.001"
            position: Qt.vector3d(0.35, 3.1, 0.4)
            source: "meshes/cube_024_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: jacket_pocket_001
            objectName: "jacket pocket.001"
            position: Qt.vector3d(0.35, 2.96, 0.36)
            source: "meshes/cube_023_mesh.mesh"
            materials: [
                charcoal_bomber_jacket_material
            ]
        }
        Model {
            id: jacket_ribbed_hem
            objectName: "jacket ribbed hem"
            position: Qt.vector3d(0, 2.66, 0.01)
            source: "meshes/cube_016_mesh.mesh"
            materials: [
                jacket_cuffs_and_hem_material
            ]
        }
        Model {
            id: jacket_zip_pull
            objectName: "jacket zip pull"
            position: Qt.vector3d(0, 3.02, 0.435)
            source: "meshes/cube_018_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: jacket_zipper
            objectName: "jacket zipper"
            position: Qt.vector3d(0, 3.33, 0.405)
            source: "meshes/cube_017_mesh.mesh"
            materials: [
                zipper_material
            ]
        }
        Model {
            id: jaw
            objectName: "jaw"
            position: Qt.vector3d(0, 4.4, 0.1)
            scale: Qt.vector3d(0.5, 0.4, 0.43)
            source: "meshes/sphere_023_mesh.mesh"
            materials: [
                warm_skin_material
            ]
        }
        Node {
            id: leftLegPivot
            objectName: "leftLegPivot"
            position: Qt.vector3d(-0.32, 2.24, 0.0)
            Model {
                id: left_upper_trouser
                objectName: "left upper trouser"
                position: Qt.vector3d(0, -0.44, 0)
                rotation: Qt.quaternion(-4.37114e-08, 0, 1, 0)
                source: "meshes/cone_mesh.mesh"
                materials: [
                    light_grey_sweatpants_material
                ]
            }
            Node {
                id: leftKneePivot
                objectName: "leftKneePivot"
                position: Qt.vector3d(0.0, -0.8600000000000003, 0.0)
                Model {
                    id: left_lower_trouser
                    objectName: "left lower trouser"
                    position: Qt.vector3d(0, -0.29, 0)
                    rotation: Qt.quaternion(-4.37114e-08, 0, 1, 0)
                    source: "meshes/cone_001_mesh.mesh"
                    materials: [
                        light_grey_sweatpants_material
                    ]
                }
                Model {
                    id: left_ankle_cuff
                    objectName: "left ankle cuff"
                    position: Qt.vector3d(0, -0.68, 0)
                    scale: Qt.vector3d(0.27, 0.13, 0.29)
                    source: "meshes/sphere_003_mesh.mesh"
                    materials: [
                        sweatpant_cuff_material
                    ]
                }
                Model {
                    id: left_sneaker
                    objectName: "left sneaker"
                    position: Qt.vector3d(0, -1.02, 0.06)
                    source: "meshes/cube_002_mesh.mesh"
                    materials: [
                        black_sneakers_material
                    ]
                }
                Model {
                    id: left_sneaker_sole
                    objectName: "left sneaker sole"
                    position: Qt.vector3d(0, -1.25, 0.12)
                    source: "meshes/cube_001_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: left_sneaker_toe
                    objectName: "left sneaker toe"
                    position: Qt.vector3d(0, -1.08, 0.46)
                    scale: Qt.vector3d(0.27, 0.17, 0.26)
                    source: "meshes/sphere_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: left_sneaker_tongue
                    objectName: "left sneaker tongue"
                    position: Qt.vector3d(0, -0.83, 0.12)
                    source: "meshes/cube_003_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: left_sneaker_flash
                    objectName: "left sneaker flash"
                    position: Qt.vector3d(-0.265, -1.05, 0.08)
                    source: "meshes/cube_007_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: left_lace_1
                    objectName: "left lace 1"
                    position: Qt.vector3d(0, -0.82, 0.38)
                    source: "meshes/cube_004_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: left_lace_2
                    objectName: "left lace 2"
                    position: Qt.vector3d(0, -0.85, 0.24)
                    source: "meshes/cube_005_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: left_lace_3
                    objectName: "left lace 3"
                    position: Qt.vector3d(0, -0.88, 0.1)
                    source: "meshes/cube_006_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
            }
        }
        Node {
            id: leftArmPivot
            objectName: "leftArmPivot"
            position: Qt.vector3d(0.68, 3.58, 0.0)
            Model {
                id: left_upper_sleeve
                objectName: "left upper sleeve"
                position: Qt.vector3d(0.11, -0.31, 0.01)
                rotation: Qt.quaternion(0.125757, 0.727635, 0.114843, -0.664487)
                scale: Qt.vector3d(1, 1, 1)
                source: "meshes/cone_008_mesh.mesh"
                materials: [
                    charcoal_bomber_jacket_material
                ]
            }
            Model {
                id: left_shoulder
                objectName: "left shoulder"
                position: Qt.vector3d(0, 0, 0)
                scale: Qt.vector3d(0.25, 0.25, 0.24)
                source: "meshes/sphere_015_mesh.mesh"
                materials: [
                    charcoal_bomber_jacket_material
                ]
            }
            Model {
                id: left_forearm
                objectName: "left forearm"
                position: Qt.vector3d(0.09, -0.8, 0.14)
                rotation: Qt.quaternion(0.346898, 0.847822, -0.151883, 0.371203)
                scale: Qt.vector3d(1, 1, 1)
                source: "meshes/cone_009_mesh.mesh"
                materials: [
                    charcoal_bomber_jacket_material
                ]
            }
            Model {
                id: left_cuff
                objectName: "left cuff"
                position: Qt.vector3d(-0.05, -1, 0.27)
                scale: Qt.vector3d(0.18, 0.1, 0.17)
                source: "meshes/sphere_016_mesh.mesh"
                materials: [
                    jacket_cuffs_and_hem_material
                ]
            }
            Model {
                id: left_hand
                objectName: "left hand"
                position: Qt.vector3d(-0.13, -1.08, 0.34)
                scale: Qt.vector3d(0.13, 0.15, 0.11)
                source: "meshes/sphere_017_mesh.mesh"
                materials: [
                    warm_skin_material
                ]
            }
        }














        Model {
            id: neck
            objectName: "neck"
            position: Qt.vector3d(0, 4.115, 0)
            rotation: Qt.quaternion(-4.37114e-08, 0, 1, 0)
            source: "meshes/cone_012_mesh.mesh"
            materials: [
                warm_skin_material
            ]
        }
        Model {
            id: nose
            objectName: "nose"
            position: Qt.vector3d(0, 4.6, 0.6)
            scale: Qt.vector3d(0.065, 0.06, 0.08)
            source: "meshes/sphere_026_mesh.mesh"
            materials: [
                warm_skin_material
            ]
        }
        Node {
            id: rightLegPivot
            objectName: "rightLegPivot"
            position: Qt.vector3d(0.32, 2.24, 0.0)
            Model {
                id: right_upper_trouser
                objectName: "right upper trouser"
                position: Qt.vector3d(0, -0.44, 0)
                rotation: Qt.quaternion(-4.37114e-08, 0, 1, 0)
                source: "meshes/cone_002_mesh.mesh"
                materials: [
                    light_grey_sweatpants_material
                ]
            }
            Model {
                id: swoosh_main
                objectName: "swoosh main"
                position: Qt.vector3d(-0.32, -2.24, 0)
                source: "meshes/swoosh_main_mesh.mesh"
                materials: [
                    white_sneaker_soles_material
                ]
            }
            Node {
                id: rightKneePivot
                objectName: "rightKneePivot"
                position: Qt.vector3d(0.0, -0.8600000000000003, 0.0)
                Model {
                    id: right_lower_trouser
                    objectName: "right lower trouser"
                    position: Qt.vector3d(0, -0.29, 0)
                    rotation: Qt.quaternion(-4.37114e-08, 0, 1, 0)
                    source: "meshes/cone_003_mesh.mesh"
                    materials: [
                        light_grey_sweatpants_material
                    ]
                }
                Model {
                    id: right_ankle_cuff
                    objectName: "right ankle cuff"
                    position: Qt.vector3d(0, -0.68, 0)
                    scale: Qt.vector3d(0.27, 0.13, 0.29)
                    source: "meshes/sphere_004_mesh.mesh"
                    materials: [
                        sweatpant_cuff_material
                    ]
                }
                Model {
                    id: right_sneaker
                    objectName: "right sneaker"
                    position: Qt.vector3d(0, -1.02, 0.06)
                    source: "meshes/cube_009_mesh.mesh"
                    materials: [
                        black_sneakers_material
                    ]
                }
                Model {
                    id: right_sneaker_sole
                    objectName: "right sneaker sole"
                    position: Qt.vector3d(0, -1.25, 0.12)
                    source: "meshes/cube_008_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: right_sneaker_toe
                    objectName: "right sneaker toe"
                    position: Qt.vector3d(0, -1.08, 0.46)
                    scale: Qt.vector3d(0.27, 0.17, 0.26)
                    source: "meshes/sphere_001_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: right_sneaker_tongue
                    objectName: "right sneaker tongue"
                    position: Qt.vector3d(0, -0.83, 0.12)
                    source: "meshes/cube_010_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: right_sneaker_flash
                    objectName: "right sneaker flash"
                    position: Qt.vector3d(0.265, -1.05, 0.08)
                    source: "meshes/cube_014_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: right_lace_1
                    objectName: "right lace 1"
                    position: Qt.vector3d(0, -0.82, 0.38)
                    source: "meshes/cube_011_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: right_lace_2
                    objectName: "right lace 2"
                    position: Qt.vector3d(0, -0.85, 0.24)
                    source: "meshes/cube_012_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: right_lace_3
                    objectName: "right lace 3"
                    position: Qt.vector3d(0, -0.88, 0.1)
                    source: "meshes/cube_013_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
            }
        }
        Node {
            id: rightArmPivot
            objectName: "rightArmPivot"
            position: Qt.vector3d(-0.68, 3.58, 0.0)
            Model {
                id: right_upper_sleeve
                objectName: "right upper sleeve"
                position: Qt.vector3d(-0.1, -0.3, 0.015)
                rotation: Qt.quaternion(0.12263, 0.747751, -0.105608, 0.643954)
                source: "meshes/cone_010_mesh.mesh"
                materials: [
                    charcoal_bomber_jacket_material
                ]
            }
            Model {
                id: right_shoulder
                objectName: "right shoulder"
                position: Qt.vector3d(0, 0, 0)
                scale: Qt.vector3d(0.25, 0.25, 0.24)
                source: "meshes/sphere_018_mesh.mesh"
                materials: [
                    charcoal_bomber_jacket_material
                ]
            }
            Model {
                id: right_forearm
                objectName: "right forearm"
                position: Qt.vector3d(-0.18, -0.91, 0.065)
                rotation: Qt.quaternion(0.0624461, 0.96448, 0.0165834, -0.256132)
                scale: Qt.vector3d(1, 1, 1)
                source: "meshes/cone_011_mesh.mesh"
                materials: [
                    charcoal_bomber_jacket_material
                ]
            }
            Model {
                id: right_cuff
                objectName: "right cuff"
                position: Qt.vector3d(-0.16, -1.25, 0.1)
                scale: Qt.vector3d(0.18, 0.1, 0.17)
                source: "meshes/sphere_019_mesh.mesh"
                materials: [
                    jacket_cuffs_and_hem_material
                ]
            }
            Model {
                id: right_hand
                objectName: "right hand"
                position: Qt.vector3d(-0.16, -1.45, 0.12)
                scale: Qt.vector3d(0.14, 0.19, 0.12)
                source: "meshes/sphere_020_mesh.mesh"
                materials: [
                    warm_skin_material
                ]
            }
            Model {
                id: right_thumb
                objectName: "right thumb"
                position: Qt.vector3d(-0.04, -1.38, 0.16)
                scale: Qt.vector3d(0.055, 0.09, 0.065)
                source: "meshes/sphere_021_mesh.mesh"
                materials: [
                    warm_skin_material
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
            position: Qt.vector3d(0, 4.86, 0.64)
            source: "meshes/cube_032_mesh.mesh"
            materials: [
                black_sunglasses_material
            ]
        }
        Model {
            id: sunglasses_frame
            objectName: "sunglasses frame"
            position: Qt.vector3d(-0.3, 4.8, 0.615)
            source: "meshes/cube_026_mesh.mesh"
            materials: [
                black_sunglasses_material
            ]
        }
        Model {
            id: sunglasses_frame_001
            objectName: "sunglasses frame.001"
            position: Qt.vector3d(0.3, 4.8, 0.615)
            source: "meshes/cube_029_mesh.mesh"
            materials: [
                black_sunglasses_material
            ]
        }
        Model {
            id: sunglasses_lens
            objectName: "sunglasses lens"
            position: Qt.vector3d(-0.3, 4.8, 0.663)
            source: "meshes/cube_027_mesh.mesh"
            materials: [
                dark_brown_sunglass_lens_material
            ]
        }
        Model {
            id: sunglasses_lens_001
            objectName: "sunglasses lens.001"
            position: Qt.vector3d(0.3, 4.8, 0.663)
            source: "meshes/cube_030_mesh.mesh"
            materials: [
                dark_brown_sunglass_lens_material
            ]
        }
        Model {
            id: sunglasses_temple
            objectName: "sunglasses temple"
            position: Qt.vector3d(-0.62, 4.82, 0.3)
            source: "meshes/cube_028_mesh.mesh"
            materials: [
                black_sunglasses_material
            ]
        }
        Model {
            id: sunglasses_temple_001
            objectName: "sunglasses temple.001"
            position: Qt.vector3d(0.62, 4.82, 0.3)
            source: "meshes/cube_031_mesh.mesh"
            materials: [
                black_sunglasses_material
            ]
        }
        Model {
            id: sweatpant_drawstring
            objectName: "sweatpant drawstring"
            position: Qt.vector3d(-0.09, 2.51, 0.405)
            rotation: Qt.quaternion(0.0498133, 0.998759, 0, 0)
            source: "meshes/cone_004_mesh.mesh"
            materials: [
                white_sneaker_soles_material
            ]
        }
        Model {
            id: sweatpant_drawstring_tip
            objectName: "sweatpant drawstring tip"
            position: Qt.vector3d(-0.09, 2.32, 0.42)
            scale: Qt.vector3d(0.03, 0.05, 0.03)
            source: "meshes/sphere_006_mesh.mesh"
            materials: [
                white_sneaker_soles_material
            ]
        }
        Model {
            id: sweatpant_drawstring_tip_001
            objectName: "sweatpant drawstring tip.001"
            position: Qt.vector3d(0.09, 2.32, 0.42)
            scale: Qt.vector3d(0.03, 0.05, 0.03)
            source: "meshes/sphere_008_mesh.mesh"
            materials: [
                white_sneaker_soles_material
            ]
        }
        Model {
            id: sweatpant_drawstring_001
            objectName: "sweatpant drawstring.001"
            position: Qt.vector3d(0.09, 2.51, 0.405)
            rotation: Qt.quaternion(0.0498133, 0.998759, 0, 0)
            source: "meshes/cone_005_mesh.mesh"
            materials: [
                white_sneaker_soles_material
            ]
        }
        Model {
            id: sweatpant_pocket
            objectName: "sweatpant pocket"
            position: Qt.vector3d(-0.47, 2.42, 0.14)
            scale: Qt.vector3d(0.16, 0.18, 0.22)
            source: "meshes/sphere_007_mesh.mesh"
            materials: [
                light_grey_sweatpants_material
            ]
        }
        Model {
            id: sweatpant_pocket_001
            objectName: "sweatpant pocket.001"
            position: Qt.vector3d(0.47, 2.42, 0.14)
            scale: Qt.vector3d(0.16, 0.18, 0.22)
            source: "meshes/sphere_009_mesh.mesh"
            materials: [
                light_grey_sweatpants_material
            ]
        }
        Model {
            id: sweatpants_hips
            objectName: "sweatpants hips"
            position: Qt.vector3d(0, 2.42, 0)
            scale: Qt.vector3d(0.56, 0.3, 0.4)
            source: "meshes/sphere_002_mesh.mesh"
            materials: [
                light_grey_sweatpants_material
            ]
        }

        Model {
            id: trouser_crotch
            objectName: "trouser crotch"
            position: Qt.vector3d(0, 2.25, 0)
            scale: Qt.vector3d(0.42, 0.28, 0.36)
            source: "meshes/sphere_005_mesh.mesh"
            materials: [
                light_grey_sweatpants_material
            ]
        }


    }

    // Animations:
}
