# Lawn Scout — AI Lawn-Health Scanner on an RDK X5 Drone

- **Participant:** ButeraBeni
- **Stage completed:** 3
- **Repository:** <https://github.com/buterabeni-web/rdk-x5-autonomous-drone>
- **Demo video:** https://drive.google.com/file/d/15NrQXzDCP3lECbqZ9zZEYjZqda2M0uHx/view?usp=sharing
- **Simulation demo (AI-commanded hold in ArduPilot SITL):** https://drive.google.com/file/d/18uL_EpLsMJdsebV1ncWUWCMgzqSx7hH2/view?usp=sharing
- **Community post:** https://discord.com/channels/1300358874280230994/1568536611594174534/1584591725555482644
- **License:** MIT

## Summary

Lawns, school grounds, sports fields and small farm plots in Rwanda are checked by walking them, so dry grass and bare soil are noticed late and water is spread evenly instead of where it is needed. Many of these places have weak GPS and no reliable internet. Lawn Scout finds these problems with AI running entirely on the RDK X5.

For the final demo I scanned a real lawn by hand with the drone hardware (propellers removed). A custom YOLO11n-seg model, trained on frames from the same USB camera and converted to INT8 with the RDK Model Zoo, runs fully on the BPU and colours **stressed grass** and **bare soil** live at **21–22 FPS**. A second BPU model (COCO) detects people and bottles at the same time. The MicoAir MTF-01 lidar measures the height, so each problem is reported in **square metres**, and an LED lights when a problem is confirmed. Everything runs from the drone's 6S battery through a 5 V buck converter.

Outdoors, the system found and measured stressed patches from 0.12 m² to 0.81 m² over 3 minutes of continuous live AI, and a tape-measured patch read **0.766 m² against ~0.79 m² (−3 %)**. A walk across the lawn was stitched into an **offline lawn map** (39.5 m²). **Mission modes** (SCAN → INSPECT → REPORT) stop over each patch and save a report, and in ArduPilot's simulator the AI asked the drone to **hold over each patch and then resume its route**. Pilot-flown and then autonomous scanning come after the competition.

## Technical Highlights

- **RDK board / image:** RDK X5 (8 GB), RDKOS 3.5.0 Desktop
- **AI model and runtime:** custom YOLO11n-seg (INT8, `lawn_seg_bayese_640x640_nv12.bin`, 265/265 layers on the BPU) for `stressed_patch` and `bare_spot`; stock YOLO11n COCO detector on the BPU for people and bottles; both through the RDK Model Zoo runtime (`hbm_runtime`)
- **Sensors and actuators:** USB camera 640 × 480; MicoAir MTF-01 ToF lidar over UART (`/dev/ttyS1`, MAVLink, ~100 Hz); LED alert on GPIO 37
- **Software:** a Python app with a camera thread, the lawn model on the main loop, the detector in its own thread (limited to 5 FPS to share the BPU), an MTF-01 reader thread, mission modes, and a browser view with a per-second CSV log
- **ROS 2 (TogetheROS Humble):** results are published on `/lawn/health`, `/lawn/alert`, `/lawn/height` (`sensor_msgs/Range`), `/lawn/detections`, `/lawn/image/compressed`, `/lawn/mode` and `/lawn/patch_report`; the `lawn_scout` ROS 2 package launches the app and a `lawn_monitor` subscriber node; recorded with `ros2 bag` (5,736 messages in 98.7 s)
- **ROS 2 separate nodes (tested):** the AI was also split into separate nodes (camera, lawn model, detector, height, mission, web). Passing camera frames between Python processes slowed the lawn model from 21–22 FPS to 2–3 FPS, so the final system keeps the AI in one app and publishes every result on ROS 2
- **Autonomy link (simulation):** MAVLink to ArduPilot SITL in Mission Planner; on a confirmed patch the AI requests GUIDED (hold), after the report AUTO (resume). The pilot always overrides; the AI never arms, takes off, lands or steers
- **BPU evidence and performance:** `hrt_model_exec perf` 40.2 FPS (24.9 ms); in the live app the lawn model runs at 21–22 FPS with both models running (BPU 17–19 ms per frame), 22.8 FPS alone on battery; mask mAP50 0.904 on held-out test images; 13 min on battery with no reboot at 69.9 °C

## Architecture

