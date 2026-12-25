"""
Team Preserver — Home Security System (Exact 3-Walled Prototype 3D CAD Model)
Matches the physical exhibition prototype:
  - 3-walled open-top demonstration room (floor + back main-door wall + left & right walls)
  - Blue hinged main door with 2 silver right-edge hinges and silver left latch plate
  - Stacked wooden/enclosure control box mounted above the door with top silver screw hanger
  - Arduino Uno R3 (bottom shelf, USB/DC power facing right)
  - LM2596 Voltage Regulator (rear interior wall)
  - SIM900A GSM Module (top shelf) + vertical external GSM antenna exiting top-left
  - Vertical HC-SR04 Ultrasonic Sensor mounted on the wall beside the upper-left door edge
  - ESP32-CAM module in a wall-mount holder on the left inner side wall aimed at the door

Coordinate Convention (+Z Up):
  X: Width along main door wall (-160 Left to +160 Right)
  Y: Room depth (Y=0 inner face of back wall, +Y forward into room to +200)
  Z: Height (Z=0 floor bottom, Z=6 floor top, Z=256 wall top)
"""

from build123d import (
    Axis,
    BuildLine,
    BuildPart,
    BuildSketch,
    Circle,
    Color,
    Compound,
    Locations,
    Mode,
    Plane,
    Polyline,
    Rectangle,
    RectangleRounded,
    Sphere,
    Transition,
    export_stl,
    extrude,
    sweep,
)

# ==============================================================================
# 1. PARAMETRIC DIMENSIONS (all in mm)
# ==============================================================================
ROOM_W = 320.0         # Total width (X: -160 .. +160)
ROOM_D = 200.0         # Interior depth (Y: 0 .. +200)
WALL_H = 250.0         # Wall height above floor (Z: 6 .. 256)
WALL_T = 6.0           # Foamboard / sunboard wall & floor thickness
FLOOR_Z = WALL_T       # Z = 6.0

# Main Door (centered on Back Wall)
DOOR_CUT_W = 84.0
DOOR_CUT_H = 124.0
DOOR_Z0 = FLOOR_Z + 6.0               # Z = 12.0
DOOR_Z1 = DOOR_Z0 + DOOR_CUT_H        # Z = 136.0
DOOR_GAP = 1.0
DOOR_W = DOOR_CUT_W - 2 * DOOR_GAP    # 82.0
DOOR_H = DOOR_CUT_H - 2 * DOOR_GAP    # 122.0
DOOR_T = 5.0

# Stacked Control Box above Main Door
BOX_W = 96.0           # X: -48 .. +48
BOX_D = 64.0           # Y: 0 .. 64
BOX_H = 78.0           # Z: 136 .. 214
BOX_Z0 = DOOR_Z1       # Sits cleanly right above doorway (Z = 136.0)
BOX_Z1 = BOX_Z0 + BOX_H
BOX_T = 4.5            # Plywood / enclosure wall thickness

# Arduino Uno on Bottom Shelf (flat, USB & DC jack facing right +X)
UNO_W, UNO_D = 68.6, 53.4
UNO_X, UNO_Y = 0.0, 34.0
UNO_STANDOFF_H = 3.0
UNO_Z = BOX_Z0 + BOX_T + UNO_STANDOFF_H  # 143.5
PCB_T = 1.6

# SIM900A GSM Module under Top Shelf
GSM_W, GSM_D = 77.0, 49.0
GSM_X, GSM_Y = 0.0, 34.0
GSM_BOSS_H = 5.0
GSM_TOP_Z = BOX_Z1 - BOX_T - GSM_BOSS_H  # 204.5
GSM_PCB_Z = GSM_TOP_Z - PCB_T            # 202.9

# GSM Antenna Position (top-left of control box, matching prototype photo)
ANT_X = -28.0
ANT_Y = 46.0
ANT_HOLE_D = 10.6

