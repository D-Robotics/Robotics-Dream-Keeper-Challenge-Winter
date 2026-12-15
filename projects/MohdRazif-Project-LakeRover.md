# LakeRover — AI Lake Sampling Rover on RDK X5

- **Participant:** Mohd Razif (Cikgu Siber, EDUCOGATOR)
- **Stage completed:** 3 (submitted with partial evidence, see Known Limitations)
- **Repository:** <https://github.com/educogator/lakerover-rdk>
- **Demo video:** <https://bit.ly/rdk-lakerover> (Stage 3). Stage 1 evidence screenshots are listed below.
- **Community post:** <https://discord.com/channels/1300358874280230994/1566252507787698276/1582426477255991388>
- **License:** MIT

## Summary

Freshwater pollution threatens Malaysian lakes and reservoirs, yet location-specific data is scarce: most studies report a few fixed stations. LakeRover is an autonomous water-sampling rover aligned with SDG 6 (Clean Water) and SDG 14 (Life Below Water). The RDK X5 is its brain: the RDK Stereo Camera and BPU-accelerated models give obstacle awareness and floating-debris detection, and ROS 2 links perception and mission logic to a Pico 2 controller that owns the motors and every failsafe. Each station yields a geotagged sample, so laboratory results come with a map.

Stage 1: RDKOS 3.5.0 on the X5, both stereo sensors detected over MIPI CSI, StereoNet at about 16 FPS on the BPU and live YOLO detection. Stage 2: proposal, architecture, engineering plan, roadmap, UART protocol and a 3D-modelled prototype with a motorised 1 m sampling tube and pump.

Stage 3: I wrote the Pico 2 firmware (latched failsafe state machine), the X5 ROS 2 packages (bridge, perception, mission, bringup), a protocol spec, safety documentation and 41 passing unit tests against a simulated Pico. The Stage 3 video shows StereoNet running on the X5 BPU with TROS sample images, because the stereo camera was not detected on the recording night and the power system and Pico were not yet commissioned on the rover. Live perception, thrusters and mission runs are therefore not yet demonstrated on hardware.

## Technical Highlights

- **RDK board / image:** RDK X5 8GB, RDKOS 3.5.0 Desktop (Ubuntu 22.04, Linux 6.1.83 aarch64), TogetheROS.Bot Humble
- **AI model and runtime:** StereoNet v2.1 (`hobot_stereonet` 2.5.5); YOLOv2 via `dnn_node_example` 2.6.1. The Stage 3 video uses `hobot_stereonet` with `DStereoV2.0.bin` on TROS sample images.
- **Sensors and actuators:** RDK Stereo Camera (dual SC230AI) on both MIPI CSI ports, verified in Stage 1 with `i2cdetect` (0x30 on bus 4, 0x32 on bus 6). The design adds two thrusters, a sampling pump, a flow sensor, a pH probe, a GPS module and a tube reel motor, all driven through a Raspberry Pi Pico 2. These are not yet hardware-tested.
- **ROS 2 design:** Stage 1 used the official `mipi_cam` → `hobot_stereonet` / `dnn_node_example` → `websocket` pipeline. Stage 3 adds the packages `lakerover_bridge` (UART bridge to the Pico), `lakerover_perception`, `lakerover_mission` (GPS and waypoints) and `lakerover_bringup` (launch and config).
- **Compute allocation:** the RDK X5 runs perception and mission logic; the Pico 2 runs real-time control and owns every failsafe, over a documented UART protocol.
- **BPU evidence and performance:** Measured live in Stage 1: StereoNet 640×352 at 15.98 FPS with BPU at 100% and SoC at 64.5 °C; YOLO camera stream at 30 FPS, SoC 65.8 °C. No new FPS measurement was made in Stage 3.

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
- Benchmarks: Stage 1 baseline table in the [README](https://github.com/educogator/lakerover-rdk#stage-1--ignite)
- Documentation: setup, commands, dependencies and troubleshooting in the [README](https://github.com/educogator/lakerover-rdk)

## Known Limitations and Safety

- On the Stage 3 recording night the stereo camera was not detected, so the video uses TROS sample images instead of live perception. The camera worked in Stage 1, so a connection or configuration cause is suspected.
- The power system and the Pico are not yet commissioned on the rover. Thruster control, the emergency stop and mission runs are not hardware-tested; the failsafe state machine is verified only in simulation (41 unit tests).
- No Stage 3 benchmark table and no demonstration of two concurrent workloads on live data yet. The only measured BPU numbers are from Stage 1.
- Stage 1 ran on a 5.1V/3A supply; a 5V/5A supply is planned for full AI load.
- Stereo depth on a reflective water surface is unreliable; the camera is intended for objects above the water.
- The 3D component models are approximations generated from photographs; real dimensions are measured on the physical parts before building.
- Still to confirm on hardware: the tube reel motor's stall current, the solar charge controller's lithium setting and the GPS serial adapter.
- Next: fix camera detection, commission power and the Pico, measure live FPS and latency, and run a short on-water test before Show & Tell on 7 Jan 2027.
- Submitted a few minutes after 11:59 PM MYT on 15 Dec. If the deadline is in another timezone, this is on time.

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
