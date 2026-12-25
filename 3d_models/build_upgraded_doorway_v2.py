"""
Team Preserver — Upgraded 3-Walled Room / Doorway Demo Prototype (v2 Exhibition Rig)
Parametric 3D CAD Model in Build123d.

Upgrades over v1 cardboard/plywood rig:
  - Architectural 3-walled room diorama (360 x 230 x 270 mm) with raised floor plinth & wall trim
  - Framed doorway with outer casing trim and a 35-degree swung-open paneled blue door on dual hinges + lever handle
  - Clean 3D-printable exhibition control housing above the door (matte charcoal frame with open display window)
    containing Arduino Uno R3, SIM900A GSM module + external antenna, LM2596 regulator, 18650 UPS cell,
    Piezo Buzzer, and Pin-13 Red Alert LED
  - Flush wall-mounted HC-SR04 Ultrasonic Sensor pod positioned beside the door handle with neat cable conduit
  - Swivel-bracket ESP32-CAM security camera mounted on the left inner wall aimed at the doorway + cable conduit

Coordinate Convention (+Z Up, built facing +Y then rotated 180 deg around Z to face -Y Front Camera):
  X: Room width (-180 Left .. +180 Right)
  Y: Room depth (0 Back wall inner face .. +220 Front open edge)
  Z: Height (0 Base bottom .. 10 Floor top .. 270 Wall top)
"""

from build123d import (
    Axis,
    BuildPart,
    BuildSketch,
    Circle,
    Color,
    Compound,
    Locations,
    Mode,
    Plane,
    Rectangle,
    RectangleRounded,
    Sphere,
    export_stl,
    extrude,
)

# ==============================================================================
# 1. PARAMETRIC DIMENSIONS (all in mm)
# ==============================================================================
ROOM_W = 360.0
ROOM_D = 220.0
WALL_H = 260.0
WALL_T = 8.0
FLOOR_T = 10.0

# Doorway & Swinging Paneled Door
DOOR_CUT_W = 90.0
DOOR_CUT_H = 140.0
DOOR_Z0 = FLOOR_T + 2.0               # Z = 12.0
DOOR_Z1 = DOOR_Z0 + DOOR_CUT_H        # Z = 152.0
DOOR_W = 86.0
DOOR_H = 136.0
DOOR_T = 6.0
DOOR_SWING_DEG = 35.0                 # Partially swung open into the room (+Y)!

# Upgraded Exhibition Control Enclosure above Doorway
BOX_W = 118.0
BOX_D = 62.0
BOX_H = 82.0
BOX_Z0 = DOOR_Z1 + 10.0               # Z = 162.0 (clears top door trim!)
BOX_Z1 = BOX_Z0 + BOX_H               # Z = 244.0
BOX_T = 4.0

# Internal Boards
PCB_T = 1.6
UNO_W, UNO_D = 68.6, 53.4
UNO_X, UNO_Y = -16.0, 32.0
UNO_Z = BOX_Z0 + BOX_T + 3.0          # 169.0

GSM_W, GSM_D = 77.0, 49.0
GSM_X, GSM_Y = -12.0, 32.0
GSM_TOP_Z = BOX_Z1 - BOX_T - 4.0      # 236.0
GSM_PCB_Z = GSM_TOP_Z - PCB_T         # 234.4

REG_W, REG_H = 43.0, 21.0
REG_X, REG_Z = -18.0, 202.0
REG_Y = BOX_T + 2.0

BAT_X, BAT_Y = 44.0, 32.0             # Vertical 18650 cell on right side of box
ANT_X, ANT_Y = -42.0, 44.0            # External GSM antenna top-left

# HC-SR04 Ultrasonic Sensor Pod (left of door, ~15 cm equivalent above handle)
US_X, US_Z = -68.0, 128.0
US_POD_W, US_POD_H, US_POD_D = 26.0, 52.0, 14.0

