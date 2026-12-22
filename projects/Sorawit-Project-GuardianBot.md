# GuardianBot

- **Participant** Sorawit Namwongsa
- **Stage completed** 2 (Build)
- **Current submission** Stage 3 Launch stationary perception demo. Both trained YOLO11n modes ran live on the RDK X5 on December 12.
- **Source repository** [GuardianBot](https://github.com/Sorawit-2005/Robotics-Dream-Keeper-Challenge-Winter). [Published Stage 3 revision](https://github.com/Sorawit-2005/Robotics-Dream-Keeper-Challenge-Winter/tree/93c46379297e51b53db2e819082d031a717b5be5).
- **Demo** [Play GuardianBot v4 on GitHub (4:57)](https://github.com/Sorawit-2005/Robotics-Dream-Keeper-Challenge-Winter#stage-3-demo) · [Watch on YouTube](https://youtu.be/ZyoAprtedrg) · [Full HD video and subtitles](https://github.com/Sorawit-2005/Robotics-Dream-Keeper-Challenge-Winter/releases/tag/guardianbot-stage3-v4) · [Earlier 65-second bench recording](https://github.com/Sorawit-2005/Robotics-Dream-Keeper-Challenge-Winter/releases/tag/guardianbot-stage3-bench-20261214). The controller power fix starts at 03:01. The live AI preview starts at 03:26, followed by the driving simulation at 03:45.
- **Community post** [Stage 3 announcement](https://discord.com/channels/1300358874280230994/1569703774304608317/1582095041025937419) · [Stage 2 update](https://discord.com/channels/1300358874280230994/1569703774304608317/1575211015329550439)
- **Source license** Original GuardianBot software is licensed under AGPL-3.0-only. The D-Robotics decoder retains its Apache-2.0 notice.

## Stage 3 evidence checklist

- Public demo — [Play GuardianBot v4 on GitHub (4:57)](https://github.com/Sorawit-2005/Robotics-Dream-Keeper-Challenge-Winter#stage-3-demo) · [Watch on YouTube](https://youtu.be/ZyoAprtedrg) · [Full HD video and subtitles](https://github.com/Sorawit-2005/Robotics-Dream-Keeper-Challenge-Winter/releases/tag/guardianbot-stage3-v4) · [Earlier 65-second bench recording](https://github.com/Sorawit-2005/Robotics-Dream-Keeper-Challenge-Winter/releases/tag/guardianbot-stage3-bench-20261214)
- Source and license — https://github.com/Sorawit-2005/Robotics-Dream-Keeper-Challenge-Winter
- Quick Start — https://github.com/Sorawit-2005/Robotics-Dream-Keeper-Challenge-Winter/blob/93c46379297e51b53db2e819082d031a717b5be5/docs/stage3/QUICK_START.md
- Technical documentation — https://github.com/Sorawit-2005/Robotics-Dream-Keeper-Challenge-Winter/blob/93c46379297e51b53db2e819082d031a717b5be5/docs/stage3/TECHNICAL.md
- Benchmark and evidence — https://github.com/Sorawit-2005/Robotics-Dream-Keeper-Challenge-Winter/blob/93c46379297e51b53db2e819082d031a717b5be5/docs/stage3/BENCHMARK.md
- Community announcement — [Stage 3 Discord post](https://discord.com/channels/1300358874280230994/1569703774304608317/1582095041025937419)

## Summary

GuardianBot is a prototype for supervised indoor inspection. A household member or caregiver can use it to observe areas outside a fixed camera's field of view. The Stage 3 perception demo uses two separately trained YOLO11n models with a Logitech B525 USB webcam and a D-Robotics RDK X5. YOLO11n Face Covering Detection has ten head and face classes. YOLO11n Weapon Detection detects three categories of objects, Handgun, Knife and Rifle, for operator review. Both modes ran live with BPU inference, CPU tracking, HDMI preview and local recording. The software saved a timestamped first-event snapshot per mode and published track metadata through ROS 2.

In the December 11 hardware baseline, the earlier YOLOv8n BPU pipeline processed 482 frames in 65.18 seconds and recorded 150 frames with confirmed tracks. The first confirmed observation was saved as a JPEG and JSON record. A ROS 2 subscriber received a sample from the bench topic. The test used a stationary camera-and-compute setup with drive power disabled. The assembled prototype has two CHIHAI encoder motors on Yahboom ports 2 and 3. I fixed the Yahboom MCU startup issue by changing the power supply. The board powered up with the robot stationary. The [live browser preview](https://github.com/Sorawit-2005/Robotics-Dream-Keeper-Challenge-Winter/tree/93c46379297e51b53db2e819082d031a717b5be5/stages/stage3/perception#rdk-x5-live-browser-preview) now shows face-covering detections from the RDK X5. Motor operation, stopping after command loss, the physical cutoff and floor operation remain unverified.

## Technical highlights

| Evidence | Input and result |
| --- | --- |
| YOLO11n Face Covering Detection checkpoint | On its 325-image test split, mAP50 was 92.2% and mAP50–95 was 68.8% before BPU conversion. |
| YOLO11n Weapon Detection checkpoint | On its 865-image test split, mAP50 was 73.3% and mAP50–95 was 50.6% before BPU conversion. |
| YOLO11n Face Covering Detection live | 462 frames in 65.06 s at 7.10 FPS. BPU p50/p95 was 8.5/10.7 ms and CPU tracking p50/p95 was 0.1/0.9 ms. 125 frames had confirmed tracks. The publisher logged 462 ROS 2 messages. |
| YOLO11n Weapon Detection live | 482 frames in 65.05 s at 7.41 FPS. BPU p50/p95 was 8.4/8.7 ms and CPU tracking p50/p95 was 0.1/0.2 ms. Four frames had confirmed tracks. The publisher logged 482 ROS 2 messages and an independent subscriber verified a confirmed track. |
| YOLO11n BPU artifacts | Both checkpoints were compiled as Bayes-e NV12 640 × 640 models with a separate 40-image calibration set from their respective training splits. Compiler metadata confirmed the target, input type, and six detection outputs. |
| Earlier real-time bench | B525 USB at 640 × 480 MJPEG, with 15 FPS requested. 482 processed frames in 65.18 s, 7.39 pipeline FPS with preview and recording. |
| Accelerator | YOLOv8n NV12 640 × 640, hobot_dnn.pyeasy_dnn, runtime 1.24.5, HBRT 3.15.55. BPU forward p50 8.8 ms and p95 9.2 ms. |
| CPU tracking | Overlap association, p50 0.1 ms and p95 0.8 ms. 150 frames had confirmed tracks, with two visible tracks at peak. |
| ROS 2 | Humble. 482 messages published on /guardianbot/bench/tracks. An independent local subscriber captured one message. |
| Local event | Frame 9, track ID 1. The snapshot and receipt-based Unix timestamp are saved with the run artifacts. |
| Visual SLAM | Separate CPU experiment. TUM playback with Viewer achieved 1,210 / 1,261 valid poses at 8.20 FPS. On December 12, live B525 tracking with provisional TUM3 settings achieved 328 / 644 valid poses at 6.84 FPS, exported both trajectory files and exited 0 after SIGINT. Tracking resets occurred during the run. |

## Architecture and reproducibility

B525 USB → latest-frame capture → selected YOLO11n model → class-aware CPU tracking and preview → local event record and ROS 2 bench telemetry. The ROS bench topic carries no motor commands.

[Perception Quick Start](https://github.com/Sorawit-2005/Robotics-Dream-Keeper-Challenge-Winter/tree/main/stages/stage3/perception) · [Drive and wiring plan](https://github.com/Sorawit-2005/Robotics-Dream-Keeper-Challenge-Winter/blob/main/docs/stage3/DRIVE_AND_ASSEMBLY_TH.md) · [SLAM and calibration procedure](https://github.com/Sorawit-2005/Robotics-Dream-Keeper-Challenge-Winter/blob/main/docs/stage3/ORB_SLAM3_B525.md)

## Known limitations and safety

Drive power was disabled during the original perception benchmark. The later MCU test verified startup only. Motor direction, encoder feedback, stopping after command loss, the physical cutoff and floor driving still require supervised tests. The ORB-SLAM3 experiment used provisional camera parameters and produced a relative-scale map and trajectories. Measurements of room dimensions and navigation are pending. Switching the physical B525 from ORB-SLAM3 to YOLO in an integrated run is also pending.

I give the organizers permission to use this Showcase document for program promotion, judging, and program archives.