# LM2596 Voltage Regulator (mounted vertically on rear inner wall of box)
REG_W, REG_H = 43.0, 21.0
REG_X = -14.0
REG_Z = 174.0
REG_STANDOFF = 2.0
REG_Y = BOX_T + REG_STANDOFF             # Y = 6.5

# Vertical HC-SR04 Ultrasonic Sensor (left of upper door edge, matching photo)
US_X = -59.0           # Clear of box left wall (-48.0) and door cutout (-42.0)
US_Z = 122.0           # Spans Z: 99.5 .. 144.5
US_W = 20.0            # Vertical orientation: 20 wide x 45 tall
US_H = 45.0
US_TX_PITCH = 26.0
US_TX_OD = 16.0
US_TX_L = 12.0
US_PAD_T = 2.0

# ESP32-CAM on Left Inner Side Wall (X = -ROOM_W/2 + WALL_T = -154.0)
LEFT_INNER_X = -ROOM_W / 2 + WALL_T      # -154.0
CAM_Y = 110.0
CAM_Z = 148.0
ESP_W = 27.0           # Width along Y
ESP_H = 40.5           # Height along Z

# ==============================================================================
# 2. 3-WALLED ROOM STRUCTURE (Floor + Back Wall + Left & Right Side Walls)
# ==============================================================================
with BuildPart() as bp_room:
    # Floor baseplate (Z: 0 -> WALL_T)
    with BuildSketch(Plane.XY):
        with Locations((0.0, (ROOM_D - WALL_T) / 2)):
            Rectangle(ROOM_W, ROOM_D + WALL_T)
    extrude(amount=WALL_T)

    # Back Wall (Main Door Wall, Y: -WALL_T -> 0, Z: WALL_T -> WALL_T + WALL_H)
    with BuildSketch(Plane.XY.offset(FLOOR_Z)):
        with Locations((0.0, -WALL_T / 2)):
            Rectangle(ROOM_W, WALL_T)
    extrude(amount=WALL_H)

    # Left Side Wall (X: -160 -> -154, Y: 0 -> ROOM_D)
    with BuildSketch(Plane.XY.offset(FLOOR_Z)):
        with Locations((-ROOM_W / 2 + WALL_T / 2, ROOM_D / 2)):
            Rectangle(WALL_T, ROOM_D)
    extrude(amount=WALL_H)

    # Right Side Wall (X: +154 -> +160, Y: 0 -> ROOM_D)
    with BuildSketch(Plane.XY.offset(FLOOR_Z)):
        with Locations((ROOM_W / 2 - WALL_T / 2, ROOM_D / 2)):
            Rectangle(WALL_T, ROOM_D)
    extrude(amount=WALL_H)

    # Main Door Cutout in Back Wall
    with BuildSketch(Plane.XZ.offset(WALL_T + 1.0)):
        with Locations((0.0, DOOR_Z0 + DOOR_CUT_H / 2)):
            Rectangle(DOOR_CUT_W, DOOR_CUT_H)
    extrude(amount=-(WALL_T + 3.0), mode=Mode.SUBTRACT)

    # Small HC-SR04 mounting spacer pad fused onto Back Wall at (US_X, US_Z)
    with BuildSketch(Plane.XZ):
        with Locations((US_X, US_Z)):
            Rectangle(US_W - 2.0, US_H - 2.0)
    extrude(amount=-US_PAD_T)  # -normal of Plane.XZ = +Y

room_structure = bp_room.part
room_structure.label = "Room_3Wall_Structure"
room_structure.color = Color(0.84, 0.81, 0.77, 1.0)  # Warm beige/cream foamboard

# ==============================================================================
# 3. BLUE MAIN DOOR, SILVER HINGES & LATCH
# ==============================================================================
with BuildPart() as bp_door:
    with BuildSketch(Plane.XZ):
        with Locations((0.0, DOOR_Z0 + DOOR_CUT_H / 2)):
            Rectangle(DOOR_W, DOOR_H)
    extrude(amount=DOOR_T)  # +normal of Plane.XZ = -Y (Y: -5 -> 0)

