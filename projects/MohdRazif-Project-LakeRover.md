# LakeRover — AI Lake Sampling Rover on RDK X5

- **Participant:** Mohd Razif (Cikgu Siber, EDUCOGATOR)
- **Stage completed:** 3 (see Known Limitations for what is not yet tested)
- **Repository:** <https://github.com/educogator/lakerover-rdk>
- **Demo video:** <https://linktr.ee/educogator> (open "LakeRover Full Video - Stage 3"), or directly on YouTube: <https://youtu.be/9szG0v0c6Po>
- **Community post:** <https://discord.com/channels/1300358874280230994/1566252507787698276/1582426477255991388>
- **License:** MIT

## Summary

Freshwater pollution threatens Malaysian lakes and reservoirs, yet location-specific data is scarce: most studies report a few fixed stations. LakeRover is a water-sampling rover, designed for autonomous operation and aligned with SDG 6 (Clean Water) and SDG 14 (Life Below Water). The RDK X5 is its brain: the RDK Stereo Camera and BPU-accelerated models give obstacle awareness and floating-debris detection, and ROS 2 links perception and mission logic to a Pico 2 controller that owns the motors and every failsafe. Each station yields a geotagged sample, so laboratory results come with a map.

Stage 1: RDKOS 3.5.0 on the X5, both stereo sensors detected over MIPI CSI, StereoNet at about 16 FPS on the BPU and live YOLO detection. Stage 2: proposal, architecture, engineering plan, roadmap, UART protocol and a 3D-modelled prototype with a motorised 1 m sampling tube and pump.

Stage 3: I wrote the Pico 2 firmware (latched failsafe state machine), the X5 ROS 2 packages, a protocol spec, safety documentation and 41 passing unit tests against a simulated Pico, and assembled the rover. On real hardware I verified StereoNet depth and YOLOv2 detection running together on the BPU with the live stereo camera (10.0 FPS each), the Pico-to-X5 UART link, the ROS 2 bridge, the emergency stop circuit, battery voltage sensing, temperature and humidity sensors and the RC input. These are indoor bench tests: the rover has not been on the water yet.

## Photos

