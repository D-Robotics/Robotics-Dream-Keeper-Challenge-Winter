# RDK Edge Guardian — Privacy-First Assistive Vision on RDK X5

- **Participant:** Rshi (`rshiperfect-ux`)
- **Stage completed:** 3 — final deliverables submitted; organizer review pending
- **Repository:** https://github.com/rshiperfect-ux/rdk-x5-stage1-yolo
- **Demo video:** https://raw.githubusercontent.com/rshiperfect-ux/rdk-x5-stage1-yolo/main/media/rdk-edge-guardian-stage3-2026-12-01.mp4
- **Community post:** https://discord.com/channels/1300358874280230994/1503706103752429618/threads/1566848506369548388
- **License:** Apache-2.0

## Summary

RDK Edge Guardian is a local visual assistant for a desk or small workspace. It watches a fixed camera zone and alerts when a configured object remains in view beyond a dwell threshold. The prototype runs on a D-Robotics RDK X5 with a USB UVC camera: YOLOv5s detection uses the BPU while tracking, zone rules, and the ROS 2 viewer run concurrently on the CPU. The demo uses a phone as the test object and keeps camera processing on the board. It is an advisory prototype for a fixed scene, not a certified safety device.

The public repository contains the implementation, a reproducible Quick Start, architecture and interface notes, calibration and recovery guidance, benchmark reports, and eight approved stills. The silent 1080p walkthrough is 3 minutes 21 seconds and includes two continuous real-time AI excerpts of about 41.6 and 34.5 seconds, showing detection, dwell alerts, removal, and re-arming. A separate report documents camera and microphone receipt timing; timestamps are application receipt times, not hardware synchronization. The video and repository are published for review. Organizer acceptance and any award eligibility remain pending.

## Technical Highlights

- **RDK board / image:** RDK X5, RDK OS 3.2.3, Ubuntu 22.04.5, aarch64.
- **AI model and runtime:** YOLOv5s 672×672 NV12 compiled model using D-Robotics DNN Runtime on the BPU.
- **Sensors and actuators:** USB UVC camera; optional microphone scalar level/timing prototype; no motors or physical actuation.
- **ROS 2 design:** ROS 2 Humble graph with camera, detector, tracker/rule, and viewer processes. Compressed image and JSON event topics connect the stages.
- **BPU evidence and performance:** 30-minute fixed-scene run processed 27,014 frames at about 15.0 FPS; measured BPU inference mean 18.965 ms and p95 20.030 ms. Results describe this setup and are not general accuracy guarantees.

## Architecture

`USB camera → ROS 2 camera → BPU detector → CPU tracker and dwell rules → local annotated viewer`

The RDK X5 runs inference and decision logic locally. See the repository's [architecture](https://github.com/rshiperfect-ux/rdk-x5-stage1-yolo/blob/main/ARCHITECTURE.md) and [ROS 2 prototype notes](https://github.com/rshiperfect-ux/rdk-x5-stage1-yolo/blob/main/docs/ros2-prototype.md).

## Links and Evidence

- Stage evidence: [publication manifest](https://github.com/rshiperfect-ux/rdk-x5-stage1-yolo/blob/main/evidence/publication_manifest.json) and [evidence index](https://github.com/rshiperfect-ux/rdk-x5-stage1-yolo/blob/main/evidence/README.md)
- Benchmarks: [measured benchmark and limits](https://github.com/rshiperfect-ux/rdk-x5-stage1-yolo/blob/main/docs/benchmark.md)
- Sensor timing: [receipt timing report](https://github.com/rshiperfect-ux/rdk-x5-stage1-yolo/blob/main/docs/sensor-timing-2026-11-30.md)
- Setup and recovery: [Quick Start](https://github.com/rshiperfect-ux/rdk-x5-stage1-yolo/blob/main/docs/quick-start.md), [USB recovery](https://github.com/rshiperfect-ux/rdk-x5-stage1-yolo/blob/main/docs/usb-recovery-2026-11-30.md), and [known limitations](https://github.com/rshiperfect-ux/rdk-x5-stage1-yolo/blob/main/docs/implementation-status.md)

## Known Limitations and Safety

The measured trials use a fixed camera angle, phone, and indoor lighting. Brief appearances below the configured dwell period do not alert; short detector gaps are handled by the tracker. Sensor timing records application receipt time and does not claim hardware synchronization or acoustic classification. Camera frames are processed locally by default. The system has no motors, does not identify people, and is not certified for safety-critical use.

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
