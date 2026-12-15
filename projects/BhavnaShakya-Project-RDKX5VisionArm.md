# RDK X5 Vision Arm

- **Participant:** Bhavna Shakya ([BhavnaShakya](https://github.com/BhavnaShakya)), with help from senior Vishal Bharti ([vishal7439](https://github.com/vishal7439)), DUG Sagar lead
- **Stage completed:** 3
- **Repository:** https://github.com/vishal7439/rdk-x5-vision-arm
- **Demo video:** the Stage 3 demo video (3–7 min) will be added to this PR as soon as it is uploaded. Meanwhile: [Quick start](https://github.com/vishal7439/rdk-x5-vision-arm#quick-start-from-github-in-the-rdk-x5-terminal) and [Stage 3 technical documentation](https://github.com/vishal7439/rdk-x5-vision-arm/blob/main/docs/stage3/technical.md)
- **Community post:** the final announcement in Bhavna Shakya's Discord challenge thread; the permalink will be added to this PR as soon as it is posted
- **License:** MIT

## Summary

RDK X5 Vision Arm is a 3D-printed, five-servo desk arm that sorts objects on a table by itself, with all AI running on a D-Robotics RDK X5 and no cloud. It is meant for students, makers and small workshops who want a low-cost pick-and-sort cell they can rebuild, study and extend.

An IMX219 camera on a small stand in front of the arm watches the table. YOLO11m runs on the X5's BPU through TROS, and a camera-to-table calibration with four ArUco markers turns every detection into table coordinates in millimetres. A ROS 2 sorter node gives each object an ID, waits until it is steady, and plans the whole pick with inverse kinematics and safety checks before anything moves. It then picks the object and drops it in the bin for its class. A VL53L0X time-of-flight sensor on the gripper adds a second sense: it measures the object's height before the grab and confirms after the lift that the object is still held. The camera then checks that the object has left its spot.

The arm can also be driven from IrisArm, an Android app built for this project. It shows the live camera with YOLO boxes and the ToF reading, and has joint sliders, a 3D model of the arm with two thumb sticks and a grip slider, Pick buttons, poses, tasks and voice commands. A systemd service starts the arm, the app bridge and the camera at power-on, with the servos limp until Home is tapped.

Measured result: YOLO11m (640×640) runs at 28.9 FPS on one BPU thread (34.6 ms) and gives 30.7 detections per second live from the camera. The Stage 1–3 code, the app and the documentation are public.

## Technical Highlights

- **RDK board / image:** RDK X5, RDK OS 3.5 (Ubuntu 22.04, TROS Humble), flashed and managed with RDK Studio
- **AI model and runtime:**
  - Live: YOLO11m detection, `yolo11m_detect_bayese_640x640_nv12_modified.bin` (640×640 NV12, COCO classes) on the BPU through TROS `dnn_node_example`, camera at 1920×1080
  - Stage 1 photo test: YOLO11n on the BPU
- **Sensors and actuators:**
  - IMX219 camera (MIPI CSI) on a front stand, tilted 40° toward the arm
  - VL53L0X ToF on the gripper, pointing down (I2C bus 0, 0x29)
  - PCA9685 servo driver (I2C bus 5, 0x40) with 4× MG996R and a Deao 20 kg servo at the shoulder
  - 5–6 V servo supply with a hardware switch that cuts the servos
- **ROS 2 design:** package `rdk_arm` (rclpy) with these nodes running beside TROS perception:
  - `arm_driver`: the only program on the PCA9685; checks every target and glides each move
  - `table_mapper`: pixels to table millimetres (homography from the ArUco calibration)
  - `sorter`: tracker, pick plan, ToF grab check and camera confirm
  - `tof`: gripper distance as `sensor_msgs/Range`
  - `reach`: inverse kinematics to a table point
  - `app_bridge`: HTTP on port 5001 for the IrisArm app
  - Launch files: `sort.launch.py` (the full sorter), `boot.launch.py` (the power-on service), `app.launch.py`
- **BPU evidence and performance:** `hrt_model_exec perf` on the BPU, and `hrut_somstatus` for the BPU load (table below)
- **Concurrent workloads:** YOLO11m detection on the BPU; on the CPU at the same time, the table_mapper, the sorter's tracker, the ToF node, the arm driver's glided moves and the HTTP bridge to the phone

| Model | Input | BPU latency (1 thread) | BPU FPS (1 / 2 threads) | Live detections | BPU load live | SoC temp |
|---|---|---|---|---|---|---|
| YOLO11m detect | 640×640 NV12 | 34.6 ms | 28.9 / 31.3 | 30.7 per second | 100 % | 47.5 °C idle, about 60 °C live |

The model `.bin` runs only on the BPU. The BPU ratio goes from 0 at idle to 100 % when the live detector runs, and the same perf test then drops to 97 ms and 10.3 FPS because the live YOLO11m already keeps the BPU busy.

## Architecture

```mermaid
flowchart LR
  CAM["IMX219 camera<br/>MIPI CSI"] --> YOLO["YOLO11m on the BPU<br/>TROS dnn_node_example"]
  YOLO -->|/hobot_dnn_detection| TM["table_mapper<br/>pixels to table mm"]
  TM -->|/arm/table_targets_json| SORT["sorter<br/>tracker + pick plan"]
  TOF["VL53L0X ToF<br/>tof node"] -->|/arm/tof| SORT
  SORT -->|/arm/joint_command| DRV["arm_driver<br/>safety + glided moves"]
  DRV -->|/arm/status, /arm/joint_states| SORT
  DRV -->|I2C| PCA["PCA9685<br/>5 servos"]
  APP["IrisArm app<br/>Android"] <-->|HTTP :5001| BR["app_bridge"]
  BR -->|/arm/joint_command, /arm/home, /arm/release| DRV
  TM --> BR
  TOF --> BR
  YOLO -.->|web view :8000| APP
```

The camera and YOLO11m find objects; the table_mapper places them on the table; the sorter decides what to pick, plans it, and checks the grab with the ToF and the camera. The arm_driver is the only node that moves servos, so every command, from the sorter or from the app, passes the same safety checks. The full interface tables (topics, services, HTTP endpoints, files) are in the [technical documentation](https://github.com/vishal7439/rdk-x5-vision-arm/blob/main/docs/stage3/technical.md#2-interfaces).

## Links and Evidence

- **Stage 1 (Ignite):** board check, camera, I2C, gripper, ToF and YOLO scripts in [`stage1/`](https://github.com/vishal7439/rdk-x5-vision-arm/tree/main/stage1), described in [README section 3](https://github.com/vishal7439/rdk-x5-vision-arm#3-stage-1---ignite-the-arm-can-see)
- **Stage 2 (Build):**
  - [Proposal](https://github.com/vishal7439/rdk-x5-vision-arm/blob/main/docs/stage2/proposal.md)
  - [Architecture](https://github.com/vishal7439/rdk-x5-vision-arm/blob/main/docs/stage2/architecture.md)
  - [Engineering plan](https://github.com/vishal7439/rdk-x5-vision-arm/blob/main/docs/stage2/engineering_plan.md)
  - [Roadmap](https://github.com/vishal7439/rdk-x5-vision-arm/blob/main/ROADMAP.md)
  - Calibration, kinematics and ROS 2 scripts in [`stage2/`](https://github.com/vishal7439/rdk-x5-vision-arm/tree/main/stage2)
- **Stage 3 (Launch):**
  - [Technical documentation](https://github.com/vishal7439/rdk-x5-vision-arm/blob/main/docs/stage3/technical.md): how a sort works, interfaces, calibration, safety, known issues, recovery
  - [Sorter node](https://github.com/vishal7439/rdk-x5-vision-arm/blob/main/ros2_ws/src/rdk_arm/rdk_arm/sorter_node.py) and [launch files](https://github.com/vishal7439/rdk-x5-vision-arm/tree/main/ros2_ws/src/rdk_arm/launch)
  - Power-on service: [`stage3/autostart.sh`](https://github.com/vishal7439/rdk-x5-vision-arm/blob/main/stage3/autostart.sh)
- **Benchmarks:** [benchmark section](https://github.com/vishal7439/rdk-x5-vision-arm/blob/main/docs/stage3/technical.md#8-benchmark), measured with [`stage3/01_benchmark.py`](https://github.com/vishal7439/rdk-x5-vision-arm/blob/main/stage3/01_benchmark.py)
- **Phone app:** [IrisArm](https://github.com/vishal7439/rdk-x5-vision-arm/tree/main/android/IrisArmApp) (Kotlin, Jetpack Compose, three.js 3D view)
- **Quick start** (clone, build, launch, stop, recovery): [README](https://github.com/vishal7439/rdk-x5-vision-arm#quick-start-from-github-in-the-rdk-x5-terminal)
- **Self test:** [`tests/test_armlib.py`](https://github.com/vishal7439/rdk-x5-vision-arm/blob/main/tests/test_armlib.py), 41 hardware-free checks of the kinematics, safety rules and sorter logic

## Known Limitations and Safety

**Safety**

- Every pose is checked before it is sent: joint limits, forearm never above level, fingertips at least 3 mm above the table, grip point at least 150 mm from the base, and camera-stand clearance.
- The sorter plans a whole pick before it moves, so a pick either runs to the end or is refused with the reason.
- **STOP** in the IrisArm app releases every servo, and the sorter stops at once. A switch on the servo supply cuts the servos whatever the software does.
- After power-on the servos stay limp until Home is tapped in the app.
- If the ToF sees nothing between the fingers after the lift, the arm opens and goes home instead of carrying a half-held object.

**Known limitations**

- The pretrained COCO model finds only COCO classes (bottle, cup, cell phone and so on); a custom YOLO11 for our own objects is the next step.
- The base servo turns 40° to the left (the gears meshed a few teeth off), so the left side of the table is limited until the gear is re-meshed.
- The ToF sensor is on jumper wires on the moving gripper and sometimes gives an I2C error; the ToF node reopens the sensor by itself.
- The full list with workarounds is in the [known issues](https://github.com/vishal7439/rdk-x5-vision-arm/blob/main/docs/stage3/technical.md#6-known-issues) section.

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
