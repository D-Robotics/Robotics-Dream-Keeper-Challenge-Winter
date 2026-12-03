# Reachy Mini on RDK X5

- **Participant:** Ansh Pal (with help from his senior Vishal Bharti, DUG Sagar lead)
- **Stage completed:** 2
- **Repository:** https://github.com/vishal7439/reachy-mini-rdkx5
- **Demo video:** Stage 1 and 2 evidence: https://github.com/vishal7439/reachy-mini-rdkx5#stage-1-evidence (the Stage 3 demo video follows)
- **Community post:** Stage 1 and Stage 2 posts in Ansh Pal's Discord challenge thread; the permalinks will be added to this PR as soon as they are posted
- **License:** Apache-2.0 (code); Reachy Mini design and motion software credited to Pollen Robotics in NOTICE

## Summary

Reachy Mini on RDK X5 is a faithful replica of Pollen Robotics' Reachy Mini desktop robot, rebuilt around a D-Robotics RDK X5. It keeps the original mechanism: a head on a six-servo Stewart-platform neck, a turning body and two antennas. The original's Dynamixel servos are replaced by nine MG90S hobby servos on a PCA9685, with 3D-printed parts and the X5 inside the head.

The robot is a desk companion for students, makers and robotics clubs. It turns its head toward the person in front of it and reacts to hand gestures, both detected on the BPU from an IMX219 camera on the X5's MIPI port. It also holds spoken conversations through a phone standing behind it: online through Gemini Live, and offline with Silero VAD, SenseVoice, Qwen2.5-3B on llama.cpp and a Piper voice, all on the X5's CPU. Spoken commands such as "look left" or "dance" start moves at once.

Stage 2 delivers the proposal, the architecture (Mermaid data-flow and ROS 2 graphs, module table, compute and memory allocation) and the engineering plan (BOM, schedule, top five risks, repository structure).

The build is already running on the bench, ahead of assembly:
- **Servos:** Pollen's own daemon (`reachy_mini` 1.15.1) drives all nine servos through a PCA9685 backend written for this project. `wake_up`, `goto_sleep`, emotions and dances play on the real servos.
- **Voice brain 0.2:** works online (Gemini Live) and fully offline. It has an offline "Hey Reachy" wake word and starts moves from speech.
- **Start at boot:** three systemd services, for the daemon, llama-server and the brain.
- **Android app:** talks to the robot through the X5. Version 0.2 adds an Auto/Online/Offline switch, buttons for every move and an emergency stop.

## Technical Highlights

- **RDK board / image:** RDK X5 4 GB, RDK OS 3.5.0 (Ubuntu 22.04), flashed and managed with RDK Studio
- **AI model and runtime:**
  - BPU: YOLOv8n (640×640) through TROS `dnn_node_example` for Stage 1; TROS `mono2d_body_detection`, `hand_lmk_detection` and `hand_gesture_detection` for the robot.
  - CPU, offline voice: sherpa-onnx 1.13.8 (Silero VAD, SenseVoice int8, Piper) and llama.cpp `llama-server` with Qwen2.5-3B-Instruct Q4_0.
- **Sensors and actuators:** IMX219 camera (MIPI CSI, ROS 2 `mipi_cam` node), MPU6050 module (I2C bus 0; chip reports as MPU-6500 family), PCA9685 (I2C5) with 9 MG90S servos, phone mic and speaker over Wi-Fi; hardware e-stop planned
- **ROS 2 design:** ROS 2 Humble via TROS. Five rclpy nodes (imu, behavior, safety, motion bridge, voice bridge), plus TROS perception and one launch entrypoint
- **BPU evidence and performance:** YOLOv8n on the BPU at 30 FPS live from the 1080p camera, with a 63 ms AI delay and 6–13 ms of BPU inference per frame (Stage 1). Targets for the robot: 25 FPS or more for detection and 150 ms or less from frame to head command
- **Measured offline voice on the X5:**
  - Speech recognition: 3× faster than real time.
  - Language model: 5.0 tokens/s with 8 threads.
  - Reply: first sound 7.1–9.9 s after the question in bench tests, and 15 s in one test through the phone app, before tuning.
- **Wake word:** sherpa-onnx keyword spotter (3.3M parameters) on the CPU. It loads in 6.6 s on the X5, with no false wakes in silence.

## Architecture

The data flow and the ROS 2 node graph are drawn in Mermaid in [docs/architecture.md](https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/docs/architecture.md). The path runs in four steps:
1. **Sensors:** the camera, the IMU, the e-stop and the phone mic.
2. **Perception and AI:** detection and gestures on the BPU, the IMU filter, and the voice brain (Gemini online, the local models offline).
3. **Decision:** reachy_behavior and reachy_safety.
4. **Actuation:** Pollen's daemon, the PCA9685 and 9 servos, and the phone speaker.

## Links and Evidence

- Stage 1 evidence:
  - A, flash and SSH: https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/docs/images/stage1-A-flash-ssh.png
  - B, camera over MIPI: https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/docs/images/stage1-B-camera-mipi.png
  - C, YOLOv8 on the BPU: https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/docs/images/stage1-C-yolov8-bpu.png (node log: https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/docs/images/stage1-C-yolov8-log.png)
- Stage 1 README (setup, commands, dependencies, troubleshooting): https://github.com/vishal7439/reachy-mini-rdkx5#readme
- Proposal: https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/PROPOSAL.md
- Roadmap: https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/ROADMAP.md
- Architecture: https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/docs/architecture.md
- Engineering plan: https://github.com/vishal7439/reachy-mini-rdkx5/blob/main/docs/engineering-plan.md
- Benchmarks: measured values so far are in PROPOSAL.md; `docs/benchmarks.md` follows in Stage 3

## Known Limitations and Safety

**Limitations**
- **Offline replies are slow:** 7–15 s to the first sound today, against a 5 s goal; tuning is next.
- **Not assembled yet:** the electronics and software run on the bench; the printed body comes next.
- **Memory is tight:** the 3B model and the full vision stack together exceed the X5's 3.0 GiB, so the fallback plan is documented (risk 4).

**Safety**
- **Hardware e-stop (planned, button to buy):** it will cut servo power directly, with a GPIO sense line and the PCA9685 OE pin for software stops. Until then, the servo supply is unplugged to stop.
- **App emergency stop (working):** it makes every servo limp at once through the daemon. All moves are then refused until Wake up.
- **Software limits:** joint limits, a 180°/s speed cap, watchdogs, stall and tip-over checks, and temperature limits are documented in the architecture.
- **Secrets:** the Gemini key and the phone token stay on the board in a private `brain.env` and are never committed.

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
