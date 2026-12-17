# POCHAKEN | A small AI companion on RDK X5

- **Participant:** Mayu (naosurobot-crypto)
- **Stage completed:** 3 — Launch, submitted for review
- **Repository:** https://github.com/naosurobot-crypto/rdk-challenge-2026/tree/main/pochaken
- **Demo video:** https://github.com/naosurobot-crypto/rdk-challenge-2026/releases/tag/v1.0.0 (public Release asset, `POCHAKEN_Stage3_v6_JP.mov`, Japanese narration, 4 min 51 sec, 150 MB)
- **Community post:** https://discord.com/channels/1300358874280230994/1566089489791590702/1575118227002892298 (existing participant challenge thread; final announcement to follow; Discord server access required)
- **License:** Apache-2.0 for original POCHAKEN source contributions; third-party materials retain their own terms.

## Summary

POCHAKEN is a small, stationary, dog-inspired companion robot that responds to people through tail movement, expressive eyes and sound. The project began with a first USB-camera vision experiment on the RDK X5 and then a proposed walking quadruped. During development, I revised the mechanical scope to prioritize a working interaction system within the available time and hardware constraints. The resulting prototype combines a handmade soft fabric cover, a stationary Tamiya frame, a servo-driven tail and a round display.

In person mode, a BPU-accelerated YOLOv5s model detects people from a USB camera. ROS 2 nodes coordinate behavior, servo control and facial expressions through serial links to two microcontrollers. A separate owner-recognition mode uses CPU-based OpenCV face matching with locally enrolled features, and can start through systemd without a development computer. Private enrollment data is excluded from the public source package.

The integrated prototype responded with tail movement, facial expressions and sound during development. The published measurements establish model-only throughput and application-level perception output rate; they are not measurements of physical response latency. The public demonstration includes continuous robot footage, hardware details, expression demonstrations and separately recorded benchmark results. Walking, following and validated security recognition remain future work. This project is a learning prototype focused on making perception, control and physical interaction work together.

## Technical Highlights

- **RDK board / image:** RDK X5, RDK OS 3.5.0 Desktop, Ubuntu 22.04, ROS 2 Humble.
- **AI model and runtime:** BPU YOLOv5s (`yolov5s_v2_672x672_bayese_nv12`), 672 × 672 NV12; DNN 1.24.5, HBRT 3.15.55.0. Separate CPU mode uses YuNet and SFace.
- **Sensors and actuators:** One Logitech C270n USB webcam, Arduino UNO R3 with tail servo on D10, M5Stack StopWatch display and speaker, stationary quadruped frame.
- **ROS 2 design:** Person detection or face identity publishes state; behavior nodes generate commands; independent serial bridges drive tail and expression/audio. The two perception modes are alternatives, not concurrent models.
- **Concurrent workloads:** Person-mode BPU inference, CPU ROS 2 behavior, tail control and display/sound run together. The integrated development test recorded WAG/STOP and HAPPY/IDLE transitions.
- **BPU evidence and performance:** Measurements collected December 14, 2026; raw logs linked below.

| Measurement | Result |
|---|---:|
| BPU model-only throughput (200 frames, one thread) | 51.375555 FPS |
| Mean model-only latency | 19.451763 ms |
| Live ROS 2 person-detection output rate | 5.871 Hz (last mean, 651-message window) |
| BPU utilization during person-mode detection | 6–11%, mean 7.2% (35 samples) |

The model-only test used no real input file and reported a runtime/build version mismatch. Board-wide BPU utilization was measured without an idle baseline. The topic rate is a processed-frame proxy, not end-to-end reaction latency.

## Architecture

```mermaid
flowchart LR
 C[USB camera] --> P[YOLOv5s BPU person mode]
 C --> F[YuNet / SFace CPU owner mode]
 P --> B[ROS 2 behavior]
 F --> G[ROS 2 guard behavior]
 B --> S[Tail serial bridge]
 G --> S
 B --> E[Expression control]
 G --> E
 S --> U[Arduino UNO and tail servo]
 E --> M[StopWatch display and sound]
```

Only one perception mode runs at a time. The systemd service starts owner mode. One camera is used, so no multi-sensor fusion is claimed; module timing, freshness thresholds and serial interfaces are documented.

## Links and Evidence

- [Public demo release](https://github.com/naosurobot-crypto/rdk-challenge-2026/releases/tag/v1.0.0) / [download video](https://github.com/naosurobot-crypto/rdk-challenge-2026/releases/download/v1.0.0/POCHAKEN_Stage3_v6_JP.mov)
- [Source repository and README](https://github.com/naosurobot-crypto/rdk-challenge-2026/tree/main/pochaken)
- [Python source](https://github.com/naosurobot-crypto/rdk-challenge-2026/tree/main/pochaken/src) and [microcontroller firmware](https://github.com/naosurobot-crypto/rdk-challenge-2026/tree/main/pochaken/firmware)
- [Quick Start: setup, launch, stop and recovery](https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/pochaken/docs/quick-start.md)
- [Architecture, interfaces, calibration and timing](https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/pochaken/docs/architecture.md)
- [Benchmark table and measurement caveats](https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/pochaken/docs/benchmark.md)
- [Raw model benchmark](https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/pochaken/logs/pochaken_bpu_benchmark.log), [BPU utilization](https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/pochaken/logs/pochaken_bpu_usage.log), [ROS 2 frequency](https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/pochaken/logs/pochaken_person_topic_hz.log)
- [Integrated tail log](https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/pochaken/logs/pochaken_serial.log) and [expression log](https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/pochaken/logs/pochaken_expression.log)
- [Safety, known issues and recovery](https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/pochaken/docs/safety-and-recovery.md)
- [Apache-2.0 license](https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/pochaken/LICENSE) and [third-party notices](https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/pochaken/docs/licenses.md)
- [Community challenge thread](https://discord.com/channels/1300358874280230994/1566089489791590702/1575118227002892298) (final announcement to follow)

## Known Limitations and Safety

This is a supervised stationary prototype, not a commercial toy or safety-rated or security system. Stale perception and command timeouts request stop/idle; both MCUs implement communication watchdogs. Actual worst-case stop latency, repeated cold starts, power headroom, thermal endurance and clean-install reproduction have not been established. The fabric must remain clear of ventilation and moving parts. Follow the documented safe stop and shutdown procedures; isolate actuator power safely if unexpected motion occurs.

Owner recognition is a local CPU experiment with empirical thresholds, not a validated security feature. Real non-owner accuracy and liveness have not been tested. The warning expression in the video is manually demonstrated; it does not establish automatic stranger recognition. The continuous robot footage and separately captured BPU logs are not a synchronized measurement. The standalone startup mechanism is documented; the current video does not independently demonstrate a full cold boot. The demo's 910 × 512 resolution is below the preferred 1080p. Model binaries and private face enrollment features are intentionally excluded.

## Previous stages

- Stage 1: [First vision, setup and camera evidence](https://github.com/naosurobot-crypto/rdk-challenge-2026) / [PR #7](https://github.com/D-Robotics/Robotics-Dream-Keeper-Challenge-Winter/pull/7).
- Stage 2: [Original quadruped proposal](https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/docs/pochaken-proposal.md) / [PR #17](https://github.com/D-Robotics/Robotics-Dream-Keeper-Challenge-Winter/pull/17).
- Stage 2 revised: [Stationary companion design](https://github.com/naosurobot-crypto/rdk-challenge-2026/blob/main/docs/pochaken-stage2-revision.md) / [merged PR #32](https://github.com/D-Robotics/Robotics-Dream-Keeper-Challenge-Winter/pull/32).

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