main_door = bp_door.part
main_door.label = "Main_Door_Blue"
main_door.color = Color(0.11, 0.21, 0.36, 1.0)  # Deep navy blue door

# 2x Silver Door Hinges (joining right edge of door to back wall at Y=0)
with BuildPart() as bp_hinges:
    for hz in (56.0, 110.0):
        # Flat hinge leaves bridging door (X=+26..+41) and wall (X=+42..+58)
        with BuildSketch(Plane.XZ):
            with Locations((42.0, hz)):
                Rectangle(32.0, 34.0)
        extrude(amount=-2.2)  # +Y direction

        # Cylindrical hinge knuckle barrel along X = 42.0 (strictly Y >= 0.0, zero wall penetration)
        with BuildSketch(Plane.XY.offset(hz - 17.0)):
            with Locations((42.0, 2.4)):
                Circle(2.4)
        extrude(amount=34.0)

door_hinges = bp_hinges.part
door_hinges.label = "Door_Hinges_Silver"
door_hinges.color = Color(0.75, 0.77, 0.80, 1.0)  # Brushed steel hinges

# Silver Door Latch / Lock Plate (left edge of blue door)
with BuildPart() as bp_latch:
    with BuildSketch(Plane.XZ):
        with Locations((-33.5, 72.0)):
            Rectangle(15.0, 20.0)
    extrude(amount=-2.8)
    # Keyhole recess
    with BuildSketch(Plane.XZ.offset(-2.8)):
        with Locations((-33.5, 72.0)):
            Circle(2.2)
    extrude(amount=1.6, mode=Mode.SUBTRACT)

door_latch = bp_latch.part
door_latch.label = "Door_Latch_Silver"
door_latch.color = Color(0.78, 0.80, 0.82, 1.0)

# ==============================================================================
# 4. TOP SILVER SCREW-HOLDER BRACKET & STACKED WOODEN CONTROL BOX
# ==============================================================================
with BuildPart() as bp_hanger:
    with BuildSketch(Plane.XZ):
        with Locations((0.0, BOX_Z1 + 10.0)):
            RectangleRounded(26.0, 20.0, 5.0)
    extrude(amount=-2.6)
    # Wall screw head protruding slightly
    with BuildSketch(Plane.XZ.offset(-2.6)):
        with Locations((0.0, BOX_Z1 + 11.0)):
            Circle(3.2)
    extrude(amount=-2.4)

wall_hanger = bp_hanger.part
wall_hanger.label = "Wall_Mount_Screw_Hanger"
wall_hanger.color = Color(0.72, 0.74, 0.76, 1.0)