# ESP32-CAM Swivel Mount on Left Inner Wall (X = -ROOM_W/2 + WALL_T = -172.0)
LEFT_WALL_X = -ROOM_W / 2 + WALL_T
CAM_Y, CAM_Z = 125.0, 168.0

# ==============================================================================
# 2. ARCHITECTURAL 3-WALLED ROOM STRUCTURE WITH DOORFRAME MOLDING & BASEBOARD
# ==============================================================================
with BuildPart() as bp_room:
    # Thick Presentation Floor Plinth (Z: 0 -> FLOOR_T)
    with BuildSketch(Plane.XY):
        with Locations((0.0, (ROOM_D - WALL_T) / 2)):
            Rectangle(ROOM_W, ROOM_D + WALL_T)
    extrude(amount=FLOOR_T)

    # Back Wall (Main Door Wall, Y: -WALL_T -> 0)
    with BuildSketch(Plane.XY.offset(FLOOR_T)):
        with Locations((0.0, -WALL_T / 2)):
            Rectangle(ROOM_W, WALL_T)
    extrude(amount=WALL_H)

    # Left & Right Side Walls (Y: 0 -> ROOM_D)
    with BuildSketch(Plane.XY.offset(FLOOR_T)):
        with Locations((-ROOM_W / 2 + WALL_T / 2, ROOM_D / 2)):
            Rectangle(WALL_T, ROOM_D)
        with Locations((ROOM_W / 2 - WALL_T / 2, ROOM_D / 2)):
            Rectangle(WALL_T, ROOM_D)
    extrude(amount=WALL_H)

    # Doorway Cutout in Back Wall
    with BuildSketch(Plane.XZ.offset(WALL_T + 1.0)):
        with Locations((0.0, DOOR_Z0 + DOOR_CUT_H / 2)):
            Rectangle(DOOR_CUT_W, DOOR_CUT_H)
    extrude(amount=-(WALL_T + 3.0), mode=Mode.SUBTRACT)

    # Architectural Doorframe Casing / Trim (around doorway on inner face Y=0..3)
    with BuildSketch(Plane.XZ):
        # Left casing
        with Locations((-(DOOR_CUT_W / 2 + 4.5), DOOR_Z0 + DOOR_CUT_H / 2)):
            Rectangle(9.0, DOOR_CUT_H)
        # Right casing
        with Locations((DOOR_CUT_W / 2 + 4.5, DOOR_Z0 + DOOR_CUT_H / 2)):
            Rectangle(9.0, DOOR_CUT_H)
        # Top header casing
        with Locations((0.0, DOOR_Z1 + 4.5)):
            Rectangle(DOOR_CUT_W + 18.0, 9.0)
    extrude(amount=-3.0)

    # Floor Baseboard Skirting Trim along inner walls
    with BuildSketch(Plane.XY.offset(FLOOR_T)):
        with Locations((-ROOM_W / 2 + WALL_T + 1.5, ROOM_D / 2)):
            Rectangle(3.0, ROOM_D)
        with Locations((ROOM_W / 2 - WALL_T - 1.5, ROOM_D / 2)):
            Rectangle(3.0, ROOM_D)
    extrude(amount=14.0)

room_structure = bp_room.part
room_structure.label = "Room_3Wall_Architectural_Rig"
room_structure.color = Color(0.86, 0.85, 0.82, 1.0)  # Clean warm gallery off-white

# ==============================================================================
# 3. SWINGING PANELED BLUE DOOR (35 DEG OPEN) + HINGES + LEVER HANDLE
# ==============================================================================
# Build door in closed position hinged along X = +DOOR_CUT_W/2 (X = +45, Y = 0), then pivot!
HINGE_X = DOOR_CUT_W / 2 - 1.0  # +44.0
HINGE_Y = 3.0

