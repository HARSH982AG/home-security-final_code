"""
Team Preserver — Home Security System (Option 2: Alarm + Security Camera)
Parametric 3D CAD Assembly & 3D-Printable Enclosure in Build123d.

Coordinate Convention (Wall-Mounted Orientation):
  X: Width  (-X Left, +X Right)
  Y: Height (-Y Bottom toward floor/power cord, +Y Top toward GSM antenna)
  Z: Depth  (Z=0 Wall backplane, +Z Outward toward room/doorway)
"""

from build123d import (
    Align,
    Axis,
    Box,
    BuildPart,
    BuildSketch,
    Circle,
    Color,
    Compound,
    Cylinder,
    Locations,
    Mode,
    Plane,
    Pos,
    Rectangle,
    RectangleRounded,
    Rot,
    SlotOverall,
    chamfer,
    export_stl,
    extrude,
    fillet,
)

# ==============================================================================
# 1. PARAMETRIC DIMENSIONS (all in mm)
# ==============================================================================
ENC_W = 156.0          # Outer width (X)
ENC_H = 126.0          # Outer height (Y)
ENC_CORNER_R = 8.0     # Outer corner radius
WALL_T = 2.8           # Side wall thickness
BACK_T = 3.0           # Backplate thickness
LID_FACE_T = 2.8       # Front cover faceplate thickness

BACK_SHELL_D = 36.0    # Back shell depth (Z: 0 -> 36.0)
LID_D = 12.0           # Front cover depth (Z: 36.0 -> 48.0)
TOTAL_D = BACK_SHELL_D + LID_D

LIP_DEPTH = 3.0        # Lid inner alignment lip engagement depth
LIP_THICK = 1.6        # Lid inner lip wall thickness
LIP_CLEAR = 0.30       # Radial print clearance between shell inner wall and lid lip

# Internal cavity bounds
INNER_W = ENC_W - 2 * WALL_T      # 150.4 mm
INNER_H = ENC_H - 2 * WALL_T      # 120.4 mm
STANDOFF_H = 6.0                  # Backplate PCB standoff height
PCB_Z_BASE = BACK_T + STANDOFF_H  # 9.0 mm
PCB_T = 1.6                       # Standard FR4 PCB thickness

# Cover fastening corner boss locations (4x M3)
BOSS_X = ENC_W / 2 - WALL_T - 4.7   # 70.5 mm
BOSS_Y = ENC_H / 2 - WALL_T - 4.7   # 55.5 mm
BOSS_OD = 7.4
BOSS_ID = 2.8                       # M3 self-tapping / insert pilot

# Wall-mount external screw holder tabs (Slide 9: "screw the board onto the wall")
EAR_PROTRUSION = 14.0
EAR_HEIGHT = 24.0
EAR_THICK = 4.5
EAR_HOLE_D = 4.6                    # #8 / M4 wall screw clearance

# Component placement centers
UNO_X, UNO_Y = -36.0, -22.0         # Arduino Uno (rotated 90 deg: 53.4 W x 68.6 H)
UNO_W, UNO_H = 53.4, 68.6

GSM_X, GSM_Y = 37.0, -15.0          # SIM900A GSM module (vertical: 49.0 W x 77.0 H)
GSM_W, GSM_H = 49.0, 77.0

REG_X, REG_Y = -35.0, 38.0          # LM2596 Voltage Regulator (43.0 W x 21.0 H)
REG_W, REG_H = 43.0, 21.0

# Front-lid mounted sensor & camera centers
CAM_X, CAM_Y = 0.0, 20.0            # Security Camera module (32 x 32 mm PCB)
CAM_W, CAM_H = 32.0, 32.0
CAM_LENS_OD = 14.0
CAM_CUTOUT_D = 15.2
CAM_PCB_Z = TOTAL_D - LID_FACE_T - 14.0  # Z = 31.2 -> 32.8

US_X, US_Y = 0.0, -22.0             # HC-SR04 Ultrasonic sensor (45 x 20 mm PCB)
US_W, US_H = 45.0, 20.0
US_TX_PITCH = 26.0                  # Center-to-center transducer spacing
US_TX_OD = 16.0
US_TX_H = 12.0
US_CUTOUT_D = 16.6
US_PCB_Z = TOTAL_D - LID_FACE_T - 11.6   # Z = 33.6 -> 35.2