# Stacked Wooden Control Box (Open-front + open right cord-access side, matching photo)
with BuildPart() as bp_box:
    # Backplate (Y: 0 -> BOX_T)
    with BuildSketch(Plane.XZ):
        with Locations((0.0, BOX_Z0 + BOX_H / 2)):
            Rectangle(BOX_W, BOX_H)
    extrude(amount=-BOX_T)

    # Bottom Shelf (Z: BOX_Z0 -> BOX_Z0 + BOX_T)
    with BuildSketch(Plane.XY.offset(BOX_Z0)):
        with Locations((0.0, BOX_D / 2)):
            Rectangle(BOX_W, BOX_D)
    extrude(amount=BOX_T)

    # Top Roof (Z: BOX_Z1 - BOX_T -> BOX_Z1)
    with BuildSketch(Plane.XY.offset(BOX_Z1 - BOX_T)):
        with Locations((0.0, BOX_D / 2)):
            Rectangle(BOX_W, BOX_D)
    extrude(amount=BOX_T)

    # Left Side Wall (X: -BOX_W/2 -> -BOX_W/2 + BOX_T)
    with BuildSketch(Plane.XY.offset(BOX_Z0)):
        with Locations((-BOX_W / 2 + BOX_T / 2, BOX_D / 2)):
            Rectangle(BOX_T, BOX_D)
    extrude(amount=BOX_H)

    # Partial Right Side Support Strip (rear half only, leaving front-right open for USB/power cables!)
    with BuildSketch(Plane.XY.offset(BOX_Z0)):
        with Locations((BOX_W / 2 - BOX_T / 2, 12.0)):
            Rectangle(BOX_T, 24.0)
    extrude(amount=BOX_H)

    # Antenna pass-through hole in Top Roof at (ANT_X, ANT_Y)
    with BuildSketch(Plane.XY.offset(BOX_Z1 - BOX_T - 1.0)):
        with Locations((ANT_X, ANT_Y)):
            Circle(ANT_HOLE_D / 2)
    extrude(amount=BOX_T + 2.0, mode=Mode.SUBTRACT)

    # Left Side Wall Cable Pass-Through Slot for HC-SR04 Jumper Harness
    with BuildSketch(Plane.YZ.offset(-BOX_W / 2 - 1.0)):
        with Locations((44.0, 163.0)):
            RectangleRounded(18.0, 14.0, 3.0)
    extrude(amount=BOX_T + 2.0, mode=Mode.SUBTRACT)

    # 4x Bottom Shelf Standoffs for Arduino Uno (Z: BOX_Z0 + BOX_T -> UNO_Z)
    uno_pads = [
        (UNO_X - 28.0, UNO_Y - 21.0),
        (UNO_X + 28.0, UNO_Y - 21.0),
        (UNO_X - 28.0, UNO_Y + 21.0),
        (UNO_X + 28.0, UNO_Y + 21.0),
    ]
    with BuildSketch(Plane.XY.offset(BOX_Z0 + BOX_T)):
        with Locations(uno_pads):
            Circle(3.0)
    extrude(amount=UNO_STANDOFF_H)

    # 4x Top Roof Hanging Bosses for SIM900A GSM Module (Z: GSM_TOP_Z -> BOX_Z1 - BOX_T)
    gsm_pads = [
        (GSM_X - 34.0, GSM_Y - 20.0),
        (GSM_X + 34.0, GSM_Y - 20.0),
        (GSM_X - 34.0, GSM_Y + 20.0),
        (GSM_X + 34.0, GSM_Y + 20.0),
    ]
    with BuildSketch(Plane.XY.offset(GSM_TOP_Z)):
        with Locations(gsm_pads):
            Circle(3.0)
    extrude(amount=GSM_BOSS_H)

    # 2x Rear Wall Standoffs for LM2596 Voltage Regulator (Y: BOX_T -> REG_Y)
    with BuildSketch(Plane.XZ.offset(-BOX_T)):
        with Locations((REG_X - 18.0, REG_Z - 7.0), (REG_X + 18.0, REG_Z + 7.0)):
            Circle(2.8)
    extrude(amount=-REG_STANDOFF)

control_box = bp_box.part
control_box.label = "Control_Box_Wooden_Enclosure"
control_box.color = Color(0.64, 0.44, 0.28, 1.0)  # Natural plywood / warm wood

# ==============================================================================
# 5. ELECTRONICS INSIDE CONTROL BOX (Arduino Uno, LM2596, SIM900A, Antenna)
# ==============================================================================