with BuildPart() as bp_door:
    with BuildSketch(Plane.XZ.offset(-HINGE_Y)):
        with Locations((HINGE_X - DOOR_W / 2, DOOR_Z0 + 2.0 + DOOR_H / 2)):
            Rectangle(DOOR_W, DOOR_H)
    extrude(amount=DOOR_T)  # extends toward -Y (Y: -3..+3)

    # 2x Recessed Architectural Door Panels on front face (+Y = HINGE_Y)
    with BuildSketch(Plane.XZ.offset(-HINGE_Y)):
        with Locations((HINGE_X - DOOR_W / 2, DOOR_Z0 + 38.0)):
            RectangleRounded(DOOR_W - 22.0, 44.0, 3.0)
        with Locations((HINGE_X - DOOR_W / 2, DOOR_Z0 + 96.0)):
            RectangleRounded(DOOR_W - 22.0, 50.0, 3.0)
    extrude(amount=1.8, mode=Mode.SUBTRACT)

    # Lever Door Handle on Left Edge (inner side facing room +Y)
    handle_x = HINGE_X - DOOR_W + 10.0
    handle_z = DOOR_Z0 + 66.0
    with BuildSketch(Plane.XZ.offset(-HINGE_Y)):
        with Locations((handle_x, handle_z)):
            RectangleRounded(10.0, 22.0, 3.0)
    extrude(amount=-2.5)
    with BuildSketch(Plane.XZ.offset(-(HINGE_Y + 2.5))):
        with Locations((handle_x, handle_z)):
            Circle(2.6)
    extrude(amount=-8.0)
    with BuildSketch(Plane.XZ.offset(-(HINGE_Y + 10.5))):
        with Locations((handle_x + 7.0, handle_z)):
            RectangleRounded(18.0, 4.5, 2.0)
    extrude(amount=-3.0)

# Rotate door 35 deg open into the room around hinge vertical axis (HINGE_X, HINGE_Y)
hinge_axis = Axis((HINGE_X, HINGE_Y, 0.0), (0.0, 0.0, 1.0))
main_door = bp_door.part.rotate(hinge_axis, -DOOR_SWING_DEG)
main_door.label = "Main_Door_Paneled_Open35deg"
main_door.color = Color(0.13, 0.25, 0.44, 1.0)  # Sleek steel navy blue

# 2x Silver Hinge Knuckles along the Hinge Axis (tangent to door & casing, zero penetration)
with BuildPart() as bp_hinges:
    for hz in (42.0, 118.0):
        # Wall-side hinge leaf seated on right door casing (Y = 3.0 -> 5.0)
        with BuildSketch(Plane.XZ.offset(-3.0)):
            with Locations((HINGE_X + 7.5, hz)):
                Rectangle(11.0, 24.0)
        extrude(amount=-2.0)
        # Cylindrical hinge pin barrel tangent at Y = 3.0 + 3.2 (zero overlap)
        with BuildSketch(Plane.XY.offset(hz - 12.0)):
            with Locations((HINGE_X + 2.0, HINGE_Y + 3.2)):
                Circle(2.6)
        extrude(amount=24.0)

door_hinges = bp_hinges.part
door_hinges.label = "Door_Hinges_Silver"
door_hinges.color = Color(0.76, 0.78, 0.82, 1.0)