LED_X, LED_Y = 28.0, 20.0           # Status LED aperture on front cover

# Antenna bulkhead center on top wall (+Y)
ANT_X = GSM_X
ANT_Z = 16.0
ANT_HOLE_D = 6.8                    # Standard SMA bulkhead pass-through

# ==============================================================================
# 2. BACK ENCLOSURE SHELL (3D-Printable Part 1)
# ==============================================================================
with BuildPart() as bp_shell:
    # Outer shell block
    with BuildSketch(Plane.XY):
        RectangleRounded(ENC_W, ENC_H, ENC_CORNER_R)
    extrude(amount=BACK_SHELL_D)

    # Hollow out interior cavity
    with BuildSketch(Plane.XY.offset(BACK_T)):
        RectangleRounded(INNER_W, INNER_H, max(ENC_CORNER_R - WALL_T, 2.0))
    extrude(amount=BACK_SHELL_D - BACK_T, mode=Mode.SUBTRACT)

    # 2x Wall-Mount Screw Holder Tabs (Left & Right, flush with wall Z=0)
    for sx in (-1, 1):
        tab_cx = sx * (ENC_W / 2 + EAR_PROTRUSION / 2 - 2.0)
        with BuildSketch(Plane.XY):
            with Locations((tab_cx, 0.0)):
                RectangleRounded(EAR_PROTRUSION + 4.0, EAR_HEIGHT, 4.0)
        extrude(amount=EAR_THICK)

        # Wall screw clearance hole + countersink
        hole_x = sx * (ENC_W / 2 + EAR_PROTRUSION / 2)
        with BuildSketch(Plane.XY):
            with Locations((hole_x, 0.0)):
                Circle(EAR_HOLE_D / 2)
        extrude(amount=EAR_THICK, mode=Mode.SUBTRACT)

    # 4x Internal Corner Cover Screw Bosses (Z: BACK_T -> BACK_SHELL_D)
    corner_pts = [
        (-BOSS_X, -BOSS_Y),
        (BOSS_X, -BOSS_Y),
        (BOSS_X, BOSS_Y),
        (-BOSS_X, BOSS_Y),
    ]
    with BuildSketch(Plane.XY.offset(BACK_T)):
        with Locations(corner_pts):
            Circle(BOSS_OD / 2)
    extrude(amount=BACK_SHELL_D - BACK_T)

    with BuildSketch(Plane.XY.offset(BACK_SHELL_D - 10.0)):
        with Locations(corner_pts):
            Circle(BOSS_ID / 2)
    extrude(amount=10.0, mode=Mode.SUBTRACT)

    # Internal PCB Standoffs (Z: BACK_T -> PCB_Z_BASE)
    uno_holes = [
        (UNO_X - UNO_W / 2 + 4.0, UNO_Y - UNO_H / 2 + 14.0),
        (UNO_X + UNO_W / 2 - 4.0, UNO_Y - UNO_H / 2 + 15.2),
        (UNO_X - UNO_W / 2 + 8.0, UNO_Y + UNO_H / 2 - 3.5),
        (UNO_X + UNO_W / 2 - 8.0, UNO_Y + UNO_H / 2 - 3.5),
    ]
    gsm_holes = [
        (GSM_X - GSM_W / 2 + 3.5, GSM_Y - GSM_H / 2 + 3.5),
        (GSM_X + GSM_W / 2 - 3.5, GSM_Y - GSM_H / 2 + 3.5),
        (GSM_X - GSM_W / 2 + 3.5, GSM_Y + GSM_H / 2 - 3.5),
        (GSM_X + GSM_W / 2 - 3.5, GSM_Y + GSM_H / 2 - 3.5),
    ]
    reg_holes = [
        (REG_X - REG_W / 2 + 3.5, REG_Y - REG_H / 2 + 3.5),
        (REG_X + REG_W / 2 - 3.5, REG_Y + REG_H / 2 - 3.5),
    ]
    all_standoffs = uno_holes + gsm_holes + reg_holes

    with BuildSketch(Plane.XY.offset(BACK_T)):
        with Locations(all_standoffs):
            Circle(3.0)
    extrude(amount=STANDOFF_H)

    with BuildSketch(Plane.XY.offset(BACK_T + 1.0)):
        with Locations(all_standoffs):
            Circle(1.3)
    extrude(amount=STANDOFF_H - 1.0, mode=Mode.SUBTRACT)

    # Bottom Wall Cutouts (-Y wall): Arduino USB-B Port & DC Barrel Jack
    # Plane XZ at Y = -ENC_H/2 (normal points -Y)
    with BuildSketch(Plane.XZ.offset(ENC_H / 2)):
        # USB-B cutout aligned with Arduino USB connector
        with Locations((UNO_X - 11.0, PCB_Z_BASE + PCB_T + 5.6)):
            RectangleRounded(13.6, 12.2, 1.5)
        # DC Barrel Jack cutout
        with Locations((UNO_X + 14.0, PCB_Z_BASE + PCB_T + 5.6)):
            RectangleRounded(10.6, 12.2, 1.5)
    extrude(amount=-WALL_T - 2.0, both=True, mode=Mode.SUBTRACT)

    # Top Wall Cutout (+Y wall): GSM SMA Antenna Bulkhead Hole
    with BuildSketch(Plane.XZ.offset(-ENC_H / 2)):
        with Locations((ANT_X, ANT_Z)):
            Circle(ANT_HOLE_D / 2)
    extrude(amount=WALL_T + 2.0, both=True, mode=Mode.SUBTRACT)

    # Side Ventilation Louvers (Left -X and Right +X walls, vertical slots above & below screw ears)
    for sx in (-1, 1):
        with BuildSketch(Plane.YZ.offset(sx * ENC_W / 2)):
            for vy in (-40.0, -32.0, -24.0, 24.0, 32.0, 40.0):
                with Locations((vy, 20.0)):
                    SlotOverall(14.0, 2.6, rotation=90)
        extrude(amount=WALL_T + 2.0, both=True, mode=Mode.SUBTRACT)

    # External back-edge chamfer for crisp industrial finish
    back_outer_edges = bp_shell.edges().filter_by(
        lambda e: abs(e.center().Z) < 0.1 and e.length > 5.0
    )
    # Keep chamfer modest and clean on bottom/top outer rim
    try:
        chamfer(
            bp_shell.faces().sort_by(Axis.Z)[0].outer_wire().edges(),
            length=0.8,
        )
    except Exception:
        pass