# --- 5A. Arduino Uno R3 (Bottom Shelf, USB-B & DC jack facing right +X) ---
with BuildPart() as bp_uno:
    with BuildSketch(Plane.XY.offset(UNO_Z)):
        with Locations((UNO_X, UNO_Y)):
            Rectangle(UNO_W, UNO_D)
    extrude(amount=PCB_T)

    # USB-B Connector (right-front edge, matching photo)
    with BuildSketch(Plane.XY.offset(UNO_Z + PCB_T)):
        with Locations((UNO_X + UNO_W / 2 - 6.0, UNO_Y + 12.0)):
            Rectangle(16.0, 12.0)
    extrude(amount=10.8)

    # DC Power Barrel Jack (right-back edge, matching photo)
    with BuildSketch(Plane.XY.offset(UNO_Z + PCB_T)):
        with Locations((UNO_X + UNO_W / 2 - 5.5, UNO_Y - 14.0)):
            Rectangle(14.0, 9.0)
    extrude(amount=11.0)

    # Black Pin Header Rails along front & back edges
    with BuildSketch(Plane.XY.offset(UNO_Z + PCB_T)):
        with Locations((UNO_X - 4.0, UNO_Y + UNO_D / 2 - 3.0)):
            Rectangle(46.0, 2.6)
        with Locations((UNO_X - 6.0, UNO_Y - UNO_D / 2 + 3.0)):
            Rectangle(42.0, 2.6)
    extrude(amount=8.5)

    # ATmega328P MCU IC
    with BuildSketch(Plane.XY.offset(UNO_Z + PCB_T)):
        with Locations((UNO_X - 4.0, UNO_Y - 6.0)):
            Rectangle(35.0, 9.0)
    extrude(amount=4.2)

arduino_uno = bp_uno.part
arduino_uno.label = "Arduino_Uno_R3"
arduino_uno.color = Color(0.0, 0.44, 0.50, 1.0)  # Arduino teal

# --- 5B. LM2596 Voltage Regulator (Mounted on Rear Inner Wall of Box) ---
with BuildPart() as bp_reg:
    with BuildSketch(Plane.XZ.offset(-REG_Y)):
        with Locations((REG_X, REG_Z)):
            Rectangle(REG_W, REG_H)
    extrude(amount=-PCB_T)

    # Inductor & Capacitors protruding forward (+Y)
    with BuildSketch(Plane.XZ.offset(-(REG_Y + PCB_T))):
        with Locations((REG_X - 4.0, REG_Z)):
            Rectangle(12.0, 12.0)
    extrude(amount=-7.0)

    with BuildSketch(Plane.XZ.offset(-(REG_Y + PCB_T))):
        with Locations((REG_X - 15.0, REG_Z), (REG_X + 14.0, REG_Z)):
            Circle(4.0)
    extrude(amount=-9.0)

voltage_reg = bp_reg.part
voltage_reg.label = "LM2596_Voltage_Regulator"
voltage_reg.color = Color(0.10, 0.30, 0.68, 1.0)  # Regulator blue PCB

# --- 5C. SIM900A GSM Module (Inverted under Top Roof) ---
with BuildPart() as bp_gsm:
    with BuildSketch(Plane.XY.offset(GSM_PCB_Z)):
        with Locations((GSM_X, GSM_Y)):
            Rectangle(GSM_W, GSM_D)
    extrude(amount=PCB_T)

    # SIM900A Shield Can + SIM Holder hanging downward (-Z)
    with BuildSketch(Plane.XY.offset(GSM_PCB_Z - 3.5)):
        with Locations((GSM_X + 4.0, GSM_Y)):
            Rectangle(24.0, 24.0)
    extrude(amount=3.5)

    # Right-side DC Power Jack on GSM board
    with BuildSketch(Plane.XY.offset(GSM_PCB_Z - 9.0)):
        with Locations((GSM_X + GSM_W / 2 - 5.0, GSM_Y - 12.0)):
            Rectangle(12.0, 9.0)
    extrude(amount=9.0)

gsm_module = bp_gsm.part
gsm_module.label = "SIM900A_GSM_Module"
gsm_module.color = Color(0.14, 0.15, 0.18, 1.0)  # Dark/black SIM900A board (matches photo)

