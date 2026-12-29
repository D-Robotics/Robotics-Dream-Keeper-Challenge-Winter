# Rescue Rover — Retrieving Lost Items from Under Furniture

- **Participant:** Junpei Takubo
- **Challenge:** Robotics Dream Keeper Challenge Winter 2026
- **Platform:** D-Robotics RDK X5
- **Stage submitted:** Stage 3 — Launch
- **Project Status:** Physical smartphone retrieval demo recorded
- **Demo Video:** [Rescue Rover on YouTube](https://youtu.be/Tq1InqSpwPs)
- **Public Source:** [Final demo branch](https://github.com/j-takurou/rdk-x5-robotics-challenge/tree/challenge/push-retrieve-20261229)
- **Community post:** [Rescue Rover challenge thread and progress updates](https://discord.com/channels/1300358874280230994/1566352008678473819) (Discord server access required)
- **ROS 2 License:** [Apache-2.0](https://github.com/j-takurou/rdk-x5-robotics-challenge/blob/challenge/push-retrieve-20261229/ros2_ws/LICENSE)

## 1. Project Overview

**Tagline: Bringing lost items back from hard-to-reach spaces.**

Have you ever dropped your smartphone, cosmetics, or another small item under a bed or sofa, only to find it impossible to reach without moving the furniture?

**Rescue Rover** is a compact, low-profile mobile robot designed to retrieve everyday objects from narrow spaces beneath furniture.

The goal is to build a robot that can:

1. **Reach** — Enter low-clearance spaces under beds and sofas.
2. **Find** — Locate lost objects using onboard AI vision.
3. **Retrieve** — Grasp and bring objects back to an accessible location.

Unlike a conventional object-detection demo, Rescue Rover aims to connect AI perception with physical interaction to solve a practical household problem.

The final prototype uses an IMX219 camera and YOLO11s segmentation on the RDK X5 BPU. As it approaches, ROS 2 and wheel odometry guide the rover toward the near edge of the phone. It pushes the phone between the jaws, checks the camera image in that area, closes the gripper, and reverses. In continuous mode, it opens the jaws and waits for the camera view to clear before searching again.

The public demo shows the physical robot. The December 29 trial log records two pullback phases and a third approach stopped by the operator. One of the two pullbacks relied on an odometry-based confirmation and may have left the phone behind. The source package includes the demo launcher, ROS 2 nodes, calibration examples, printable hardware, and a simulation that exercises the handoff to the next search.

---

## 2. Stage 1 — Ignite: Board Bring-Up and First AI Task

**Status: Initial Hardware and AI Tests Completed**

### Board Bring-Up

I flashed an official Ubuntu-based RDK X5 system image using RDK Studio and established SSH access from a MacBook Air M1 via USB Type-C.

One issue was configuring the USB virtual Ethernet interface on macOS.

The RDK X5 was recognized as `sunrise5`, but the host network interface did not initially have a working IPv4 configuration.

The issue was resolved by manually assigning an IP address:

```bash
sudo ifconfig en7 inet 192.168.128.100 netmask 255.255.255.0 up
ssh sunrise@192.168.128.10
```

The interface name `en7` is specific to this environment and may differ on other computers.

### Sensor Explorer — IMX219 MIPI Camera

**Hardware:** Sony IMX219  
**Interface:** MIPI CSI / I2C  
**Resolution:** 1920 × 1080

I connected an IMX219 camera to the RDK X5 and tested it with the official camera API.

The camera was successfully identified:

```text
Found sensor name: imx219-1920x1080-30fps
on mipi rx csi 0, i2c addr 0x10
```

This experiment also helped me understand how `hobot_vio`, native shared libraries, I2C sensor identification, and the MIPI CSI pipeline work together.

### First AI Task — YOLOv5s

I ran the official YOLOv5s object-detection sample using the RDK X5 BPU.

```bash
cd /app/pydev_demo/08_mipi_camera_sample
python3 01_mipi_camera_yolov5s.py
```

The camera and inference pipeline ran continuously at approximately 26–31 FPS.

```text
Frame#195 (30 fps)
Frame#255 (31 fps)
Frame#362 (27 fps)
Frame#421 (29 fps)
```

The sample reported a model/runtime version mismatch warning. The saved run detected a bottle at 0.425 confidence, with the box covering the upper part of the bottle.

Because the board was accessed via SSH without a local display, the application ran without an on-screen preview.

### Stage 1 Evidence

- [Stage 1 source and reproduction steps](https://github.com/j-takurou/rdk-x5-robotics-challenge/tree/challenge/push-retrieve-20261229#stage-1--imx219-and-yolov5s)
- [RDK SSH and successful HTTPS check](https://github.com/j-takurou/rdk-x5-robotics-challenge/blob/challenge/push-retrieve-20261229/docs/evidence/rescue-rover/stage1-rdk-ssh-https.txt)
- [IMX219 camera frame](https://github.com/j-takurou/rdk-x5-robotics-challenge/blob/challenge/push-retrieve-20261229/docs/evidence/rescue-rover/stage1-camera-frame.jpg)
- [Annotated YOLOv5s detection](https://github.com/j-takurou/rdk-x5-robotics-challenge/blob/challenge/push-retrieve-20261229/docs/evidence/rescue-rover/stage1-bottle-detection.jpg) · [Detection and BPU runtime output](https://github.com/j-takurou/rdk-x5-robotics-challenge/blob/challenge/push-retrieve-20261229/docs/evidence/rescue-rover/stage1-ai-evidence.png)
- Pending evidence: RDK Studio flash-completion screenshot and active SSH screenshot.

---

## 3. Stage 2 — Build: Rescue Rover Design

**Status:** Mechanical design and hardware build documented.

### 3.1 Problem and Target Users

Small items often fall into narrow spaces under furniture.

Retrieving them may require moving heavy furniture, kneeling, or reaching into dusty and difficult-to-access areas.

Rescue Rover aims to make retrieval easier for everyday users, particularly people who have difficulty bending or reaching into confined spaces.

**Initial target scenario:** Retrieving a smartphone from under a bed on a relatively flat floor.

Future target objects include small cosmetic items and remote controls, subject to successful grasping tests.

### 3.2 Mechanical Design — Rescue Rover v12

I have prepared a preliminary mechanical design using parametric CAD generation and 3D-printable components.

The current design includes:

- A compact chassis designed for low-clearance access
- A differential-drive mechanism
- Two drive servos
- A front, servo-actuated two-jaw gripper
- A gear-linked mechanism allowing both jaws to move using one servo
- A front-facing camera mount angled approximately 25 degrees downward
- 3D-printable chassis, wheel, gripper, and mounting components

**Actuators:** Feetech STS3215 × 3

- Servo ID 1: Left drive wheel
- Servo ID 2: Right drive wheel
- Servo ID 3: Gripper open/close mechanism

The gripper is inspired by the opposing jaws of a stag beetle.

Rather than lifting the object, the current design aims to hold it from both sides and drag it out of the confined space.

### 3.3 Gripper Design

The v12 CAD design uses a geared two-jaw mechanism.

Preliminary design parameters include:

- Jaw opening angle: 0–25 degrees
- Approximate inner jaw gap: 53–105 mm
- Target object: Smartphone approximately 75 mm wide
- Approximate jaw contact angle for the target object: 19.5 degrees
- Initial software grip-torque limit: 35% of the configured maximum

These are design and simulation parameters, not verified real-world grasping performance.

The current design requires physical tests to confirm gripping force, slip resistance, gear backlash, and clearance from the floor.

### 3.4 Preliminary Design Validation

The v12 package contains:

- STEP and STL mechanical models
- 3MF print-plate layouts
- Assembly and wiring documentation
- Servo-control Python code
- CAD interference and motion-check results
- Mock-bus software test results

The supplied design-validation records indicate that the jaw mechanism was checked across its planned motion range without modeled interference.

Real hardware testing remains necessary before treating the mechanism as validated.

### 3.5 Planned AI and ROS 2 Architecture

The proposed control pipeline is:

```text
IMX219 MIPI Camera
        |
        v
RDK X5 Camera / ISP Pipeline
        |
        v
BPU Object Detection
        |
        v
ROS 2 Perception Node
        |
        v
Target Localization / Decision Logic
        |
        v
ROS 2 Motion Controller
        |
        v
Feetech STS3215 Servo Interface
        |
        +-- Left Drive Motor
        +-- Right Drive Motor
        +-- Gripper
```

**Planned compute allocation:**

- **BPU:** Object detection
- **CPU:** Camera integration, ROS 2 communication, decision logic, and motion control
- **Motor bus interface:** Low-level servo commands and status monitoring

This is the Stage 2 design. The Stage 3 implementation uses the `/phone/track` interface and push retrieval controller described in the final ROS 2 documentation.

### 3.6 Engineering Roadmap

| Milestone | Goal | Status |
|---|---|---|
| 1 | RDK X5 setup and camera bring-up | Tested |
| 2 | YOLOv5s inference pipeline | Live detection documented |
| 3 | Mechanical CAD and gripper design | Prepared |
| 4 | 3D printing and assembly | Prototype assembled |
| 5 | Servo control on real hardware | Demonstrated |
| 6 | ROS 2 perception and control integration | Implemented |
| 7 | Smartphone retrieval demonstration | Demo recorded |

### 3.7 Major Engineering Risks

| Risk | Mitigation |
|---|---|
| Insufficient clearance beneath furniture | Measure the assembled robot height and test with representative furniture gaps |
| Smartphone slipping out of the gripper | Tune torque and jaw shape; evaluate friction pads |
| Poor visibility in dark spaces | Evaluate lighting and camera exposure |
| Robot becoming stuck beneath furniture | Implement manual recovery and motion limits |
| Unsafe actuator behavior or communication loss | Implement watchdog handling, speed limits, and an independent emergency-stop strategy |

The existing mock-bus software tests provide an initial foundation for the motor-control implementation, but safety must be verified with actual hardware.

### 3.8 Stage 2 Deliverables

- [Mechanical design, printable STEP/STL files, assembly and wiring](https://github.com/j-takurou/rdk-x5-robotics-challenge/tree/challenge/push-retrieve-20261229/hardware/v12)
- [Project proposal, BOM, engineering risks and roadmap](https://github.com/j-takurou/rdk-x5-robotics-challenge/blob/challenge/push-retrieve-20261229/docs/rescue_rover_proposal.md)
- [Stage 2 ROS 2 design and calibration](https://github.com/j-takurou/rdk-x5-robotics-challenge/blob/challenge/push-retrieve-20261229/docs/ros2_phone_grasp_ja.md) · [Final ROS 2 interfaces and configured rates](https://github.com/j-takurou/rdk-x5-robotics-challenge/blob/challenge/push-retrieve-20261229/ros2_ws/README.md#final-demo-ros-2-interfaces)

---

## 4. Stage 3 — Launch: Integrated Robot Demonstration

The final demo runs `scripts/push_demo.sh` on the RDK X5. The `go` command runs one recovery. The `loop` command repeats the recovery and handoff sequence. When the rover reaches the phone, it presses the near edge toward the jaws, uses the change in the jaw-region image to check for the phone, closes the jaws, and retreats. The ROS 2 mission uses the same jaw-region comparison to decide when to resume searching after release.

The December 29 physical-test notes record pullback distances of 543 mm and 541 mm in wheel odometry. The operator stopped the third approach. In the second cycle, confirmation relied on odometry and the phone may have been left behind. The closed-loop simulation also exercised grasp, pullback, release and the transition back to search.

The December 28 stationary benchmark used the live IMX219 camera with YOLO11s segmentation (640 × 640) and YOLO26n depth (768 × 768) on the RDK X5 BPU for 40 seconds. ROS subscribers observed 10.0 Hz for grasp-plan outputs and 2.5 Hz for depth search outputs. The benchmark is separate from the final push demo. In the benchmark scene, the depth output did not establish valid floor clearance.

### Known limitations and safety

The operator checks the forward and return paths before sending a goal. The camera-based handoff check can be affected by floor patterns, dim lighting, and occlusion. The published calibration is for the prototype configuration without a rear support wheel, and the jaw positions must be checked on the hardware before enabling motion. To stop, cancel the goal and use `push_demo.sh stop` to disable the motors. If controller communication is lost, cut actuator power.

### Stage 3 Evidence

- [Public demo video](https://youtu.be/Tq1InqSpwPs)
- [Final source and quick start](https://github.com/j-takurou/rdk-x5-robotics-challenge/tree/challenge/push-retrieve-20261229)
- [ROS 2 interfaces, calibration and physical-test notes](https://github.com/j-takurou/rdk-x5-robotics-challenge/blob/challenge/push-retrieve-20261229/ros2_ws/README.md#final-demo-ros-2-interfaces)
- [RDK X5 benchmark and BPU measurements](https://github.com/j-takurou/rdk-x5-robotics-challenge/blob/challenge/push-retrieve-20261229/docs/rescue_rover_benchmark.md)

---

## 5. Source Code and Resources

- [Public GitHub repository](https://github.com/j-takurou/rdk-x5-robotics-challenge)
- [Stage 1 setup and evidence](https://github.com/j-takurou/rdk-x5-robotics-challenge/tree/challenge/push-retrieve-20261229/docs/evidence/rescue-rover)
- [Stage 2 design and CAD](https://github.com/j-takurou/rdk-x5-robotics-challenge/tree/challenge/push-retrieve-20261229/hardware/v12)
- [Stage 3 demo notes and limitations](https://github.com/j-takurou/rdk-x5-robotics-challenge/blob/challenge/push-retrieve-20261229/ros2_ws/README.md#10-押し込み回収探索押し込み把持引き出し)

## 6. Acknowledgments

Thanks to D-Robotics and the Robotics Dream Keeper Challenge community for providing the RDK X5 platform, technical documentation, and example applications.

This project is an ongoing hands-on exploration of how embedded AI can be translated into useful physical robotic systems.

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
