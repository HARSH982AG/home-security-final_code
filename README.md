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

### 3. Upgraded 3-Walled Doorway Demo Prototype (`upgraded_doorway_demo_v2`)
- **Assembly**: `3d_models/upgraded_doorway_demo_v2.step` | `3d_models/upgraded_doorway_demo_v2.stl`
- **3D-Printable Parts**: `3d_models/v2_exhibition_control_box.stl`, `3d_models/v2_hcsr04_wall_pod.stl`, `3d_models/v2_esp32_cam_housing.stl`
- **Parametric Script**: `3d_models/build_upgraded_doorway_v2.py`
- **Upgrades**: Architectural 3-walled room plinth with baseboard & doorframe trim, 35° swung-open paneled blue door with hinges & lever handle, matte-charcoal exhibition control housing (Arduino Uno, SIM900A + antenna, LM2596, 18650 UPS cell, Pin-13 Red LED, Piezo Buzzer), wall-mounted HC-SR04 pod with cable conduit, and side-wall ESP32-CAM housing with conduit.

![Upgraded 3-Walled Doorway Demo Prototype](3d_models/upgraded_doorway_demo_v2_views.png)

## Wokwi Circuit & Breadboard Simulation (`wokwi/`)
- **Wokwi Project Files**: `wokwi/diagram.json`, `wokwi/sketch.ino`, `wokwi/wokwi.toml` — open directly in Wokwi or VS Code Wokwi extension to simulate the Arduino Uno, HC-SR04, Red LED (Pin 13), Piezo Buzzer (Pin 7), and SIM900A Serial AT sequence.
- **Standalone Interactive Breadboard Simulator**: Open `wokwi/circuit_simulator.html` in any browser for a live Wokwi-style workbench with Arduino Uno, HC-SR04 slider, SIM900A GSM module, LM2596 regulator, breadboard Red LED + 220 Ω resistor + buzzer, live code-line highlighting, and 9600-baud Serial Monitor.

## Updated Arduino Sketch
- `home_security_system_fixed.ino` — Keeps `updateSerial()`, fixes the SIM900A `ATD+91...;` voice call syntax, prevents false alarms on `0 cm` ultrasonic timeouts, and adds a 5-second delay between SMS transmission and voice dialing.