# --- 5D. External GSM Stubby Antenna (Top-Left, passing up through roof) ---
with BuildPart() as bp_ant:
    # SMA base seated on top of SIM900A PCB (Z = GSM_TOP_Z -> BOX_Z1 + 6)
    with BuildSketch(Plane.XY.offset(GSM_TOP_Z)):
        with Locations((ANT_X, ANT_Y)):
            Circle(4.2)
    extrude(amount=(BOX_Z1 - GSM_TOP_Z) + 6.0)

    # Tapered black rubber ducky mast (Z: BOX_Z1 + 6 -> BOX_Z1 + 52)
    with BuildSketch(Plane.XY.offset(BOX_Z1 + 6.0)):
        with Locations((ANT_X, ANT_Y)):
            Circle(4.6)
    extrude(amount=44.0)

    with BuildSketch(Plane.XY.offset(BOX_Z1 + 50.0)):
        with Locations((ANT_X, ANT_Y)):
            Circle(3.6)
    extrude(amount=4.0)

gsm_antenna = bp_ant.part
gsm_antenna.label = "GSM_External_Antenna"
gsm_antenna.color = Color(0.10, 0.10, 0.12, 1.0)  # Matte black antenna

# ==============================================================================
# 6. VERTICAL HC-SR04 ULTRASONIC SENSOR (Mounted Left of Blue Door)
# ==============================================================================
with BuildPart() as bp_us:
    # Vertical PCB seated flush on spacer pad (Y = US_PAD_T -> US_PAD_T + PCB_T)
    with BuildSketch(Plane.XZ.offset(-US_PAD_T)):
        with Locations((US_X, US_Z)):
            Rectangle(US_W, US_H)
    extrude(amount=-PCB_T)

    # Dual vertical Ø16 mm Ultrasonic Transducers facing forward (+Y)
    with BuildSketch(Plane.XZ.offset(-(US_PAD_T + PCB_T))):
        with Locations((US_X, US_Z - US_TX_PITCH / 2), (US_X, US_Z + US_TX_PITCH / 2)):
            Circle(US_TX_OD / 2)
    extrude(amount=-US_TX_L)

    # Recessed transducer mesh faces
    with BuildSketch(Plane.XZ.offset(-(US_PAD_T + PCB_T + US_TX_L))):
        with Locations((US_X, US_Z - US_TX_PITCH / 2), (US_X, US_Z + US_TX_PITCH / 2)):
            Circle(US_TX_OD / 2 - 1.4)
    extrude(amount=1.2, mode=Mode.SUBTRACT)

ultrasonic_sensor = bp_us.part
ultrasonic_sensor.label = "HC_SR04_Ultrasonic_Sensor"
ultrasonic_sensor.color = Color(0.76, 0.78, 0.82, 1.0)  # Metallic silver barrels

# ==============================================================================
# 7. ESP32-CAM & WALL MOUNT HOLDER ON LEFT INNER SIDE WALL
# ==============================================================================
with BuildPart() as bp_cam_mount:
    # Protective wall bracket/pocket flush against Left Inner Side Wall (X = LEFT_INNER_X)
    with BuildSketch(Plane.YZ.offset(LEFT_INNER_X)):
        with Locations((CAM_Y, CAM_Z)):
            RectangleRounded(ESP_W + 10.0, ESP_H + 10.0, 4.0)
    extrude(amount=12.0)

    # Hollow inner pocket leaving 2.5 mm back wall and 3.0 mm side walls
    with BuildSketch(Plane.YZ.offset(LEFT_INNER_X + 2.5)):
        with Locations((CAM_Y, CAM_Z)):
            Rectangle(ESP_W + 1.0, ESP_H + 1.0)
    extrude(amount=9.5, mode=Mode.SUBTRACT)

esp_cam_mount = bp_cam_mount.part
esp_cam_mount.label = "ESP32_CAM_Wall_Mount"
esp_cam_mount.color = Color(0.86, 0.56, 0.62, 1.0)  # Soft rose/pink holder (matches Slide 2)