| **Whole boat with the live AI view on the screen** | **Whole boat, side** |
|---|---|
| ![Whole boat with the live AI view on the screen](https://raw.githubusercontent.com/educogator/lakerover-rdk/main/docs/photos/08_whole_boat_with_live_ai.jpg) | ![Whole boat, side](https://raw.githubusercontent.com/educogator/lakerover-rdk/main/docs/photos/02_whole_boat_side.jpg) |
| **RDK Stereo Camera mounted in the cabin wall** | **RDK X5 mounting** |
| ![RDK Stereo Camera mounted in the cabin wall](https://raw.githubusercontent.com/educogator/lakerover-rdk/main/docs/photos/09_stereo_camera_mounted_in_cabin.jpg) | ![RDK X5 mounting](https://raw.githubusercontent.com/educogator/lakerover-rdk/main/docs/photos/04_rdk_x5_and_stereo_camera_mount.jpg) |
| **Thrusters and water intake head** | **Pico 2 W on the Cytron Robo Pico** |
| ![Thrusters and water intake head](https://raw.githubusercontent.com/educogator/lakerover-rdk/main/docs/photos/11_thrusters_and_water_intake.jpg) | ![Pico 2 W on the Cytron Robo Pico](https://raw.githubusercontent.com/educogator/lakerover-rdk/main/docs/photos/10_pico_2w_and_robo_pico.jpg) |
| **Electronics cabin (earlier stage)** | **Emergency stop** |
| ![Electronics cabin (earlier stage)](https://raw.githubusercontent.com/educogator/lakerover-rdk/main/docs/photos/03_electronics_cabin_rdk_x5.jpg) | ![Emergency stop](https://raw.githubusercontent.com/educogator/lakerover-rdk/main/docs/photos/07_emergency_stop.jpg) |

## Technical Highlights

- **RDK board / image:** RDK X5 8GB, RDKOS 3.5.0 Desktop (Ubuntu 22.04, Linux 6.1.83 aarch64), TogetheROS.Bot Humble
- **AI model and runtime:** StereoNet (`hobot_stereonet`, `DStereoV2.0.bin`, 640×352 NV12) on the BPU with the live MIPI stereo camera; YOLOv2 via `dnn_node_example`, both running at the same time in Stage 3
- **Sensors and actuators:** RDK Stereo Camera (dual SC230AI) on both MIPI CSI ports, detected over I2C. The rover adds two thrusters, a sampling pump, a flow sensor, a pH probe, a GPS module and a tube reel motor, most of them driven through a Raspberry Pi Pico 2. These are not yet hardware-tested as a system.
- **ROS 2 design:** Stage 1 used the official `mipi_cam` → `hobot_stereonet` / `dnn_node_example` → `websocket` pipeline. Stage 3 adds `lakerover_bridge` (UART bridge to the Pico, verified on hardware), `lakerover_perception`, `lakerover_mission` (GPS and waypoints) and `lakerover_bringup`.
- **Compute allocation:** the RDK X5 runs perception and mission logic; the Pico 2 runs real-time control and owns every failsafe, over a documented UART protocol (115200 8N1, NMEA-style lines with checksum).
- **BPU evidence and performance:** measured with `bench_node` in two 60 s runs with the live camera, both models running at the same time:

| Workload | Model / input | FPS | Notes |
|---|---|---|---|
| Stereo depth | StereoNet, 640×352 | 10.0 | BPU 91 to 100% with both models running |
| Object detection | YOLOv2 | 10.0 | Detected a person with confidence up to 0.92 |

Stage 1 baseline (StereoNet alone): 15.98 FPS, BPU 100%, SoC 64.5 °C. Logs: <https://github.com/educogator/lakerover-rdk/blob/main/docs/evidence/2026-12-24/README.md>

## Architecture

The prototype splits the work between two processors. The RDK X5 handles vision and mission logic. A Raspberry Pi Pico 2 on a Cytron Robo Pico handles motors, the pump and the failsafes (lost RC link, lost RDK X5 link, emergency stop, low battery, pump no-flow), connected to the RDK X5 over UART. Power comes from a 12.8V 24Ah LiFePO4 battery, with fuses per circuit and a small solar panel as a proof of concept.

```mermaid
flowchart LR
  CAM[Stereo camera] --> PERC[lakerover_perception<br/>StereoNet on BPU]
  PERC --> MIS[lakerover_mission<br/>GPS and waypoints]
  MIS --> BR[lakerover_bridge]
  BR <-->|UART, NMEA-style protocol| PICO[Pico 2 W<br/>safety state machine]
  PICO --> THR[Thrusters]
```

An ArduPilot-based design with MAVLink, 4G and LoRa telemetry and isolated water-quality probes is a future extension, described in the full architecture document.

## Links and Evidence

- Rover photos: <https://github.com/educogator/lakerover-rdk/tree/main/docs/photos>
- Stage 3 hardware evidence (screenshots and raw logs): <https://github.com/educogator/lakerover-rdk/blob/main/docs/evidence/README.md>
- Stage 3 deliverables:
  - Architecture: <https://github.com/educogator/lakerover-rdk/blob/main/docs/ARCHITECTURE.md>
  - Pico–X5 protocol: <https://github.com/educogator/lakerover-rdk/blob/main/docs/PICO_X5_PROTOCOL.md>
  - Quick Start: <https://github.com/educogator/lakerover-rdk/blob/main/docs/QUICKSTART.md>
  - Safety and emergency stop: <https://github.com/educogator/lakerover-rdk/blob/main/docs/SAFETY.md>
  - Source code: `firmware/`, `src/`, `tests/` in the repository
- Stage 2 deliverables:
  - Roadmap: <https://github.com/educogator/lakerover-rdk/blob/main/ROADMAP.md>
  - Proposal: <https://github.com/educogator/lakerover-rdk/blob/main/docs/stage2/PROPOSAL.md>
  - Architecture: <https://github.com/educogator/lakerover-rdk/blob/main/docs/stage2/ARCHITECTURE.md>
  - Full architecture (future extension): <https://github.com/educogator/lakerover-rdk/blob/main/docs/stage2/ARCHITECTURE_FULL.md>
  - Engineering plan: <https://github.com/educogator/lakerover-rdk/blob/main/docs/stage2/ENGINEERING_PLAN.md>
  - 3D design: <https://github.com/educogator/lakerover-rdk/blob/main/docs/stage2/DESIGN_3D.md>
  - UART protocol: <https://github.com/educogator/lakerover-rdk/blob/main/docs/PROTOCOL.md>
- Stage 1 evidence:
  - Flash: <https://github.com/educogator/lakerover-rdk/blob/main/docs/stage1/01-flash-success.png>
  - SSH session: <https://github.com/educogator/lakerover-rdk/blob/main/docs/stage1/02-ssh-session.png>
  - Stereo camera I2C check: <https://github.com/educogator/lakerover-rdk/blob/main/docs/stage1/03-camera-i2c.png>
  - Stereo depth (MIPI CSI, BPU): <https://github.com/educogator/lakerover-rdk/blob/main/docs/stage1/04-stereo-depth.png>
  - YOLO object detection: <https://github.com/educogator/lakerover-rdk/blob/main/docs/stage1/05-yolo-web.png>
- Benchmarks: Stage 3 table above and in the [24 Dec evidence](https://github.com/educogator/lakerover-rdk/blob/main/docs/evidence/2026-12-24/README.md); Stage 1 baseline table in the [README](https://github.com/educogator/lakerover-rdk#stage-1--ignite)
- Documentation: setup, commands, dependencies and troubleshooting in the [README](https://github.com/educogator/lakerover-rdk)

## Known Limitations and Safety

- StereoNet runs at about 10 FPS in Stage 3, lower than the Stage 1 baseline. The cause is not yet investigated.
- Camera depth is not calibrated: absolute distances look too small, so only relative near/far ordering is claimed.
- Bench-tested: emergency stop (both relays drop out, and the Pico reads a press or a broken wire as a stop), battery voltage sensing, temperature and humidity sensors, RC input.
- Not yet tested as a system: thrusters, pump, flow sensor, tube reel, pH probe, GPS and mission runs. The rover has not been on the water.
- Stage 1 ran on a 5.1V/3A supply; a 5V/5A supply is planned for full AI load.
- Stereo depth on a reflective water surface is unreliable; the camera is intended for objects above the water.
- The 3D component models are approximations generated from photographs; real dimensions are measured on the physical parts before building.
- Still to confirm on hardware: the tube reel motor's stall current, the solar charge controller's lithium setting and the GPS serial adapter.
- Next: full system test in the studio, sensor calibration, then a first water test.

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