```mermaid
flowchart LR
    C[USB camera 640×480] --> S[[BPU: lawn segmentation<br/>YOLO11n-seg INT8]]
    C --> B[[BPU: COCO detector<br/>people / bottles, 5 FPS]]
    M[MTF-01 lidar<br/>UART, height] --> A
    S --> A[analysis<br/>% and m²]
    B --> A
    A --> MS[mission modes<br/>SCAN / INSPECT / REPORT]
    MS --> L[LED alert GPIO 37]
    MS --> FL[MAVLink → ArduPilot<br/>hold / resume, simulator]
    A --> UI[browser view :8080<br/>+ CSV log]
    A --> R[ROS 2 topics<br/>/lawn/health, /lawn/mode ...]
    R --> MN[lawn_monitor node]
```

Everything runs on the RDK X5; the laptop or phone only views the results.

## Results

| Target (Stage 2) | Result |
|---|---|
| ≥ 15 FPS segmentation | ✅ 21–22 FPS with both models (15.7 FPS lowest, with large patches on screen); 22.8 FPS lawn model alone on battery |
| mask mAP50 ≥ 0.60 | ✅ 0.904 on held-out test images (validation 0.800) |
| Two BPU models ≥ 5 min | ✅ 13 min on battery, no reboot |
| No throttling after 10 min | ✅ 69.9 °C |
| Area within ± 20 % | ✅ real patch: averaged reading 0.766 m² vs ~0.79 m² by tape (−3 %) |
| CPU < 60 % | ✅ 25.5 % with everything running |
| AI vs HSV | ⚠️ shown live side by side; fixed HSV thresholds flagged 100 % of every frame on this camera |
| Lawn map | ⚠️ built offline from one handheld walk: 39.5 m² mapped, 0.61 m² stressed (1.5 %); the heavy rig limited the walk to a strip of the lawn |
| ROS 2 | ✅ results on ROS 2 topics at 19.7 Hz; separate-nodes version built and measured (2–3 FPS) |
| Mission modes | ✅ SCAN → INSPECT → REPORT on the RDK, with a photo + JSON report per patch |
| AI-commanded hold (simulation) | ✅ in ArduPilot SITL the AI asked the drone to hold (GUIDED) over 5 of 5 patches, then resume (AUTO); GPS-tagged reports |

## Links and Evidence

- README with Quick Start: <https://github.com/buterabeni-web/rdk-x5-autonomous-drone#quick-start>
- Benchmarks: <https://github.com/buterabeni-web/rdk-x5-autonomous-drone/blob/main/docs/BENCHMARKS.md>
- Safety: <https://github.com/buterabeni-web/rdk-x5-autonomous-drone/blob/main/docs/SAFETY.md>
- Live app, MTF-01 reader, mission modes, MAVLink link and ROS 2 publisher: <https://github.com/buterabeni-web/rdk-x5-autonomous-drone/tree/main/scripts>
- ROS 2 package (one-app launch and separate nodes): <https://github.com/buterabeni-web/rdk-x5-autonomous-drone/tree/main/ros2/lawn_scout>
- Training notebook: <https://github.com/buterabeni-web/rdk-x5-autonomous-drone/tree/main/notebooks>
- CAD (camera mount, receiver mount): <https://github.com/buterabeni-web/rdk-x5-autonomous-drone/tree/main/cad>
- Stage 2 design documents: <https://github.com/buterabeni-web/rdk-x5-autonomous-drone/tree/main/docs>

## Next Steps

- Test the radio mode switch with the real flight controller
- ArduPilot on the real flight controller, the MTF-01 and a GPS on the flight controller, then bench tests of the AI-commanded hold (propellers off)
- Pilot-flown scanning with a licensed pilot and RCAA authorization; then autonomous scanning

## Known Limitations and Safety

- The model was trained on 126 frames from one lawn; `bare_spot` had few examples, and non-grass surfaces (e.g. a wooden table) can give false "stressed" results.
- The AI runs in one app that publishes its results on ROS 2, because the separate-nodes version was too slow in Python; the lawn map is built offline after the walk; the AI-commanded hold has only been shown in simulation.
- A 3 A buck converter smoked once when it touched the carbon-fibre frame; it is now insulated, and a 5 A UBEC is recommended.
- The demo is handheld with propellers removed. Flight follows only with a licensed pilot and authorization under Rwanda RCAA rules.

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