with BuildPart() as bp_esp_cam:
    # ESP32-CAM PCB seated flush inside wall mount (X: LEFT_INNER_X + 2.5 -> +4.1)
    with BuildSketch(Plane.YZ.offset(LEFT_INNER_X + 2.5)):
        with Locations((CAM_Y, CAM_Z)):
            Rectangle(ESP_W, ESP_H)
    extrude(amount=PCB_T)

    # ESP32-S Shield Module (lower half of PCB)
    with BuildSketch(Plane.YZ.offset(LEFT_INNER_X + 2.5 + PCB_T)):
        with Locations((CAM_Y, CAM_Z - 8.0)):
            Rectangle(18.0, 16.0)
    extrude(amount=3.0)

    # OV2640 Camera Module + Lens Barrel facing the doorway (+X)
    with BuildSketch(Plane.YZ.offset(LEFT_INNER_X + 2.5 + PCB_T)):
        with Locations((CAM_Y, CAM_Z + 9.0)):
            Rectangle(9.0, 9.0)
    extrude(amount=4.5)

    with BuildSketch(Plane.YZ.offset(LEFT_INNER_X + 2.5 + PCB_T + 4.5)):
        with Locations((CAM_Y, CAM_Z + 9.0)):
            Circle(3.8)
    extrude(amount=4.0)

    # Onboard White LED Flash beside camera
    with BuildSketch(Plane.YZ.offset(LEFT_INNER_X + 2.5 + PCB_T)):
        with Locations((CAM_Y - 8.0, CAM_Z + 12.0)):
            Rectangle(3.5, 3.5)
    extrude(amount=1.8)

esp32_cam = bp_esp_cam.part
esp32_cam.label = "ESP32_CAM_Module"
esp32_cam.color = Color(0.12, 0.14, 0.16, 1.0)  # Black ESP32-CAM PCB

# ==============================================================================
# 8. RED ALERT LED (PIN 13) & 3D JUMPER-WIRE ROUTING HARNESSES
# ==============================================================================
LED_X, LED_Y = 34.0, 54.0

# Black mounting collar seated flush on Control Box roof (Z = BOX_Z1)
with BuildPart() as bp_led_collar:
    with BuildSketch(Plane.XY.offset(BOX_Z1)):
        with Locations((LED_X, LED_Y)):
            Circle(3.6)
    extrude(amount=2.8)

red_led_collar = bp_led_collar.part
red_led_collar.label = "Red_LED_Bezel_Collar"
red_led_collar.color = Color(0.12, 0.12, 0.14, 1.0)

# Red 5mm Alert LED Dome seated flush on collar (Z = BOX_Z1 + 2.8)
with BuildPart() as bp_red_led:
    with BuildSketch(Plane.XY.offset(BOX_Z1 + 2.8)):
        with Locations((LED_X, LED_Y)):
            Circle(2.5)
    extrude(amount=4.5)
    with Locations((LED_X, LED_Y, BOX_Z1 + 7.3)):
        Sphere(2.5)

red_alert_led = bp_red_led.part
red_alert_led.label = "Red_Alert_LED_Pin13"
red_alert_led.color = Color(0.88, 0.08, 0.08, 1.0)  # Bright alert red


def make_jumper_wire(points, bend_radius, wire_radius, label, color):
    with BuildPart() as bp_w:
        with BuildLine() as ln:
            Polyline(*points)
        with BuildSketch(Plane(origin=ln.line @ 0, z_dir=ln.line % 0)):
            Circle(wire_radius)
        sweep(transition=Transition.ROUND)
    w = bp_w.part
    w.label = label
    w.color = color
    return w


# 4-Wire HC-SR04 Harness (Red, Yellow, White, Brown — matches prototype photo!)
# Starts flush on Arduino front header top (Z = ARDUINO_HDR_Z = 153.6),
# exits through left cable notch, loops smoothly down, and enters HC-SR04 left edge (X = -69.0).
ARDUINO_HDR_Z = UNO_Z + PCB_T + 8.5
US_LEFT_X = US_X - US_W / 2  # -69.0

