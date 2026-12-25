# home-security
for IIT khadakpur, Team preserver
# Do not delete the UpdateSerial(){} function!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

## 3D CAD Models & Enclosure (`3d_models/`)

Parametric Build123d CAD models, `.STEP` assemblies, and 3D-printable `.STL` parts for **Team Preserver — Home Security System**:

### 1. 3-Walled Doorway Prototype Model
- **Assembly**: `3d_models/prototype_3wall_doorway.step` | `3d_models/prototype_3wall_doorway.stl`
- **3D-Printable Parts**: `3d_models/prototype_control_box.stl`, `3d_models/prototype_esp32_cam_mount.stl`
- **Parametric Script**: `3d_models/build_prototype_diorama.py`
- **Includes**: 3-walled room rig, blue hinged main door + silver hinges & latch, stacked control box with top screw hanger, Arduino Uno R3, LM2596 voltage regulator, SIM900A GSM module + external antenna, vertical HC-SR04 ultrasonic sensor, ESP32-CAM on the side wall, Pin-13 Red Alert LED, and color-coded jumper-wire harnesses.

![3-Walled Prototype Multi-View Render](3d_models/prototype_3wall_doorway_views.png)

### 2. Compact Wall-Mounted Enclosure (Option 2: Alarm + Security Camera)
- **Assembly**: `3d_models/home_security_system_option2.step` | `3d_models/home_security_system_option2.stl`
- **3D-Printable Enclosure**: `3d_models/enclosure_back_shell.stl`, `3d_models/enclosure_front_lid.stl`
- **Parametric Script**: `3d_models/build_security_system.py`

![Compact Enclosure Multi-View Render](3d_models/home_security_system_option2_views.png)

## Updated Arduino Sketch
- `home_security_system_fixed.ino` — Keeps `updateSerial()`, fixes the SIM900A `ATD+91...;` voice call syntax, prevents false alarms on `0 cm` ultrasonic timeouts, and adds a 5-second delay between SMS transmission and voice dialing.