back_shell = bp_shell.part
back_shell.label = "Enclosure_Back_Shell"
back_shell.color = Color(0.22, 0.25, 0.29, 1.0)  # Matte charcoal slate

# ==============================================================================
# 3. FRONT COVER / LID WITH SENSOR & CAMERA BEZELS (3D-Printable Part 2)
# ==============================================================================
with BuildPart() as bp_lid:
    # Main front cover body (Z: BACK_SHELL_D -> TOTAL_D)
    with BuildSketch(Plane.XY.offset(BACK_SHELL_D)):
        RectangleRounded(ENC_W, ENC_H, ENC_CORNER_R)
    extrude(amount=LID_D)

    # Hollow out underside of lid (Z: BACK_SHELL_D -> TOTAL_D - LID_FACE_T)
    with BuildSketch(Plane.XY.offset(BACK_SHELL_D)):
        RectangleRounded(INNER_W, INNER_H, max(ENC_CORNER_R - WALL_T, 2.0))
    extrude(amount=LID_D - LID_FACE_T, mode=Mode.SUBTRACT)

    # Inner Alignment Lip (Z: BACK_SHELL_D - LIP_DEPTH -> BACK_SHELL_D)
    # Fits inside back shell with LIP_CLEAR radial clearance, bridged cleanly into lid wall at Z=BACK_SHELL_D..+2.0
    lip_outer_w = INNER_W - 2 * LIP_CLEAR
    lip_outer_h = INNER_H - 2 * LIP_CLEAR
    lip_inner_w = lip_outer_w - 2 * LIP_THICK
    lip_inner_h = lip_outer_h - 2 * LIP_THICK

    # Internal bridge step fusing the alignment lip to the lid's outer perimeter wall
    with BuildSketch(Plane.XY.offset(BACK_SHELL_D)):
        RectangleRounded(INNER_W + 1.0, INNER_H + 1.0, max(ENC_CORNER_R - WALL_T + 0.5, 2.0))
        RectangleRounded(
            lip_inner_w,
            lip_inner_h,
            max(ENC_CORNER_R - WALL_T - LIP_CLEAR - LIP_THICK, 1.0),
            mode=Mode.SUBTRACT,
        )
    extrude(amount=2.5)

    with BuildSketch(Plane.XY.offset(BACK_SHELL_D - LIP_DEPTH)):
        RectangleRounded(lip_outer_w, lip_outer_h, max(ENC_CORNER_R - WALL_T - LIP_CLEAR, 1.5))
        RectangleRounded(
            lip_inner_w,
            lip_inner_h,
            max(ENC_CORNER_R - WALL_T - LIP_CLEAR - LIP_THICK, 1.0),
            mode=Mode.SUBTRACT,
        )
    extrude(amount=LIP_DEPTH + 1.0)

    # Subtract corner clearance pockets from alignment lip so it doesn't collide with shell bosses
    with BuildSketch(Plane.XY.offset(BACK_SHELL_D - LIP_DEPTH - 0.5)):
        with Locations(corner_pts):
            Circle(BOSS_OD / 2 + 0.5)
    extrude(amount=LIP_DEPTH + 0.5, mode=Mode.SUBTRACT)

    # 4x Lid Corner Fastener Bosses (inside lid, Z: BACK_SHELL_D -> TOTAL_D - LID_FACE_T)
    with BuildSketch(Plane.XY.offset(BACK_SHELL_D)):
        with Locations(corner_pts):
            Circle(BOSS_OD / 2)
    extrude(amount=LID_D - LID_FACE_T)

    # M3 Clearance Holes + Counterbores from front face
    with BuildSketch(Plane.XY.offset(BACK_SHELL_D)):
        with Locations(corner_pts):
            Circle(1.7)
    extrude(amount=LID_D, mode=Mode.SUBTRACT)

    with BuildSketch(Plane.XY.offset(TOTAL_D - 2.6)):
        with Locations(corner_pts):
            Circle(3.1)
    extrude(amount=2.6, mode=Mode.SUBTRACT)

    # Internal Standoffs for Security Camera PCB (Z: CAM_PCB_Z + PCB_T -> TOTAL_D - LID_FACE_T)
    cam_boss_pts = [
        (CAM_X - 13.5, CAM_Y - 13.5),
        (CAM_X + 13.5, CAM_Y - 13.5),
        (CAM_X - 13.5, CAM_Y + 13.5),
        (CAM_X + 13.5, CAM_Y + 13.5),
    ]
    cam_boss_h = (TOTAL_D - LID_FACE_T) - (CAM_PCB_Z + PCB_T)
    with BuildSketch(Plane.XY.offset(CAM_PCB_Z + PCB_T)):
        with Locations(cam_boss_pts):
            Circle(2.4)
    extrude(amount=cam_boss_h)

    with BuildSketch(Plane.XY.offset(CAM_PCB_Z + PCB_T)):
        with Locations(cam_boss_pts):
            Circle(1.0)
    extrude(amount=cam_boss_h - 1.5, mode=Mode.SUBTRACT)

    # Internal Standoffs for HC-SR04 Ultrasonic Sensor PCB (Z: US_PCB_Z + PCB_T -> TOTAL_D - LID_FACE_T)
    us_boss_pts = [
        (US_X - 20.5, US_Y - 8.0),
        (US_X + 20.5, US_Y - 8.0),
        (US_X - 20.5, US_Y + 8.0),
        (US_X + 20.5, US_Y + 8.0),
    ]
    us_boss_h = (TOTAL_D - LID_FACE_T) - (US_PCB_Z + PCB_T)
    with BuildSketch(Plane.XY.offset(US_PCB_Z + PCB_T)):
        with Locations(us_boss_pts):
            Circle(2.1)
    extrude(amount=us_boss_h)

    # Raised Decorative Bezel Ring around Security Camera (front face +Z)
    with BuildSketch(Plane.XY.offset(TOTAL_D)):
        with Locations((CAM_X, CAM_Y)):
            Circle(CAM_CUTOUT_D / 2 + 2.8)
    extrude(amount=1.6)

    # Raised Decorative Bezel Frame around Ultrasonic Sensor Pair
    with BuildSketch(Plane.XY.offset(TOTAL_D)):
        with Locations((US_X, US_Y)):
            RectangleRounded(US_TX_PITCH + US_CUTOUT_D + 5.0, US_CUTOUT_D + 5.0, 9.0)
    extrude(amount=1.2)

    # Cutouts through Front Faceplate: Camera Lens, 2x Ultrasonic Transducers, Status LED
    with BuildSketch(Plane.XY.offset(TOTAL_D - LID_FACE_T - 1.0)):
        # Camera lens aperture
        with Locations((CAM_X, CAM_Y)):
            Circle(CAM_CUTOUT_D / 2)
        # Dual HC-SR04 transducer apertures
        with Locations((US_X - US_TX_PITCH / 2, US_Y), (US_X + US_TX_PITCH / 2, US_Y)):
            Circle(US_CUTOUT_D / 2)
        # Status LED aperture
        with Locations((LED_X, LED_Y)):
            Circle(2.2)
    extrude(amount=LID_FACE_T + 4.0, mode=Mode.SUBTRACT)

    # Subtle front outer rim chamfer
    try:
        front_edges = bp_lid.edges().filter_by(
            lambda e: abs(e.center().Z - TOTAL_D) < 0.05 and e.length > 10.0
        )
        chamfer(front_edges, length=1.2)
    except Exception:
        pass