# ==============================================================================
# 4. UPGRADED EXHIBITION CONTROL HOUSING ABOVE DOORWAY (3D-Printable)
# ==============================================================================
with BuildPart() as bp_box:
    # Backplate flush against wall (Y: 0 -> BOX_T)
    with BuildSketch(Plane.XZ):
        with Locations((0.0, BOX_Z0 + BOX_H / 2)):
            RectangleRounded(BOX_W, BOX_H, 4.0)
    extrude(amount=-BOX_T)

    # Top & Bottom Shelves + Left & Right Side Walls (Open Front Showcase Window)
    with BuildSketch(Plane.XY.offset(BOX_Z0)):
        with Locations((0.0, BOX_D / 2)):
            Rectangle(BOX_W, BOX_D)
    extrude(amount=BOX_T)

    with BuildSketch(Plane.XY.offset(BOX_Z1 - BOX_T)):
        with Locations((0.0, BOX_D / 2)):
            Rectangle(BOX_W, BOX_D)
    extrude(amount=BOX_T)

    with BuildSketch(Plane.XY.offset(BOX_Z0)):
        with Locations((-BOX_W / 2 + BOX_T / 2, BOX_D / 2)):
            Rectangle(BOX_T, BOX_D)
        with Locations((BOX_W / 2 - BOX_T / 2, BOX_D / 2)):
            Rectangle(BOX_T, BOX_D)
    extrude(amount=BOX_H)

    # Top Roof Cutout for GSM Antenna
    with BuildSketch(Plane.XY.offset(BOX_Z1 - BOX_T - 1.0)):
        with Locations((ANT_X, ANT_Y)):
            Circle(5.2)
    extrude(amount=BOX_T + 2.0, mode=Mode.SUBTRACT)

    # Bottom Standoffs for Arduino Uno
    with BuildSketch(Plane.XY.offset(BOX_Z0 + BOX_T)):
        with Locations(
            (UNO_X - 28.0, UNO_Y - 20.0),
            (UNO_X + 28.0, UNO_Y - 20.0),
            (UNO_X - 28.0, UNO_Y + 20.0),
            (UNO_X + 28.0, UNO_Y + 20.0),
        ):
            Circle(3.0)
    extrude(amount=3.0)

    # Top Hanging Bosses for SIM900A
    with BuildSketch(Plane.XY.offset(GSM_TOP_Z)):
        with Locations(
            (GSM_X - 34.0, GSM_Y - 20.0),
            (GSM_X + 34.0, GSM_Y - 20.0),
            (GSM_X - 34.0, GSM_Y + 20.0),
            (GSM_X + 34.0, GSM_Y + 20.0),
        ):
            Circle(3.0)
    extrude(amount=4.0)

    # Rear Standoffs for LM2596 Voltage Regulator
    with BuildSketch(Plane.XZ.offset(-BOX_T)):
        with Locations((REG_X - 18.0, REG_Z - 7.0), (REG_X + 18.0, REG_Z + 7.0)):
            Circle(2.6)
    extrude(amount=-2.0)

    # 18650 Battery Retaining Base Ring on Bottom Shelf (Right Side)
    with BuildSketch(Plane.XY.offset(BOX_Z0 + BOX_T)):
        with Locations((BAT_X, BAT_Y)):
            Circle(10.5)
    extrude(amount=3.0)

    # Top Wall-Mount Screw Tab integrated seamlessly above box
    with BuildSketch(Plane.XZ):
        with Locations((0.0, BOX_Z1 + 7.0)):
            RectangleRounded(24.0, 16.0, 4.0)
    extrude(amount=-BOX_T)
    with BuildSketch(Plane.XZ):
        with Locations((0.0, BOX_Z1 + 9.0)):
            Circle(2.6)
    extrude(amount=-(BOX_T + 1.0), mode=Mode.SUBTRACT)

control_box = bp_box.part
control_box.label = "V2_Exhibition_Control_Box"
control_box.color = Color(0.18, 0.21, 0.26, 1.0)  # Matte charcoal 3D-printed housing

# ==============================================================================
# 5. ELECTRONICS INSIDE CONTROL BOX
# ==============================================================================

# Arduino Uno R3
with BuildPart() as bp_uno:
    with BuildSketch(Plane.XY.offset(UNO_Z)):
        with Locations((UNO_X, UNO_Y)):
            Rectangle(UNO_W, UNO_D)
    extrude(amount=PCB_T)
    with BuildSketch(Plane.XY.offset(UNO_Z + PCB_T)):
        with Locations((UNO_X + UNO_W / 2 - 6.0, UNO_Y + 12.0)):
            Rectangle(16.0, 12.0)
        with Locations((UNO_X + UNO_W / 2 - 5.5, UNO_Y - 14.0)):
            Rectangle(14.0, 9.0)
    extrude(amount=10.8)
    with BuildSketch(Plane.XY.offset(UNO_Z + PCB_T)):
        with Locations((UNO_X - 4.0, UNO_Y + UNO_D / 2 - 3.0)):
            Rectangle(46.0, 2.6)
        with Locations((UNO_X - 6.0, UNO_Y - UNO_D / 2 + 3.0)):
            Rectangle(42.0, 2.6)
    extrude(amount=8.5)

