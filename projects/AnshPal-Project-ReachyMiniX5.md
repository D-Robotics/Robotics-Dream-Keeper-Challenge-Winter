# Reachy Mini on RDK X5

- **Participant:** Ansh Pal, team leader
- **Team:** Arya, Anjali, Utkarsh, Ujjwal, Shourya and Jaiditya, with help from their senior Vishal Bharti (DUG Sagar lead)
- **Stage completed:** 3
- **Repository:** https://github.com/vishal7439/reachy-mini-rdkx5
- **Demo video:** https://youtu.be/t9axYd2k184 (6:13, 1080p)
- **Community post:** thread "RDK CHALLENGE 2026 WINTER-12/11/2026- Ansh" in the challenge channel of the D-Robotics Discord (https://discord.gg/7wX9XkNKXv)
- **License:** Apache-2.0 (code), CC BY-NC-SA 4.0 (printed parts); Reachy Mini design and motion software credited to Pollen Robotics in NOTICE

## Summary

Reachy Mini on RDK X5 is a replica of Pollen Robotics' Reachy Mini desktop robot, rebuilt around a D-Robotics RDK X5 that sits inside its head. It is a desk companion for students, makers and robotics clubs who want a friendly robot that they can rebuild and study.

It keeps the original mechanism: a six-servo Stewart-platform neck, a turning body and two antennas. The original's Dynamixel servos are replaced by nine MG90S hobby servos on a PCA9685, with 3D-printed parts. A servo backend written for this project lets Pollen's own motion software drive them.

Two workloads run on the X5 at the same time. YOLOv8n finds people on the BPU at 30 FPS, and ROS 2 nodes turn the head towards the nearest person, using the camera's timestamps, the IMU and the robot's own movement. Meanwhile a voice brain holds a conversation. It hears and speaks on the X5's CPU; Groq writes the replies online, and Qwen2.5-3B on the X5 takes over offline. All nine servos move while you talk, while the robot thinks and while it answers.

The robot is assembled and works from end to end. In the benchmark, detection stayed at 30.4 FPS during a conversation, with 36 % of the CPU and 11 % of the BPU in use. A hardware e-stop cuts servo power, and the phone app has an emergency stop. The repository holds the code, print files, a Quick Start, technical documentation and automatic tests.

## Technical Highlights

- **RDK board / image:** RDK X5 4 GB, RDK OS 3.5.0 (Ubuntu 22.04), TROS Humble
- **AI model and runtime:**
  - BPU: YOLOv8n (640×640, NV12) through TROS `dnn_node_example`.
  - CPU: Silero VAD, SenseVoice int8 and a Piper voice on sherpa-onnx 1.13.8; Qwen2.5-3B-Instruct Q4_0 on llama.cpp for offline replies.
  - Off-board, only when online: Groq `openai/gpt-oss-20b` receives text and returns text. The voice never leaves the home network.
- **Sensors and actuators:** IMX219 camera (MIPI CSI), MPU-6500-family IMU in the head (I2C), nine MG90S servos on a PCA9685 (I2C), phone mic and speaker over Wi-Fi, hardware e-stop button in the servo supply
- **ROS 2 design:** TROS camera, detection and web-view nodes plus four rclpy nodes (`person_tracker`, `imu_node`, `reachy_bridge`, `brain_bridge`), started by one launch file. Standard message types only.
- **Sensor fusion:** every detection carries its frame's capture time. The tracker skips frames taken while the IMU sees the head turning fast, looks up where the head pointed at that moment, and takes the robot's own nods and speech sway into account.
- **BPU evidence and performance** (on the robot; vision on 11 December 2026, reply times on 23 December):

| Test | Result |
|---|---|
| YOLOv8n alone on the BPU (`hrt_model_exec perf`) | 7.1 ms, 140 FPS with 1 thread; 266 FPS with 2 threads |
| Camera + YOLOv8n + head tracking | 30.5 FPS (the camera's rate); BPU inference 6 ms; frame to result 48 ms (median) |
| The same, during a voice conversation | 30.4 FPS; BPU inference 7 ms; CPU 36 % of 8 cores; BPU load 11 % |
| Online reply, from the last word to the robot's first sound | 2.0 s (median of 12 replies, 1.5 to 3.2 s) |
| Offline reply, with the language model on the X5 | 7.9 s (median of 4 replies, 5.7 to 10.0 s) |

## Architecture

```mermaid
flowchart LR
    CAM["IMX219 camera"] --> YOLO["YOLOv8n<br/>on the BPU, 30 FPS"]
    YOLO --> TRK["person tracker<br/>ROS 2"]
    IMU["IMU in the head"] --> TRK
    TRK -->|"where to look"| DAEMON["Pollen's daemon<br/>Stewart kinematics, 50 Hz"]
    PHONE["Phone<br/>mic and speaker"] <--> BRAIN["voice brain<br/>hears, answers, speaks, moves"]
    BRAIN <-->|"text"| LLM["Groq, or Qwen2.5-3B<br/>on the X5"]
    BRAIN -->|"nods, sway, emotions, dances"| DAEMON
    DAEMON --> PCA["PCA9685"] --> SERVOS["9 × MG90S"]
    BUTTON["red e-stop button"] -.->|"cuts the 5 V"| SERVOS
```

Pollen's daemon is the only program that drives the servos. ROS 2 tells it where the head should look, and the voice brain adds expressions and moves on top. The full diagrams, topics, ports and messages are in the [technical guide](https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/docs/technical-guide.md).

## Links and Evidence

- **Stage 1**
  - A, flash and SSH: https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/docs/images/stage1-A-flash-ssh.png (terminal log: https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/docs/evidence/stage1-A-terminal.txt)
  - B, camera over MIPI: https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/docs/images/stage1-B-camera-mipi.png
  - C, YOLOv8 on the BPU: https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/docs/images/stage1-C-yolov8-bpu.png (node log: https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/docs/images/stage1-C-yolov8-log.png)
  - Setup, commands, dependencies, troubleshooting: https://github.com/vishal7439/reachy-mini-rdkx5#readme
- **Stage 2**
  - Proposal, with results against its targets: https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/PROPOSAL.md
  - Architecture plan: https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/docs/architecture.md
  - Engineering plan: https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/docs/engineering-plan.md
  - Roadmap: https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/ROADMAP.md
- **Stage 3**
  - Demo video: https://youtu.be/t9axYd2k184 (the robot and its parts, moves and emotions, a conversation, the emergency stop)
  - Quick Start (clone, build, launch, stop, recover): https://github.com/vishal7439/reachy-mini-rdkx5#quick-start
  - BPU acceleration: https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/docs/benchmark.md (benchmark table and BPU-path proof; raw output: https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/docs/evidence/benchmark-2026-12-11.txt; live YOLOv8 view at 30 FPS, from Stage 1: https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/docs/images/stage1-C-yolov8-bpu.png)
  - Reply times, online and offline: https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/docs/evidence/reply-times-2026-12-23.txt
  - Technical guide (architecture, interfaces, calibration, safety, known issues, recovery): https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/docs/technical-guide.md
  - Print files and assembly: https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/hardware/README.md

## Known Limitations and Safety

**Safety**
- **Hardware e-stop:** a button in the servo supply's + lead makes every servo limp at once, whatever the software does.
- **Emergency stop in the app:** every servo goes limp, and nothing moves again until someone presses Wake up, even if a program restarts.
- **Limits:** joint limits, a 180°/s servo speed limit, and 60°/s while tracking. The servos start limp.
- **Faults:** when the servo board stops answering, the motors go off and the app says why.
- **Secrets:** the Groq key and the phone token stay on the board and are never committed.

**Limitations**
- **Offline replies are slow:** 7.9 s (median) to the first sound, against a goal of 5 s.
- **Memory is tight:** with everything loaded, part of the offline language model sits in swap.
- **Groq's free plan** limits the number of replies; the offline model covers the rest.
- **Gestures from the Stage 2 plan were not built.** The robot follows people, not faces.
- The software cannot see the hardware e-stop button; the technical guide gives the safe order for releasing it.

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