front_lid = bp_lid.part
front_lid.label = "Enclosure_Front_Lid"
front_lid.color = Color(0.86, 0.88, 0.90, 1.0)  # Clean matte pearl white/light gray

# ==============================================================================
# 4. INTERNAL ELECTRONICS ASSEMBLY (Reference Solids Seated Flush on Standoffs)
# ==============================================================================

# --- 4A. Arduino Uno R3 (Rotated 90 deg, USB-B & DC jack at -Y) ---
with BuildPart() as bp_uno:
    with BuildSketch(Plane.XY.offset(PCB_Z_BASE)):
        with Locations((UNO_X, UNO_Y)):
            Rectangle(UNO_W, UNO_H)
    extrude(amount=PCB_T)

    # USB-B Connector (facing -Y)
    with BuildSketch(Plane.XY.offset(PCB_Z_BASE + PCB_T)):
        with Locations((UNO_X - 11.0, UNO_Y - UNO_H / 2 + 6.5)):
            Rectangle(12.0, 16.0)
    extrude(amount=10.8)

    # DC Power Barrel Jack (facing -Y)
    with BuildSketch(Plane.XY.offset(PCB_Z_BASE + PCB_T)):
        with Locations((UNO_X + 14.0, UNO_Y - UNO_H / 2 + 6.0)):
            Rectangle(9.0, 14.0)
    extrude(amount=11.0)

    # ATmega328P MCU IC
    with BuildSketch(Plane.XY.offset(PCB_Z_BASE + PCB_T)):
        with Locations((UNO_X + 6.0, UNO_Y + 6.0)):
            Rectangle(9.0, 35.0)
    extrude(amount=4.2)

    # Pin Header Strips (left & right long edges)
    with BuildSketch(Plane.XY.offset(PCB_Z_BASE + PCB_T)):
        with Locations((UNO_X - UNO_W / 2 + 3.0, UNO_Y + 4.0)):
            Rectangle(2.6, 46.0)
        with Locations((UNO_X + UNO_W / 2 - 3.0, UNO_Y + 6.0)):
            Rectangle(2.6, 42.0)
    extrude(amount=8.5)