hcsr04_wire_specs = [
    ("Wire_HCSR04_VCC_Red", Color(0.82, 0.12, 0.12, 1.0), -24.0, 48.0, 166.0, -78.5, 128.0),
    ("Wire_HCSR04_TRIG_Yellow", Color(0.92, 0.78, 0.10, 1.0), -21.0, 45.5, 164.0, -81.0, 124.0),
    ("Wire_HCSR04_ECHO_White", Color(0.92, 0.92, 0.90, 1.0), -18.0, 43.0, 162.0, -83.5, 120.0),
    ("Wire_HCSR04_GND_Brown", Color(0.42, 0.24, 0.12, 1.0), -15.0, 40.5, 160.0, -86.0, 116.0),
]

jumper_wires = []
for w_label, w_color, x_start, y_slot, z_slot, x_arc, z_end in hcsr04_wire_specs:
    pts = [
        (x_start, UNO_Y + UNO_D / 2 - 3.0, ARDUINO_HDR_Z),
        (x_start, UNO_Y + UNO_D / 2 - 3.0, z_slot),
        (x_start, y_slot, z_slot),
        (x_arc, y_slot, z_slot),
        (x_arc, US_PAD_T + PCB_T / 2, z_slot),
        (x_arc, US_PAD_T + PCB_T / 2, z_end),
        (US_LEFT_X, US_PAD_T + PCB_T / 2, z_end),
    ]
    jumper_wires.append(
        make_jumper_wire(pts, 2.0, 0.72, w_label, w_color)
    )

# 3-Wire SIM900A <-> Arduino Internal Harness (Blue TX, White RX, Black GND)
gsm_wire_specs = [
    ("Wire_GSM_TX_Pin3_Blue", Color(0.12, 0.36, 0.86, 1.0), -6.0, 62.0),
    ("Wire_GSM_RX_Pin2_White", Color(0.90, 0.90, 0.88, 1.0), 0.0, 62.5),
    ("Wire_GSM_GND_Black", Color(0.14, 0.14, 0.16, 1.0), 6.0, 62.0),
]
for w_label, w_color, wx, y_mid in gsm_wire_specs:
    pts = [
        (wx, UNO_Y + UNO_D / 2 - 3.0, ARDUINO_HDR_Z),
        (wx, UNO_Y + UNO_D / 2 - 3.0, ARDUINO_HDR_Z + 10.0),
        (wx, y_mid, ARDUINO_HDR_Z + 10.0),
        (wx, y_mid, GSM_PCB_Z - 10.0),
        (wx, GSM_Y + GSM_D / 2 - 4.5, GSM_PCB_Z - 10.0),
        (wx, GSM_Y + GSM_D / 2 - 4.5, GSM_PCB_Z),
    ]
    jumper_wires.append(
        make_jumper_wire(pts, 2.0, 0.72, w_label, w_color)
    )

# ==============================================================================
# 9. EXPORT & FULL PROTOTYPE ASSEMBLY COMPOUND (Oriented Facing -Y Front View)
# ==============================================================================
export_stl(control_box, "prototype_control_box.stl")
export_stl(esp_cam_mount, "prototype_esp32_cam_mount.stl")

parts = [
    room_structure,
    main_door,
    door_hinges,
    door_latch,
    wall_hanger,
    control_box,
    arduino_uno,
    voltage_reg,
    gsm_module,
    gsm_antenna,
    ultrasonic_sensor,
    esp_cam_mount,
    esp32_cam,
    red_led_collar,
    red_alert_led,
    *jumper_wires,
]

oriented_parts = []
for p in parts:
    rp = p.rotate(Axis.Z, 180)
    rp.label = p.label
    rp.color = p.color
    oriented_parts.append(rp)

result = Compound(
    children=oriented_parts,
    label="Team_Preserver_3Wall_Doorway_Prototype",
)