arduino_uno = bp_uno.part
arduino_uno.label = "Arduino_Uno_R3"
arduino_uno.color = Color(0.0, 0.48, 0.52, 1.0)

# LM2596 Voltage Regulator
with BuildPart() as bp_reg:
    with BuildSketch(Plane.XZ.offset(-REG_Y)):
        with Locations((REG_X, REG_Z)):
            Rectangle(REG_W, REG_H)
    extrude(amount=-PCB_T)
    with BuildSketch(Plane.XZ.offset(-(REG_Y + PCB_T))):
        with Locations((REG_X - 4.0, REG_Z)):
            Rectangle(12.0, 12.0)
    extrude(amount=-7.0)

voltage_reg = bp_reg.part
voltage_reg.label = "LM2596_Voltage_Regulator"
voltage_reg.color = Color(0.10, 0.30, 0.68, 1.0)

# SIM900A GSM Module
with BuildPart() as bp_gsm:
    with BuildSketch(Plane.XY.offset(GSM_PCB_Z)):
        with Locations((GSM_X, GSM_Y)):
            Rectangle(GSM_W, GSM_D)
    extrude(amount=PCB_T)
    with BuildSketch(Plane.XY.offset(GSM_PCB_Z - 3.5)):
        with Locations((GSM_X + 4.0, GSM_Y)):
            Rectangle(24.0, 24.0)
    extrude(amount=3.5)

gsm_module = bp_gsm.part
gsm_module.label = "SIM900A_GSM_Module"
gsm_module.color = Color(0.65, 0.14, 0.16, 1.0)

# External GSM Antenna
with BuildPart() as bp_ant:
    with BuildSketch(Plane.XY.offset(GSM_TOP_Z)):
        with Locations((ANT_X, ANT_Y)):
            Circle(4.2)
    extrude(amount=(BOX_Z1 - GSM_TOP_Z) + 6.0)
    with BuildSketch(Plane.XY.offset(BOX_Z1 + 6.0)):
        with Locations((ANT_X, ANT_Y)):
            Circle(4.4)
    extrude(amount=46.0)

gsm_antenna = bp_ant.part
gsm_antenna.label = "GSM_External_Antenna"
gsm_antenna.color = Color(0.10, 0.10, 0.12, 1.0)

# 18650 Li-Ion UPS Battery (Vertical inside Right Bay)
with BuildPart() as bp_bat:
    with BuildSketch(Plane.XY.offset(BOX_Z0 + BOX_T + 3.0)):
        with Locations((BAT_X, BAT_Y)):
            Circle(9.0)
    extrude(amount=65.0)

battery_18650 = bp_bat.part
battery_18650.label = "UPS_18650_Battery"
battery_18650.color = Color(0.15, 0.62, 0.34, 1.0)

# Pin-13 Red Alert LED + Piezo Buzzer mounted on Top Roof of Control Box
with BuildPart() as bp_led:
    with BuildSketch(Plane.XY.offset(BOX_Z1)):
        with Locations((34.0, 50.0)):
            Circle(3.6)
    extrude(amount=2.5)
    with BuildSketch(Plane.XY.offset(BOX_Z1 + 2.5)):
        with Locations((34.0, 50.0)):
            Circle(2.6)
    extrude(amount=4.5)
    with Locations((34.0, 50.0, BOX_Z1 + 7.0)):
        Sphere(2.6)

red_led = bp_led.part
red_led.label = "Red_Alert_LED_Pin13"
red_led.color = Color(0.90, 0.08, 0.08, 1.0)