arduino_uno = bp_uno.part
arduino_uno.label = "Arduino_Uno_R3"
arduino_uno.color = Color(0.0, 0.48, 0.52, 1.0)  # Classic Arduino teal

# --- 4B. SIM900A GSM Module (Vertical, SMA antenna exiting +Y) ---
with BuildPart() as bp_gsm:
    with BuildSketch(Plane.XY.offset(PCB_Z_BASE)):
        with Locations((GSM_X, GSM_Y)):
            Rectangle(GSM_W, GSM_H)
    extrude(amount=PCB_T)

    # SIM900A Metallic RF Shield Can
    with BuildSketch(Plane.XY.offset(PCB_Z_BASE + PCB_T)):
        with Locations((GSM_X, GSM_Y + 8.0)):
            Rectangle(24.0, 24.0)
    extrude(amount=3.5)

    # SIM Card Holder Tray
    with BuildSketch(Plane.XY.offset(PCB_Z_BASE + PCB_T)):
        with Locations((GSM_X, GSM_Y - 19.0)):
            Rectangle(26.0, 18.0)
    extrude(amount=2.6)

    # Electrolytic Decoupling Cap & Power Header
    with BuildSketch(Plane.XY.offset(PCB_Z_BASE + PCB_T)):
        with Locations((GSM_X - 15.0, GSM_Y + 24.0)):
            Circle(4.5)
    extrude(amount=8.0)

    # Onboard SMA RF Connector + Coax Bridge to Top Bulkhead
    with BuildSketch(Plane.XY.offset(PCB_Z_BASE + PCB_T)):
        with Locations((ANT_X, GSM_Y + GSM_H / 2 - 4.0)):
            Rectangle(8.0, 8.0)
    extrude(amount=6.5)

