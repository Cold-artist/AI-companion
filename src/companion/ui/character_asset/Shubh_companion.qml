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
        id: warm_skin_material
        objectName: "warm skin"
        baseColor: "#ffdca989"
        roughness: 0.7200000286102295
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: white_sneaker_soles_material
        objectName: "white sneaker soles"
        baseColor: "#fff1f1ec"
        roughness: 0.7200000286102295
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: dark_wavy_hair_material
        objectName: "dark wavy hair"
        baseColor: "#ff352c29"
        roughness: 0.7200000286102295
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: dark_hoodie_material
        objectName: "dark hoodie"
        baseColor: "#ff616569"
        roughness: 0.7200000286102295
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: subtle_jacket_details_material
        objectName: "subtle jacket details"
        baseColor: "#ff7b8186"
        metalness: 0.15000000596046448
        roughness: 0.5
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: charcoal_bomber_jacket_material
        objectName: "charcoal bomber jacket"
        baseColor: "#ff42484d"
        roughness: 0.7200000286102295
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: zipper_material
        objectName: "zipper"
        baseColor: "#ffa0a2a4"
        roughness: 0.7200000286102295
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: light_grey_sweatpants_material
        objectName: "light grey sweatpants"
        baseColor: "#ffc0c3c5"
        roughness: 0.7200000286102295
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: black_sneakers_material
        objectName: "black sneakers"
        baseColor: "#ff2c3038"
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
        id: black_sunglasses_material
        objectName: "black sunglasses"
        baseColor: "#ff161921"
        metalness: 0.10000000149011612
        roughness: 0.2199999988079071
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }
    PrincipledMaterial {
        id: dark_eyes_material
        objectName: "dark eyes"
        baseColor: "#ff3c2c24"
        roughness: 0.23999999463558197
        cullMode: PrincipledMaterial.NoCulling
        alphaMode: PrincipledMaterial.Opaque
    }

    // Nodes:
    Node {
        id: root1
        objectName: "ROOT"
        Model {
            id: ear
            objectName: "ear"
            position: Qt.vector3d(-0.39, 3.19, 0.02)
            scale: Qt.vector3d(0.09, 0.14, 0.1)
            source: "meshes/sphere_013_mesh.mesh"
            materials: [
                warm_skin_material
            ]
        }
        Model {
            id: ear_001
            objectName: "ear.001"
            position: Qt.vector3d(0.39, 3.19, 0.02)
            scale: Qt.vector3d(0.09, 0.14, 0.1)
            source: "meshes/sphere_017_mesh.mesh"
            materials: [
                warm_skin_material
            ]
        }
        Node {
            id: leftEyePivot
            objectName: "leftEyePivot"
            position: Qt.vector3d(-0.15, 3.3, 0.35)
            Model {
                id: visible_eye_behind_lens
                objectName: "visible eye behind lens"
                position: Qt.vector3d(0, 0, -0.004)
                scale: Qt.vector3d(0.075, 0.055, 0.025)
                source: "meshes/sphere_014_mesh.mesh"
                materials: [
                    dark_eyes_material
                ]
            }
            Model {
                id: eye_glint
                objectName: "eye glint"
                position: Qt.vector3d(-0.01, 0.02, 0.019)
                scale: Qt.vector3d(0.012, 0.012, 0.008)
                source: "meshes/sphere_015_mesh.mesh"
                materials: [
                    white_sneaker_soles_material
                ]
            }
        }
        Node {
            id: rightEyePivot
            objectName: "rightEyePivot"
            position: Qt.vector3d(0.15, 3.3, 0.35)
            Model {
                id: visible_eye_behind_lens_001
                objectName: "visible eye behind lens.001"
                position: Qt.vector3d(0, 0, -0.004)
                scale: Qt.vector3d(0.075, 0.055, 0.025)
                source: "meshes/sphere_018_mesh.mesh"
                materials: [
                    dark_eyes_material
                ]
            }
            Model {
                id: eye_glint_001
                objectName: "eye glint.001"
                position: Qt.vector3d(0.01, 0.02, 0.019)
                scale: Qt.vector3d(0.012, 0.012, 0.008)
                source: "meshes/sphere_019_mesh.mesh"
                materials: [
                    white_sneaker_soles_material
                ]
            }
        }
        Node {
            id: leftBrowPivot
            objectName: "leftBrowPivot"
            position: Qt.vector3d(-0.15, 3.46, 0.29)
            Model {
                id: eyebrow
                objectName: "eyebrow"
                position: Qt.vector3d(0, 0, 0)
                scale: Qt.vector3d(0.13, 0.045, 0.035)
                source: "meshes/sphere_016_mesh.mesh"
                materials: [
                    dark_wavy_hair_material
                ]
            }
        }
        Node {
            id: rightBrowPivot
            objectName: "rightBrowPivot"
            position: Qt.vector3d(0.15, 3.46, 0.29)
            Model {
                id: eyebrow_001
                objectName: "eyebrow.001"
                position: Qt.vector3d(0, 0, 0)
                scale: Qt.vector3d(0.13, 0.045, 0.035)
                source: "meshes/sphere_020_mesh.mesh"
                materials: [
                    dark_wavy_hair_material
                ]
            }
        }
        Model {
            id: face
            objectName: "face"
            position: Qt.vector3d(0, 3.2, 0.015)
            scale: Qt.vector3d(0.39, 0.46, 0.32)
            source: "meshes/sphere_011_mesh.mesh"
            materials: [
                warm_skin_material
            ]
        }
        Model {
            id: hair_cap
            objectName: "hair cap"
            position: Qt.vector3d(0, 3.48, -0.02)
            scale: Qt.vector3d(0.43, 0.3, 0.34)
            source: "meshes/sphere_012_mesh.mesh"
            materials: [
                dark_wavy_hair_material
            ]
        }
        Node {
            id: lowerArmPivot
            objectName: "lowerArmPivot"
            position: Qt.vector3d(0.48, 2.48, 0.0)
            Model {
                id: lower_upper_sleeve
                objectName: "lower upper sleeve"
                position: Qt.vector3d(0.1, -0.175, 0)
                rotation: Qt.quaternion(-0.181492, -0.683418, -0.181492, 0.683418)
                source: "meshes/cylinder_004_mesh.mesh"
                materials: [
                    charcoal_bomber_jacket_material
                ]
            }
            Model {
                id: lower_forearm
                objectName: "lower forearm"
                position: Qt.vector3d(0.13, -0.53, 0.065)
                rotation: Qt.quaternion(0.221402, 0.889498, -0.0965469, 0.387883)
                scale: Qt.vector3d(1, 1, 1)
                source: "meshes/cylinder_005_mesh.mesh"
                materials: [
                    charcoal_bomber_jacket_material
                ]
            }
            Model {
                id: hand_resting_at_pocket
                objectName: "hand resting at pocket"
                position: Qt.vector3d(-0.01, -0.82, 0.21)
                scale: Qt.vector3d(0.13, 0.16, 0.1)
                source: "meshes/sphere_008_mesh.mesh"
                materials: [
                    warm_skin_material
                ]
            }
        }
        Model {
            id: hood
            objectName: "hood"
            position: Qt.vector3d(0, 2.7, -0.2)
            scale: Qt.vector3d(0.38, 0.34, 0.25)
            source: "meshes/sphere_005_mesh.mesh"
            materials: [
                dark_hoodie_material
            ]
        }
        Model {
            id: hood_drawstring
            objectName: "hood drawstring"
            position: Qt.vector3d(-0.1, 2.41, 0.365)
            rotation: Qt.quaternion(0.0156203, 0.999878, 0, 0)
            scale: Qt.vector3d(1, 1, 1)
            source: "meshes/cylinder_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: hood_drawstring_tip
            objectName: "hood drawstring tip"
            position: Qt.vector3d(-0.1, 2.23, 0.37)
            scale: Qt.vector3d(0.025, 0.04, 0.025)
            source: "meshes/sphere_006_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: hood_drawstring_tip_001
            objectName: "hood drawstring tip.001"
            position: Qt.vector3d(0.1, 2.23, 0.37)
            scale: Qt.vector3d(0.025, 0.04, 0.025)
            source: "meshes/sphere_007_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: hood_drawstring_001
            objectName: "hood drawstring.001"
            position: Qt.vector3d(0.1, 2.41, 0.365)
            rotation: Qt.quaternion(0.0156203, 0.999878, 0, 0)
            scale: Qt.vector3d(1, 1, 1)
            source: "meshes/cylinder_002_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: hoodie_body
            objectName: "hoodie body"
            position: Qt.vector3d(0, 2.13, 0)
            scale: Qt.vector3d(0.53, 0.7, 0.31)
            source: "meshes/sphere_004_mesh.mesh"
            materials: [
                dark_hoodie_material
            ]
        }
        Model {
            id: jacket_pocket
            objectName: "jacket pocket"
            position: Qt.vector3d(-0.34, 1.91, 0.29)
            source: "meshes/cube_014_mesh.mesh"
            materials: [
                charcoal_bomber_jacket_material
            ]
        }
        Model {
            id: jacket_pocket_welt
            objectName: "jacket pocket welt"
            position: Qt.vector3d(-0.34, 2.08, 0.32)
            source: "meshes/cube_015_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: jacket_pocket_welt_001
            objectName: "jacket pocket welt.001"
            position: Qt.vector3d(0.34, 2.08, 0.32)
            source: "meshes/cube_019_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: jacket_pocket_001
            objectName: "jacket pocket.001"
            position: Qt.vector3d(0.34, 1.91, 0.29)
            source: "meshes/cube_018_mesh.mesh"
            materials: [
                charcoal_bomber_jacket_material
            ]
        }
        Model {
            id: jacket_zip
            objectName: "jacket zip"
            position: Qt.vector3d(0, 2.15, 0.344)
            source: "meshes/cube_012_mesh.mesh"
            materials: [
                zipper_material
            ]
        }
        Node {
            id: leftLegPivot
            objectName: "leftLegPivot"
            position: Qt.vector3d(-0.2, 1.5, 0.0)
            Model {
                id: left_upper_trouser
                objectName: "left upper trouser"
                position: Qt.vector3d(0, -0.35, 0)
                scale: Qt.vector3d(0.2, 0.48, 0.24)
                source: "meshes/sphere_mesh.mesh"
                materials: [
                    light_grey_sweatpants_material
                ]
            }
            Node {
                id: leftKneePivot
                objectName: "leftKneePivot"
                position: Qt.vector3d(0.0, -0.75, 0.0)
                Model {
                    id: left_lower_trouser
                    objectName: "left lower trouser"
                    position: Qt.vector3d(0, -0.32, 0)
                    scale: Qt.vector3d(0.2, 0.48, 0.24)
                    source: "meshes/sphere_001_mesh.mesh"
                    materials: [
                        light_grey_sweatpants_material
                    ]
                }
                Model {
                    id: left_sneaker
                    objectName: "left sneaker"
                    position: Qt.vector3d(0, -0.52, 0.02)
                    source: "meshes/cube_002_mesh.mesh"
                    materials: [
                        black_sneakers_material
                    ]
                }
                Model {
                    id: left_sneaker_sole
                    objectName: "left sneaker sole"
                    position: Qt.vector3d(0, -0.63, 0.03)
                    source: "meshes/cube_001_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: left_lace_1
                    objectName: "left lace 1"
                    position: Qt.vector3d(0, -0.41, 0.3)
                    source: "meshes/cube_003_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: left_lace_2
                    objectName: "left lace 2"
                    position: Qt.vector3d(0, -0.41, 0.18)
                    source: "meshes/cube_004_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: left_lace_3
                    objectName: "left lace 3"
                    position: Qt.vector3d(0, -0.41, 0.06)
                    source: "meshes/cube_005_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
            }
        }








        Model {
            id: neck
            objectName: "neck"
            position: Qt.vector3d(0, 2.86, 0)
            scale: Qt.vector3d(0.18, 0.2, 0.18)
            source: "meshes/sphere_010_mesh.mesh"
            materials: [
                warm_skin_material
            ]
        }
        Model {
            id: nose
            objectName: "nose"
            position: Qt.vector3d(0, 3.17, 0.34)
            scale: Qt.vector3d(0.075, 0.11, 0.09)
            source: "meshes/sphere_021_mesh.mesh"
            materials: [
                warm_skin_material
            ]
        }
        Model {
            id: outer_wavy_hair_lock
            objectName: "outer wavy hair lock"
            source: "meshes/outer_wavy_hair_lock_mesh.mesh"
            materials: [
                dark_wavy_hair_material
            ]
        }
        Model {
            id: outer_wavy_hair_lock_001
            objectName: "outer wavy hair lock.001"
            source: "meshes/outer_wavy_hair_lock_001_mesh.mesh"
            materials: [
                dark_wavy_hair_material
            ]
        }
        Model {
            id: puffy_bomber_jacket_body
            objectName: "puffy bomber jacket body"
            position: Qt.vector3d(0, 2.17, 0.01)
            source: "meshes/cube_011_mesh.mesh"
            materials: [
                charcoal_bomber_jacket_material
            ]
        }
        Node {
            id: raisedArmPivot
            objectName: "raisedArmPivot"
            position: Qt.vector3d(-0.48, 2.48, 0.0)
            Model {
                id: raised_upper_sleeve
                objectName: "raised upper sleeve"
                position: Qt.vector3d(-0.11, 0.19, 0)
                rotation: Qt.quaternion(0.682903, 0.183422, -0.682903, 0.183422)
                source: "meshes/cylinder_006_mesh.mesh"
                materials: [
                    charcoal_bomber_jacket_material
                ]
            }
            Model {
                id: raised_forearm
                objectName: "raised forearm"
                position: Qt.vector3d(-0.26, 0.565, 0.005)
                rotation: Qt.quaternion(0.745369, 0.0802657, -0.657998, 0.0708572)
                scale: Qt.vector3d(1, 1, 1)
                source: "meshes/cylinder_007_mesh.mesh"
                materials: [
                    warm_skin_material
                ]
            }
            Model {
                id: waving_palm
                objectName: "waving palm"
                position: Qt.vector3d(-0.3, 0.86, 0.01)
                scale: Qt.vector3d(0.16, 0.18, 0.1)
                source: "meshes/sphere_009_mesh.mesh"
                materials: [
                    warm_skin_material
                ]
            }
            Model {
                id: wave_finger_1
                objectName: "wave finger 1"
                position: Qt.vector3d(-0.4275, 0.995, 0.01)
                rotation: Qt.quaternion(0.706229, 0.0352237, -0.706229, 0.0352238)
                scale: Qt.vector3d(1, 1, 1)
                source: "meshes/cylinder_008_mesh.mesh"
                materials: [
                    warm_skin_material
                ]
            }
            Model {
                id: wave_finger_2
                objectName: "wave finger 2"
                position: Qt.vector3d(-0.3475, 1.02, 0.01)
                rotation: Qt.quaternion(0.706612, 0.0264607, -0.706612, 0.0264608)
                source: "meshes/cylinder_009_mesh.mesh"
                materials: [
                    warm_skin_material
                ]
            }
            Model {
                id: wave_finger_3
                objectName: "wave finger 3"
                position: Qt.vector3d(-0.2675, 1.02, 0.01)
                rotation: Qt.quaternion(0.706612, 0.0264607, -0.706612, 0.0264608)
                source: "meshes/cylinder_010_mesh.mesh"
                materials: [
                    warm_skin_material
                ]
            }
            Model {
                id: wave_finger_4
                objectName: "wave finger 4"
                position: Qt.vector3d(-0.1875, 0.995, 0.01)
                rotation: Qt.quaternion(0.706229, 0.0352238, -0.706229, 0.0352234)
                scale: Qt.vector3d(1, 1, 1)
                source: "meshes/cylinder_011_mesh.mesh"
                materials: [
                    warm_skin_material
                ]
            }
        }

        Model {
            id: ribbed_sleeve_cuff
            objectName: "ribbed sleeve cuff"
            position: Qt.vector3d(-0.72, 2, 0.01)
            source: "meshes/cube_017_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: ribbed_sleeve_cuff_001
            objectName: "ribbed sleeve cuff.001"
            position: Qt.vector3d(0.72, 2, 0.01)
            source: "meshes/cube_021_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: ribbed_waist_band
            objectName: "ribbed waist band"
            position: Qt.vector3d(-0.18, 1.53, 0.25)
            source: "meshes/cube_016_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Model {
            id: ribbed_waist_band_001
            objectName: "ribbed waist band.001"
            position: Qt.vector3d(0.18, 1.53, 0.25)
            source: "meshes/cube_020_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
        Node {
            id: rightLegPivot
            objectName: "rightLegPivot"
            position: Qt.vector3d(0.2, 1.5, 0.0)
            Model {
                id: right_upper_trouser
                objectName: "right upper trouser"
                position: Qt.vector3d(0, -0.35, 0)
                scale: Qt.vector3d(0.2, 0.48, 0.24)
                source: "meshes/sphere_002_mesh.mesh"
                materials: [
                    light_grey_sweatpants_material
                ]
            }
            Node {
                id: rightKneePivot
                objectName: "rightKneePivot"
                position: Qt.vector3d(0.0, -0.75, 0.0)
                Model {
                    id: right_lower_trouser
                    objectName: "right lower trouser"
                    position: Qt.vector3d(0, -0.32, 0)
                    scale: Qt.vector3d(0.2, 0.48, 0.24)
                    source: "meshes/sphere_003_mesh.mesh"
                    materials: [
                        light_grey_sweatpants_material
                    ]
                }
                Model {
                    id: right_sneaker
                    objectName: "right sneaker"
                    position: Qt.vector3d(0, -0.52, 0.02)
                    source: "meshes/cube_007_mesh.mesh"
                    materials: [
                        black_sneakers_material
                    ]
                }
                Model {
                    id: right_sneaker_sole
                    objectName: "right sneaker sole"
                    position: Qt.vector3d(0, -0.63, 0.03)
                    source: "meshes/cube_006_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: right_lace_1
                    objectName: "right lace 1"
                    position: Qt.vector3d(0, -0.41, 0.3)
                    source: "meshes/cube_008_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: right_lace_2
                    objectName: "right lace 2"
                    position: Qt.vector3d(0, -0.41, 0.18)
                    source: "meshes/cube_009_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
                Model {
                    id: right_lace_3
                    objectName: "right lace 3"
                    position: Qt.vector3d(0, -0.41, 0.06)
                    source: "meshes/cube_010_mesh.mesh"
                    materials: [
                        white_sneaker_soles_material
                    ]
                }
            }
        }






        Node {
            id: seatPivot
            objectName: "seatPivot"
            position: Qt.vector3d(0.0, 1.47, 0.28)
            visible: false
            Model {
                id: seat_cushion
                objectName: "seat cushion"
                position: Qt.vector3d(0, 0, -0.28)
                source: "meshes/cube_022_mesh.mesh"
                materials: [
                    stool_wood_material
                ]
            }
            Model {
                id: seat_leg_1
                objectName: "seat leg 1"
                position: Qt.vector3d(-0.34, -0.69, -0.08)
                source: "meshes/cube_023_mesh.mesh"
                materials: [
                    stool_wood_material
                ]
            }
            Model {
                id: seat_leg_2
                objectName: "seat leg 2"
                position: Qt.vector3d(0.34, -0.69, -0.08)
                source: "meshes/cube_024_mesh.mesh"
                materials: [
                    stool_wood_material
                ]
            }
            Model {
                id: seat_leg_3
                objectName: "seat leg 3"
                position: Qt.vector3d(-0.34, -0.69, -0.48)
                source: "meshes/cube_025_mesh.mesh"
                materials: [
                    stool_wood_material
                ]
            }
            Model {
                id: seat_leg_4
                objectName: "seat leg 4"
                position: Qt.vector3d(0.34, -0.69, -0.48)
                source: "meshes/cube_026_mesh.mesh"
                materials: [
                    stool_wood_material
                ]
            }
        }




        Model {
            id: sunglasses_bridge
            objectName: "sunglasses bridge"
            position: Qt.vector3d(0, 3.3, 0.35)
            source: "meshes/cube_029_mesh.mesh"
            materials: [
                black_sunglasses_material
            ]
        }
        Model {
            id: sunglasses_lens
            objectName: "sunglasses lens"
            position: Qt.vector3d(-0.15, 3.3, 0.315)
            source: "meshes/cube_027_mesh.mesh"
            materials: [
                black_sunglasses_material
            ]
        }
        Model {
            id: sunglasses_lens_001
            objectName: "sunglasses lens.001"
            position: Qt.vector3d(0.15, 3.3, 0.315)
            source: "meshes/cube_028_mesh.mesh"
            materials: [
                black_sunglasses_material
            ]
        }
        Model {
            id: sweatpant_drawstring
            objectName: "sweatpant drawstring"
            position: Qt.vector3d(-0.055, 1.51, 0.2475)
            rotation: Qt.quaternion(0.0138838, 0.999904, 0, 0)
            scale: Qt.vector3d(1, 1, 1)
            source: "meshes/cylinder_001_mesh.mesh"
            materials: [
                white_sneaker_soles_material
            ]
        }
        Model {
            id: sweatpant_drawstring_001
            objectName: "sweatpant drawstring.001"
            position: Qt.vector3d(0.055, 1.51, 0.2475)
            rotation: Qt.quaternion(0.0138838, 0.999904, 0, 0)
            scale: Qt.vector3d(1, 1, 1)
            source: "meshes/cylinder_003_mesh.mesh"
            materials: [
                white_sneaker_soles_material
            ]
        }
        Model {
            id: swept_center_part_lock
            objectName: "swept center-part lock"
            source: "meshes/swept_center_part_lock_mesh.mesh"
            materials: [
                dark_wavy_hair_material
            ]
        }
        Model {
            id: swept_center_part_lock_001
            objectName: "swept center-part lock.001"
            source: "meshes/swept_center_part_lock_001_mesh.mesh"
            materials: [
                dark_wavy_hair_material
            ]
        }







        Model {
            id: zip_pull
            objectName: "zip pull"
            position: Qt.vector3d(0, 1.69, 0.38)
            source: "meshes/cube_013_mesh.mesh"
            materials: [
                subtle_jacket_details_material
            ]
        }
    }

    // Animations:
}
