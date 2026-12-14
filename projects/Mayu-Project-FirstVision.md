# First Vision on RDK X5

- **Participant:** Mayu (naosurobot-crypto)
- **Stage:** 1 — Ignite, submitted for review
- **Repository:** https://github.com/naosurobot-crypto/rdk-challenge-2026
- **Demo evidence:** https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/usb_camera.png
- **Community post:** https://discord.com/channels/1300358874280230994/1566089489791590702/1569696959873421362 (Discord server access required)
- **License:** No license has been specified for the participant's repository. The demo is an existing RDK sample; consult its original terms.

## Summary

This Stage 1 project explores how to bring up an RDK X5 and run a first on-device computer vision task with a USB webcam. The aim was to establish a working foundation for future robotics experiments: boot the board, connect it to a development computer and the internet, read camera input, and run an observable AI demo.

I flashed RDK OS 3.5.0 Desktop to a microSD card with RDK Studio, booted the board, and connected it to a Mac using Type-C direct and SSH. After connecting the board to Wi-Fi, I confirmed internet access. A USB webcam was recognized and a capture test succeeded. I then ran the existing USB camera YOLO sample on the RDK X5 and observed bounding boxes and bottle labels on two bottles. The linked repository records the commands, screenshots, and troubleshooting notes. The detection program is an existing sample, not a newly trained or custom model.

During setup, image decompression initially failed due to insufficient free space on the Mac. After freeing space and restoring the image, flashing succeeded. A Raspberry Pi camera cable did not fit the RDK connector, so I used a USB webcam. This is an initial vision experiment; a complete robot and an integrated control system are future work.

## Technical Highlights

- **Board / image:** RDK X5, RDK OS 3.5.0 Desktop.
- **AI demo:** Existing `usb_camera_yolov5x.py` sample; bottle detection shown on the board's remote desktop.
- **Sensor:** USB webcam; `/dev/video0` and `/dev/video1` detected.
- **ROS 2:** Not used in this Stage 1 demo.
- **BPU / performance:** Not separately verified or benchmarked.

## Architecture

USB webcam → RDK X5 camera sample and YOLO detection → remote desktop display. The Mac provides RDK Studio and remote access.

## Links and Evidence

- [Flash completion](https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/flash.png)
- [SSH session](https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/ssh.png)
- [Camera and AI output](https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/usb_camera.png)
- [Setup, commands, and troubleshooting](https://github.com/naosurobot-crypto/rdk-challenge-2026)

## Known Limitations and Safety

This is an unmodified sample demonstration, not an integrated moving robot. No actuator was used. BPU acceleration, performance, and broader detection accuracy have not been verified.

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.


## Stage 2 — Pochaken: original four-legged companion design (historical)

Pochaken is a proposed small quadruped companion that aims to detect and follow a person. The long-term vision includes conversation and helpful information. Stage 1 bottle recognition used an existing sample; person detection, ROS 2 integration, leg movement and following remain planned, not demonstrated.

The design proposes USB camera input, person detection on the RDK X5, direction and stop decisions, and servo-driven legs. The leg mechanism, servo count, power, size and safe distance/obstacle sensing are not yet selected or validated. Testing starts with a secured leg and stopping checks.

- [Project proposal and tentative measurable targets](https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/docs/pochaken-proposal.md)
- [System and ROS 2 architecture](https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/docs/pochaken-architecture.md)
- [Body and leg concept](https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/docs/pochaken-body-concept.svg)
- [Roadmap](https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/ROADMAP.md)
- [Parts, risks and engineering plan](https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/docs/pochaken-engineering-plan.md)
- [Stage 2 community post](https://discord.com/channels/1300358874280230994/1566089489791590702/1575118227002892298) (Discord server access required).

## Stage 2 — Pochaken: revised stationary AI companion (December 14, 2026)

The current challenge prototype changes from a walking/following quadruped to a stationary, dog-like AI companion. The original design above is retained as project history. To make the prototype achievable within the available time and mechanical constraints, the revised scope prioritizes perception, interaction, and integrated hardware. Walking and following remain future goals.

- **Perception:** USB camera and RDK X5; BPU-based YOLO person detection in normal mode, or local OpenCV YuNet/SFace face detection and owner matching in a separate owner-recognition mode.
- **Decision and control:** ROS 2 Humble nodes process perception states and send serial commands to Arduino UNO and M5Stack StopWatch.
- **Actuation and interaction:** Servo-driven tail, idle/happy/angry facial expressions, greeting and warning sounds. Uncertain or absent faces request idle; stale commands request stop/idle. The unknown-person classification is not a validated security function.
- **Prototype progress:** Owner interaction, tail movement, display and audio, and computer-independent operation have been demonstrated in development. The four-legged frame is stationary. Repeated cold-start tests, non-owner accuracy, formal safety timing and BPU performance measurements remain to be documented.
- **Startup:** Linux systemd starts the owner-recognition mode without a connected computer. A display initialization issue was addressed during development; repeatability remains to be verified.

The revised design document includes the data-flow and ROS 2 graph, compute allocation, module timing and failure handling, BOM, proposed measurable targets, risks, and roadmap.

- [Revised Stage 2 design and engineering plan](https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/docs/pochaken-stage2-revision.md)
- [Participant repository](https://github.com/naosurobot-crypto/rdk-challenge-2026)
- [Stage 2 community thread](https://discord.com/channels/1300358874280230994/1566089489791590702/1575118227002892298) (Discord access required; revised announcement to follow).

This PR updates the Stage 2 scope only. The Stage 3 public demo, reproducible source package and benchmark evidence will be submitted separately. Private face enrollment data will not be published.