gsm_module = bp_gsm.part
gsm_module.label = "SIM900A_GSM_Module"
gsm_module.color = Color(0.65, 0.14, 0.16, 1.0)  # SIM900A red PCB

# --- 4C. External GSM Stubby Whip Antenna (Seated on Top Wall +Y) ---
with BuildPart() as bp_ant:
    # Bulkhead nut + threaded collar seated on top wall (Y = ENC_H/2)
    with BuildSketch(Plane.XZ.offset(-ENC_H / 2)):
        with Locations((ANT_X, ANT_Z)):
            Circle(5.0)
    extrude(amount=-5.0)  # +Y direction in Plane.XZ.offset(-ENC_H/2)

    # Antenna mast extending upward (+Y)
    with BuildSketch(Plane.XZ.offset(-(ENC_H / 2 + 5.0))):
        with Locations((ANT_X, ANT_Z)):
            Circle(3.8)
    extrude(amount=-46.0)

    # Rounded top cap
    with BuildSketch(Plane.XZ.offset(-(ENC_H / 2 + 51.0))):
        with Locations((ANT_X, ANT_Z)):
            Circle(3.4)
    extrude(amount=-3.0)

gsm_antenna = bp_ant.part
gsm_antenna.label = "GSM_External_Antenna"
gsm_antenna.color = Color(0.12, 0.12, 0.14, 1.0)  # Matte black rubber ducky

# --- 4D. LM2596 Voltage Regulator Module ---
with BuildPart() as bp_reg:
    with BuildSketch(Plane.XY.offset(PCB_Z_BASE)):
        with Locations((REG_X, REG_Y)):
            Rectangle(REG_W, REG_H)
    extrude(amount=PCB_T)

    # Power Inductor
    with BuildSketch(Plane.XY.offset(PCB_Z_BASE + PCB_T)):
        with Locations((REG_X - 4.0, REG_Y)):
            Rectangle(12.0, 12.0)
    extrude(amount=7.2)

    # Input & Output Electrolytic Capacitors
    with BuildSketch(Plane.XY.offset(PCB_Z_BASE + PCB_T)):
        with Locations((REG_X - 15.0, REG_Y), (REG_X + 14.0, REG_Y)):
            Circle(4.0)
    extrude(amount=9.5)

    # Blue Precision Trimmer Potentiometer
    with BuildSketch(Plane.XY.offset(PCB_Z_BASE + PCB_T)):
        with Locations((REG_X + 5.5, REG_Y + 4.5)):
            Rectangle(4.5, 9.5)
    extrude(amount=10.0)

voltage_reg = bp_reg.part
voltage_reg.label = "LM2596_Voltage_Regulator"
voltage_reg.color = Color(0.10, 0.30, 0.68, 1.0)  # Regulator blue PCB