with BuildPart() as bp_buz:
    with BuildSketch(Plane.XY.offset(BOX_Z1)):
        with Locations((14.0, 48.0)):
            Circle(10.0)
    extrude(amount=7.5)

piezo_buzzer = bp_buz.part
piezo_buzzer.label = "Piezo_Alarm_Buzzer"
piezo_buzzer.color = Color(0.14, 0.14, 0.16, 1.0)

# ==============================================================================
# 6. WALL-MOUNTED HC-SR04 SENSOR POD (AIMED DIRECTLY TOWARD THE DOOR) + CONDUIT
# ==============================================================================
with BuildPart() as bp_us_pod:
    # Wall mounting flange flush on back wall (X: -76..-58, Y: 0..4, Z: 102..154)
    with BuildSketch(Plane.XZ):
        with Locations((-67.0, US_Z)):
            RectangleRounded(18.0, US_POD_H, 3.0)
    extrude(amount=-4.0)

    # Side-facing sensor block extending forward (X: -76..-62, Y: 4..28, Z: 102..154)
    with BuildSketch(Plane.XZ.offset(-4.0)):
        with Locations((-69.0, US_Z)):
            RectangleRounded(14.0, US_POD_H, 3.0)
    extrude(amount=-24.0)

    # Dual circular transducer sockets facing +X (directly toward the main door!)
    with BuildSketch(Plane.YZ.offset(-62.0)):
        with Locations((16.0, US_Z - 13.0), (16.0, US_Z + 13.0)):
            Circle(8.4)
    extrude(amount=-8.0, mode=Mode.SUBTRACT)

    # Vertical Cable Conduit Channel running from Sensor Pod flush up to Control Box left wall (-BOX_W/2)
    conduit_x = -69.0
    conduit_h_len = abs(conduit_x - (-BOX_W / 2))
    with BuildSketch(Plane.XZ):
        with Locations((conduit_x, (US_Z + US_POD_H / 2 + BOX_Z0 + 26.0) / 2)):
            Rectangle(6.0, (BOX_Z0 + 26.0) - (US_Z + US_POD_H / 2))
        with Locations(((conduit_x + (-BOX_W / 2)) / 2, BOX_Z0 + 26.0)):
            Rectangle(conduit_h_len, 6.0)
    extrude(amount=-6.0)

us_pod = bp_us_pod.part
us_pod.label = "HCSR04_Wall_Pod_Aimed_At_Door"
us_pod.color = Color(0.22, 0.25, 0.30, 1.0)

with BuildPart() as bp_us:
    # Transducer barrels protruding along +X directly toward the doorway!
    with BuildSketch(Plane.YZ.offset(-66.0)):
        with Locations((16.0, US_Z - 13.0), (16.0, US_Z + 13.0)):
            Circle(8.0)
    extrude(amount=14.0)

ultrasonic_sensor = bp_us.part
ultrasonic_sensor.label = "HC_SR04_Ultrasonic_Transducers"
ultrasonic_sensor.color = Color(0.78, 0.80, 0.84, 1.0)

# ==============================================================================
# 7. SWIVEL-BRACKET ESP32-CAM ON SIDE WALL (ANGLED DIRECTLY AT THE DOOR)
# ==============================================================================
with BuildPart() as bp_cam_base:
    # Wall mounting plate flush on Left Inner Wall (X = LEFT_WALL_X)
    with BuildSketch(Plane.YZ.offset(LEFT_WALL_X)):
        with Locations((CAM_Y, CAM_Z)):
            RectangleRounded(30.0, 34.0, 5.0)
    extrude(amount=4.0)

    # Swivel arm cylinder extending into room to hold angled camera head
    with BuildSketch(Plane.YZ.offset(LEFT_WALL_X + 4.0)):
        with Locations((CAM_Y, CAM_Z)):
            Circle(5.0)
    extrude(amount=18.0)

    # Swivel ball joint at end of arm
    with Locations((LEFT_WALL_X + 22.0, CAM_Y, CAM_Z)):
        Sphere(6.5)

    # Clean vertical cable conduit going down to floor baseboard
    with BuildSketch(Plane.YZ.offset(LEFT_WALL_X)):
        with Locations((CAM_Y, (CAM_Z - 17.0 + FLOOR_T + 14.0) / 2)):
            Rectangle(6.0, (CAM_Z - 17.0) - (FLOOR_T + 14.0))
    extrude(amount=5.0)

