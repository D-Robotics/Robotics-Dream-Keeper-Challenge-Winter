# LakeRover — AI Lake Sampling Rover on RDK X5

- **Participant:** Mohd Razif (Cikgu Siber, EDUCOGATOR)
- **Stage completed:** 3 (submitted with partial evidence, see Known Limitations)
- **Repository:** <https://github.com/educogator/lakerover-rdk>
- **Demo video:** <https://bit.ly/rdk-lakerover> (an updated video will replace it). Stage 1 evidence screenshots are listed below.
- **Community post:** <https://discord.com/channels/1300358874280230994/1566252507787698276/1582426477255991388>
- **License:** MIT

## Summary

Freshwater pollution threatens Malaysian lakes and reservoirs, yet location-specific data is scarce: most studies report a few fixed stations. LakeRover is an autonomous water-sampling rover aligned with SDG 6 (Clean Water) and SDG 14 (Life Below Water). The RDK X5 is its brain: the RDK Stereo Camera and BPU-accelerated models give obstacle awareness and floating-debris detection, and ROS 2 links perception and mission logic to a Pico 2 controller that owns the motors and every failsafe. Each station yields a geotagged sample, so laboratory results come with a map.

Stage 1: RDKOS 3.5.0 on the X5, both stereo sensors detected over MIPI CSI, StereoNet at about 16 FPS on the BPU and live YOLO detection. Stage 2: proposal, architecture, engineering plan, roadmap, UART protocol and a 3D-modelled prototype with a motorised 1 m sampling tube and pump.

Stage 3: I wrote the Pico 2 firmware (latched failsafe state machine), the X5 ROS 2 packages, a protocol spec, safety documentation and 41 passing unit tests against a simulated Pico. On real hardware I then verified live StereoNet on the BPU with the stereo camera (about 10 FPS), the Pico-to-X5 UART link (50 consecutive telemetry lines, no loss, PING/ACK round trip) and the ROS 2 bridge publishing Pico telemetry. The power system, emergency stop, thrusters and mission runs are not yet tested on the rover.

## Technical Highlights

- **RDK board / image:** RDK X5 8GB, RDKOS 3.5.0 Desktop (Ubuntu 22.04, Linux 6.1.83 aarch64), TogetheROS.Bot Humble
- **AI model and runtime:** StereoNet (`hobot_stereonet`, `DStereoV2.0.bin`, 640×352 NV12) on the BPU with the live MIPI stereo camera; YOLOv2 via `dnn_node_example` (Stage 1)
- **Sensors and actuators:** RDK Stereo Camera (dual SC230AI) on both MIPI CSI ports, detected over I2C at 0x32 (bus 4) and 0x30 (bus 6). The design adds two thrusters, a sampling pump, a flow sensor, a pH probe, a GPS module and a tube reel motor, all driven through a Raspberry Pi Pico 2. These are not yet hardware-tested.
- **ROS 2 design:** Stage 1 used the official `mipi_cam` → `hobot_stereonet` / `dnn_node_example` → `websocket` pipeline. Stage 3 adds `lakerover_bridge` (UART bridge to the Pico, verified on hardware), `lakerover_perception`, `lakerover_mission` (GPS and waypoints) and `lakerover_bringup`.
- **Compute allocation:** the RDK X5 runs perception and mission logic; the Pico 2 runs real-time control and owns every failsafe, over a documented UART protocol (115200 8N1, NMEA-style lines with checksum).
- **BPU evidence and performance:** Stage 3, live camera, on-screen overlay: StereoNet 640×352 at 9.96 to 10.20 FPS, BPU 70 to 74%, CPU 86 to 93%, SoC 49.6 to 58.4 °C. Stage 1 baseline: 15.98 FPS, BPU 100%, SoC 64.5 °C; YOLO camera stream 30 FPS, SoC 65.8 °C.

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
- Benchmarks: Stage 3 readings above and in the evidence page; Stage 1 baseline table in the [README](https://github.com/educogator/lakerover-rdk#stage-1--ignite)
- Documentation: setup, commands, dependencies and troubleshooting in the [README](https://github.com/educogator/lakerover-rdk)

## Known Limitations and Safety

- The Stage 3 FPS figures are read from the on-screen overlay, not from the `bench_node` tool, and are lower than the Stage 1 baseline (cause not yet investigated). A proper 60 s benchmark with two concurrent workloads (StereoNet plus YOLO) is still to do.
- The stereo camera was not detected on the first recording attempt and worked again after the camera cables were removed and re-seated. Camera calibration is not done: absolute depth values look too small, so only relative depth ordering is claimed.
- The power system and emergency stop are not yet wired on the rover. The Pico was tested from USB with no thrusters, relays or pump connected. Thruster control, RC, the emergency stop and mission runs are not hardware-tested; the failsafe state machine is verified in simulation (41 unit tests) and by the Pico holding `FAILSAFE` with e-stop open on the bench.
- Stage 1 ran on a 5.1V/3A supply; a 5V/5A supply is planned for full AI load.
- Stereo depth on a reflective water surface is unreliable; the camera is intended for objects above the water.
- The 3D component models are approximations generated from photographs; real dimensions are measured on the physical parts before building.
- Still to confirm on hardware: the tube reel motor's stall current, the solar charge controller's lithium setting and the GPS serial adapter.
- Next: wire the power system and emergency stop, run the 60 s two-workload benchmark, record an updated demo video, and run a short on-water test before Show & Tell on 7 Jan 2027.

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
