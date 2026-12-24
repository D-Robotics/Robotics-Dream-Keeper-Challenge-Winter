# Elf-101: a Christmas hamper packing helper on RDK X5

- **Participant:** Jonathan Darko Adoo ([@adoodevv](https://github.com/adoodevv))
- **Track:** Fun Robotics
- **Stage completed:** 3
- **Repository:** https://github.com/adoodevv/elf101
- **Demo video:** https://youtu.be/13fqi3oU7iI
- **Community post:** [final announcement](https://discord.com/channels/1300358874280230994/1572201776180887602/1585655553651245136), [project thread](https://discord.com/channels/1300358874280230994/1572201776180887602)
- **License:** MIT

[![Watch the Elf-101 video](https://github.com/adoodevv/elf101/raw/main/docs/images/video_thumbnail.jpg)](https://youtu.be/13fqi3oU7iI)

## Summary

Elf-101 turns a low-cost SO-101 robot arm into a Christmas hamper packing helper, with the RDK X5 as its only computer. Tip small gifts into the tray: wrapped Milo cubes, and 3D-printed cats and Christmas trees. Elf-101 finds each one, picks it up and packs it into the hamper that still needs it, until all three hampers match the recipe (1 sweet, 1 cat, 1 tree each). It stops when a hand reaches in.

Most detection demos end at boxes on a screen. Here every detection has to end in a correct placement on a real table that people share with the robot. Two models run on the BPU at once: a YOLO11n trained on the actual items and hands, and D-Robotics' hand model. The arm moves only while both report a clear workspace.

One camera is enough, without a depth sensor. The arm calibrates itself by setting a cube down and looking at where it landed. In its final run it packed 9 of 9 items in 2 minutes, and across that day 56 of 58 picks succeeded (97 %). It stopped each of the 3 times a hand reached in.

I teach robotics at Mikrobot Academy, and Elf-101 is meant to be rebuilt by a school: an open-source arm, one board, and no cloud or GPU laptop needed to run it.

## Technical Highlights

- **RDK board / image:** RDK X5 4 GB (sponsored by D-Robotics), RDK OS 3.5.0, TogetheROS Humble
- **AI models and runtime:** our YOLO11n (sweet, cat, tree, hand), compiled with the RDK Model Zoo toolchain and run by `dnn_node_example`; D-Robotics' `mono2d_body_detection` for hands. Both on the BPU.
- **Sensors and actuators:** RDK X5 camera module (MIPI CSI) above the tray; SO-101 arm with the ElRobot parallel gripper, driven through LeRobot
- **ROS 2 design:** `mipi_cam`, `dnn_node_example` and `mono2d_body_detection` from D-Robotics, plus our `elf_node` for the ledger, planner, motion gate and arm
- **BPU evidence and performance:** both models at 30 FPS together, with the BPU 29 % busy; each alone, CPU and temperature are in the [benchmarks](https://github.com/adoodevv/elf101/blob/main/docs/BENCHMARKS.md)
- **Picking toys that lie any way round:** the toy's outline inside its box shows its direction, and the jaws turn to close across it
- **Self-calibration:** the arm measures its own camera map, wrist zero and jaw offset

## Architecture

```mermaid
flowchart LR
  cam["RDK camera (MIPI)"] --> item["Item YOLO11n (BPU)"]
  cam --> body["D-Robotics hand model (BPU)"]
  item --> plan["Packing planner + hamper ledger"]
  item -- hand? --> gate["Motion gate"]
  body -- hand? --> gate
  plan --> arm["SO-101 arm"]
  gate --> arm
  arm -- "held or empty?" --> plan
```

Details: [architecture, interfaces and timing](https://github.com/adoodevv/elf101/blob/main/docs/ARCHITECTURE.md).

## Links and Evidence

- [Quick start, stop and recovery](https://github.com/adoodevv/elf101/blob/main/README.md)
- [Benchmarks and the pick test](https://github.com/adoodevv/elf101/blob/main/docs/BENCHMARKS.md)
- [Setup and calibration](https://github.com/adoodevv/elf101/blob/main/docs/ARM_SETUP.md)
- [Model and how it was compiled](https://github.com/adoodevv/elf101/blob/main/models/README.md)
- [Proposal](https://github.com/adoodevv/elf101/blob/main/docs/PROPOSAL.md) and [engineering plan](https://github.com/adoodevv/elf101/blob/main/docs/ENGINEERING_PLAN.md) from Stage 2

## Stage 1 evidence (Dec 15)

The board arrived on Dec 14 and was brought up the next day.

| Check | Result | Evidence |
|---|---|---|
| Flash | RDK OS 3.5.0 (Ubuntu 22.04, TogetheROS Humble) on microSD, desktop image | [OS version](https://github.com/adoodevv/elf101/blob/main/docs/evidence/stage1_os_version.jpg) |
| Network + SSH | Wi-Fi, SSH from a laptop; system updated, 2 GB swap added | [SSH](https://github.com/adoodevv/elf101/blob/main/docs/evidence/stage1_ssh.png) |
| Camera | RDK X5 camera module on MIPI, 960×544 NV12 at 30 FPS, viewed in the TogetheROS web display | [Camera](https://github.com/adoodevv/elf101/blob/main/docs/evidence/stage1_camera.png) |
| YOLO on the BPU | Stock YOLO11m from the RDK Model Zoo via `dnn_node_example`, live on the camera at 30 FPS | [Detections](https://github.com/adoodevv/elf101/blob/main/docs/evidence/stage1_yolo_bpu.png), [node log](https://github.com/adoodevv/elf101/blob/main/docs/evidence/stage1_yolo_log.txt) |
| BPU timing (Dec 18, with heatsink + fan) | YOLO11m via `hrt_model_exec perf`: **40.4 ms average, 24.7 FPS** on 1 thread; **31.3 FPS** on 2 threads; board at 47.6 °C | [perf output](https://github.com/adoodevv/elf101/blob/main/docs/evidence/stage1_hrt_perf.txt), [node log](https://github.com/adoodevv/elf101/blob/main/docs/evidence/stage1_yolo_log.txt) |

**Finding: measure the BPU with nothing else on it.** On Dec 15 the live YOLO node's inference time jumped from about 50 ms to about 190 ms, and a `hrt_model_exec perf` run gave 97.7 ms. I first blamed heat: with no heatsink or fan the board read 91.4 °C. Re-testing on Dec 18 with a heatsink and fan showed the real cause. The slow stretches began and ended exactly when the perf test started and stopped in a second terminal, because the two programs were sharing the BPU. Cooling brought the board from 91.4 °C down to 47–53 °C under load. With the YOLO node stopped, the same model measures 40.4 ms per frame. Elf-101 runs two models on the BPU on purpose, so the benchmarks report each model alone and both together. Elf-101 itself uses the much smaller YOLO11n.

## Known Limitations and Safety

- **The emergency stop is pulling out the arm's power adapter.** The stop button planned in Stage 2 was not built. The arm drops when power is cut, so hands stay from under it.
- The hand pause is an aid on a small, slow arm, not a certified safety system. Stale or missing data from either model also stops the arm.
- Items may touch but not lie on top of each other, and those against a tray wall may need a nudge.
- Moving the camera, tray or arm means calibrating again.
- The board needs a heatsink and fan: without them it reached 91.4 °C under YOLO load.

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