esp_cam_base = bp_cam_base.part
esp_cam_base.label = "ESP32_CAM_Swivel_Wall_Bracket"
esp_cam_base.color = Color(0.20, 0.23, 0.28, 1.0)

# Camera head built centered at swivel pivot, then yawed -33 deg toward door (-Y) & pitched 18 deg down (-Z)
PIVOT_X = LEFT_WALL_X + 22.0
with BuildPart() as bp_cam_head:
    with BuildSketch(Plane.YZ.offset(PIVOT_X + 3.0)):
        with Locations((CAM_Y, CAM_Z)):
            RectangleRounded(34.0, 44.0, 4.0)
    extrude(amount=12.0)
    with BuildSketch(Plane.YZ.offset(PIVOT_X + 6.0)):
        with Locations((CAM_Y, CAM_Z)):
            Rectangle(27.5, 38.0)
    extrude(amount=9.5, mode=Mode.SUBTRACT)

with BuildPart() as bp_esp_cam:
    with BuildSketch(Plane.YZ.offset(PIVOT_X + 6.0)):
        with Locations((CAM_Y, CAM_Z)):
            Rectangle(27.0, 37.0)
    extrude(amount=PCB_T)
    with BuildSketch(Plane.YZ.offset(PIVOT_X + 6.0 + PCB_T)):
        with Locations((CAM_Y, CAM_Z + 6.0)):
            Rectangle(9.0, 9.0)
    extrude(amount=5.0)
    with BuildSketch(Plane.YZ.offset(PIVOT_X + 6.0 + PCB_T + 5.0)):
        with Locations((CAM_Y, CAM_Z + 6.0)):
            Circle(4.2)
    extrude(amount=7.0)

yaw_axis = Axis((PIVOT_X, CAM_Y, CAM_Z), (0.0, 0.0, 1.0))
pitch_axis = Axis((PIVOT_X, CAM_Y, CAM_Z), (0.0, 1.0, 0.0))

esp_cam_mount = bp_cam_head.part.rotate(pitch_axis, 18.0).rotate(yaw_axis, -33.0)
esp_cam_mount.label = "ESP32_CAM_Aimed_Head_Housing"
esp_cam_mount.color = Color(0.20, 0.23, 0.28, 1.0)

esp32_cam = bp_esp_cam.part.rotate(pitch_axis, 18.0).rotate(yaw_axis, -33.0)
esp32_cam.label = "ESP32_CAM_Module"
esp32_cam.color = Color(0.12, 0.14, 0.16, 1.0)

# ==============================================================================
# 8. EXPORT PRINTABLE PARTS & FULL ORIENTED ASSEMBLY (Facing -Y Front Camera)
# ==============================================================================
export_stl(control_box, "v2_exhibition_control_box.stl")
export_stl(us_pod, "v2_hcsr04_wall_pod.stl")
export_stl(esp_cam_mount, "v2_esp32_cam_housing.stl")

parts = [
    room_structure,
    main_door,
    door_hinges,
    control_box,
    arduino_uno,
    voltage_reg,
    gsm_module,
    gsm_antenna,
    battery_18650,
    red_led,
    piezo_buzzer,
    us_pod,
    ultrasonic_sensor,
    esp_cam_base,
    esp_cam_mount,
    esp32_cam,
]

oriented = []
for p in parts:
    rp = p.rotate(Axis.Z, 180)
    rp.label = p.label
    rp.color = p.color
    oriented.append(rp)

result = Compound(
    children=oriented,
    label="Team_Preserver_Upgraded_3Wall_Doorway_Demo_V2",
)