# --- 4E. HC-SR04 Ultrasonic Sensor (Mounted inside Front Lid) ---
with BuildPart() as bp_us:
    with BuildSketch(Plane.XY.offset(US_PCB_Z)):
        with Locations((US_X, US_Y)):
            Rectangle(US_W, US_H)
    extrude(amount=PCB_T)

    # Dual Ø16 mm Ultrasonic Transducer Barrels protruding through front lid
    with BuildSketch(Plane.XY.offset(US_PCB_Z + PCB_T)):
        with Locations((US_X - US_TX_PITCH / 2, US_Y), (US_X + US_TX_PITCH / 2, US_Y)):
            Circle(US_TX_OD / 2)
    extrude(amount=US_TX_H)

    # Recessed mesh face detail on transducers
    with BuildSketch(Plane.XY.offset(US_PCB_Z + PCB_T + US_TX_H - 1.2)):
        with Locations((US_X - US_TX_PITCH / 2, US_Y), (US_X + US_TX_PITCH / 2, US_Y)):
            Circle(US_TX_OD / 2 - 1.4)
    extrude(amount=1.2, mode=Mode.SUBTRACT)

ultrasonic_sensor = bp_us.part
ultrasonic_sensor.label = "HC_SR04_Ultrasonic_Sensor"
ultrasonic_sensor.color = Color(0.76, 0.78, 0.82, 1.0)  # Brushed aluminum transducers

# --- 4F. Security Camera Module (Option 2, Mounted inside Front Lid) ---
with BuildPart() as bp_cam:
    with BuildSketch(Plane.XY.offset(CAM_PCB_Z)):
        with Locations((CAM_X, CAM_Y)):
            Rectangle(CAM_W, CAM_H)
    extrude(amount=PCB_T)

    # M12 Lens Holder Base
    with BuildSketch(Plane.XY.offset(CAM_PCB_Z + PCB_T)):
        with Locations((CAM_X, CAM_Y)):
            Rectangle(18.0, 18.0)
    extrude(amount=6.0)

    # Cylindrical Camera Lens Barrel extending to front bezel
    with BuildSketch(Plane.XY.offset(CAM_PCB_Z + PCB_T + 6.0)):
        with Locations((CAM_X, CAM_Y)):
            Circle(CAM_LENS_OD / 2)
    extrude(amount=10.0)

    # Recessed Glass Aperture Ring
    with BuildSketch(Plane.XY.offset(CAM_PCB_Z + PCB_T + 15.0)):
        with Locations((CAM_X, CAM_Y)):
            Circle(4.8)
    extrude(amount=1.0, mode=Mode.SUBTRACT)

security_camera = bp_cam.part
security_camera.label = "Security_Camera_Module"
security_camera.color = Color(0.14, 0.15, 0.18, 1.0)  # Dark anodized lens & PCB

# --- 4G. 4x M3 Cover Fasteners (Seated in Lid Counterbores) ---
with BuildPart() as bp_screws:
    with BuildSketch(Plane.XY.offset(TOTAL_D - 2.6)):
        with Locations(corner_pts):
            Circle(2.7)
    extrude(amount=2.4)
    # Hex socket recess
    with BuildSketch(Plane.XY.offset(TOTAL_D - 1.4)):
        with Locations(corner_pts):
            Circle(1.3)
    extrude(amount=1.2, mode=Mode.SUBTRACT)

cover_screws = bp_screws.part
cover_screws.label = "M3_Cover_Fasteners"
cover_screws.color = Color(0.60, 0.62, 0.66, 1.0)  # Stainless steel

# ==============================================================================
# 5. EXPORT DEDICATED 3D-PRINTABLE ENCLOSURE STLs & FULL ASSEMBLY COMPOUND
# ==============================================================================
export_stl(back_shell, "enclosure_back_shell.stl")
export_stl(front_lid, "enclosure_front_lid.stl")

result = Compound(
    children=[
        back_shell,
        front_lid,
        arduino_uno,
        gsm_module,
        gsm_antenna,
        voltage_reg,
        ultrasonic_sensor,
        security_camera,
        cover_screws,
    ],
    label="Team_Preserver_Home_Security_System_Option2",
)
