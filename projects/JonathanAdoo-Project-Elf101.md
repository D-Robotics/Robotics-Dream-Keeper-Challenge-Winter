# Elf-101: a Christmas hamper packing helper on RDK X5

- **Participant:** Jonathan Darko Adoo (@adoodevv), Accra, Ghana
- **Track:** Fun Robotics
- **Stage completed:** 1 (Ignite) and 2 (Build); Stage 3 (Launch) in progress
- **Repository:** https://github.com/adoodevv/elf101
- **Demo video:** comes with Stage 3. Stage 1 evidence is linked below.
- **Community post:** https://discord.com/channels/1300358874280230994/1572201776180887602
- **License:** MIT

## Summary

Elf-101 turns a low-cost SO-101 robot arm into a Christmas hamper packing helper, with the RDK X5 as its only computer. Volunteers pour small donated items into a tray: wrapped sweets, small biscuit packs and a 3D-printed toy cat. Elf-101 recognises each item, packs it into the hamper that still needs it, and keeps a live count so every hamper matches the recipe (3 hampers × 3 sweets, 2 biscuits, 1 toy). It pauses whenever a hand enters its workspace, so people can keep working beside it.

Most detection demos stop at boxes on a screen. Here every detection has to end in a correct, physical placement, and the robot shares the table with people. Two models run on the BPU at once: a YOLO item detector fine-tuned on the actual items, and D-Robotics' hand detector, which gates every arm command.

The project is also meant for classrooms: I teach robotics at Mikrobot Academy in Ghana, and Elf-101 is built so a school could rebuild it with an open-source arm and a single board, with no cloud or GPU laptop.

Targets set before building: item detection at least 15 FPS on the BPU with both models running, at least 90 % of items found and named on test images, at least 80 % successful picks over 20 trials, the arm holding still within 300 ms of a hand entering, and the stop button acting within 200 ms.

## Stage 1 evidence (Dec 15)

The board arrived on Dec 14 and was brought up the next day.

| Check | Result | Evidence |
|---|---|---|
| Flash | RDK OS 3.5.0 (Ubuntu 22.04, TogetheROS Humble) on microSD, desktop image | [OS version](https://github.com/adoodevv/elf101/blob/main/docs/evidence/stage1_os_version.jpg) |
| Network + SSH | Wi-Fi, SSH from a laptop; system updated, 2 GB swap added | [SSH](https://github.com/adoodevv/elf101/blob/main/docs/evidence/stage1_ssh.png) |
| Camera | RDK X5 camera module on MIPI, 960×544 NV12 at 30 FPS, viewed in the TogetheROS web display | [Camera](https://github.com/adoodevv/elf101/blob/main/docs/evidence/stage1_camera.png) |
| YOLO on the BPU | Stock YOLO11m from the RDK Model Zoo via `dnn_node_example`, live on the camera at 30 FPS | [Detections](https://github.com/adoodevv/elf101/blob/main/docs/evidence/stage1_yolo_bpu.png), [node log](https://github.com/adoodevv/elf101/blob/main/docs/evidence/stage1_yolo_log.txt) |
| BPU timing (Dec 18, with heatsink + fan) | YOLO11m via `hrt_model_exec perf`: **40.4 ms average, 24.7 FPS** on 1 thread; **31.3 FPS** on 2 threads; board at 47.6 °C | [perf output](https://github.com/adoodevv/elf101/blob/main/docs/evidence/stage1_hrt_perf.txt), [node log](https://github.com/adoodevv/elf101/blob/main/docs/evidence/stage1_yolo_log.txt) |

**Finding: measure the BPU with nothing else on it.** On Dec 15 the live YOLO node's inference time jumped from about 50 ms to about 190 ms, and a `hrt_model_exec perf` run gave 97.7 ms. I first blamed heat: with no heatsink or fan the board read 91.4 °C. Re-testing on Dec 18 with a heatsink and fan showed the real cause. The slow stretches began and ended exactly when the perf test started and stopped in a second terminal, because the two programs were sharing the BPU. Cooling brought the board from 91.4 °C down to 47–53 °C under load. With the YOLO node stopped, the same model measures 40.4 ms per frame. Elf-101 runs two models on the BPU on purpose, so Stage 3 will report each model alone and both together. Elf-101 itself uses the much smaller YOLO11n.

## Technical Highlights

- **RDK board / image:** RDK X5 4 GB (sponsored by D-Robotics), RDK OS 3.5.0
- **AI models and runtime:** YOLO11n fine-tuned on the hamper items, compiled for the BPU with the RDK Model Zoo toolchain; D-Robotics' `mono2d_body_detection` model for hands. Both run on the BPU at the same time.
- **Sensors and actuators:** RDK X5 camera module (MIPI CSI) above a fixed-height table; SO-101 arm with the ElRobot parallel gripper, Feetech STS3215 servos over USB serial, driven through LeRobot's `SO101Follower`; GPIO stop button
- **ROS 2 design:** four nodes: `mipi_cam`, `dnn_node_example` (items) and `mono2d_body_detection` (hands) from D-Robotics, plus `elf_node` (Python) for the hamper ledger, packing planner, motion gate and arm
- **Locating items without depth:** the table height is fixed, so a pixel-to-table homography, calibrated with the arm's own fingertips, turns each detection into an arm target; top-down inverse kinematics from the SO-101 model
- **Safety:** the motion gate is checked before every servo command; a hand in view, or hand data older than 200 ms, holds the arm in place. The stop button aborts the move and latches until reset.

## Architecture

```mermaid
flowchart LR
  cam["RDK camera (MIPI)"] --> det["Item YOLO11n (BPU)"]
  cam --> hand["Hand detector (BPU)"]
  det --> plan["Packing planner + hamper ledger"]
  hand --> gate["Motion gate"]
  estop["GPIO stop button"] --> gate
  plan --> arm["SO-101 arm (LeRobot)"]
  gate --> arm
  plan --> status["Live hamper counts"]
```

## Links and Evidence

- Proposal: https://github.com/adoodevv/elf101/blob/main/docs/PROPOSAL.md
- Engineering plan (BOM, risks): https://github.com/adoodevv/elf101/blob/main/docs/ENGINEERING_PLAN.md
- Arm, camera and packing loop runbook: https://github.com/adoodevv/elf101/blob/main/docs/ARM_SETUP.md
- Roadmap: https://github.com/adoodevv/elf101/blob/main/ROADMAP.md
- Stage 1 evidence: https://github.com/adoodevv/elf101/tree/main/docs/evidence
- Benchmarks and 20-pick evaluation: Stage 3

## Known Limitations and Safety

- The board arrived on Dec 14, so Stage 1 follows Stage 2; D-Robotics extended the deadline to Dec 23.
- Run the board with a heatsink and fan: without them it reached 91.4 °C under YOLO load.
- Items are kept small and grippable for the parallel gripper's 54 mm opening; a fixed table height is assumed.
- The stop button is read in software and stops the arm at its next 20 ms control step; a switch in the servo power line is the hardware backup.

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
