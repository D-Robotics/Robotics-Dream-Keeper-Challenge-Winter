# Parallax: an RDK X5 drives a self-driving car

- **Participant:** Om Gajjar
- **Stage completed:** 3
- **Repository:** <https://github.com/omgajjar1976/rdk-x5-parallax>
- **Demo video:** <https://drive.google.com/file/d/1TkTrLrfvU1ofKAionJFP6eJAXuBxJNZt/view> (5 min 30 s, 1080p) · [download](https://github.com/omgajjar1976/rdk-x5-parallax/releases/download/v1.0/parallax_demo.mp4)
- **Community post:** https://discord.com/channels/1300358874280230994/1574712116047515648
- **License:** Apache-2.0

<div align="center">

<img src="https://github.com/omgajjar1976/rdk-x5-parallax/raw/main/docs/media/gifs/town_highlights.gif" width="100%" alt="The car turning left on the arrow, stopping for a person, turning right and following a slower car">

<sub>Four of the abilities, from drives the board made: replayed in the simulator, drawn with what the RDK X5 logged, shown at 2x. <a href="https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/docs/media/videos/town_highlights.mp4">Full 80 s highlight video</a></sub>

| **21 / 21** | **4.2 km** | **0** | **106 ms** | **0.59 ms** |
|:---:|:---:|:---:|:---:|:---:|
| scenarios passed, board in the loop | driven by the board | collisions | camera image to command (median) | our lane network on the BPU |

</div>

## Summary

Parallax is a closed-loop, hardware-in-the-loop (HIL) autonomous driving stack that runs entirely on one
[RDK X5](https://developer.d-robotics.cc/en/rdkx5) (4 GB). A laptop simulates the environment (Webots and SUMO) and streams stereo images, LiDAR point clouds, IMU and wheel odometry to the board. On the
edge, heterogeneous compute splits the work: the BPU runs INT8 YOLO11m and my lane-segmentation network, LaneLines; the CPU does stereo depth, decision-level sensor fusion, map-based global routing, behaviour planning and control. The ego
vehicle obeys signals, turns, changes lanes, replans around blocked roads and yields to pedestrians.

Scored against ground truth, all 21 scenarios passed with the board in the loop. The same
perception runs on the real GS130W camera.

Closed-loop testing exposed what offline metrics hid: an INT8 lane model with 0.998 cosine similarity to its float original scored
only 0.23 lane IoU. Knowledge distillation into a 375k-parameter network restored 0.96 IoU at 0.59 ms.

## Technical Highlights

- **RDK board / image:** RDK X5 4 GB (8x Cortex-A55, BPU), RDK OS 3.5.0, TogetheROS (ROS 2 Humble)
- **AI models and runtime:** YOLO11m (640x640 NV12, INT8) and LaneLines (320x176 NV12, INT8), on the BPU through `libdnn`
- **Sensors and actuators:** stereo camera (global shutter, 80 mm baseline), front and side LiDAR, IMU, wheel encoders; Ackermann speed and steering commands (simulated vehicle)
- **ROS 2 design:** five composable C++ nodes in one multi-threaded container, CycloneDDS, bounded queues where only the newest sample matters, latched emergency stop and command watchdog
- **BPU evidence and performance:** `hrt_model_exec` 34.1 ms (YOLO11m) and 0.59 ms (LaneLines); in the loop: BPU load 42 % mean, CPU 19 %, 541 MB; end-to-end latency 106 ms median, 152 ms at the 95th percentile
- **Concurrent workloads:** two networks on the BPU alongside stereo matching, state estimation and planning on the CPU

**Contents:** [Capabilities](#capabilities) · [System](#system-architecture) · [Data flow](#data-flow) · [ROS 2](#ros-2-architecture) ·
[Behaviour planning](#behaviour-planning) · [Fail-safe design](#fail-safe-design) · [Benchmarks](#benchmarks) · [Case studies](#engineering-case-studies) ·
[Reuse it](#reuse-it-on-your-rdk-x5) · [Limits](#known-limitations)

## Capabilities

<table>
<tr>
<td width="50%" valign="top"><img src="https://github.com/omgajjar1976/rdk-x5-parallax/raw/main/docs/media/stills/town_red_light.jpg" alt="The car stopping at a red light"><br><b>Reads signals.</b> Lamps and left-turn arrow from the camera, checked against a signal timetable.</td>
<td width="50%" valign="top"><img src="https://github.com/omgajjar1976/rdk-x5-parallax/raw/main/docs/media/stills/town_person_stop.jpg" alt="The car stopped for a person on a crossing"><br><b>Stops for people.</b> A detection with its stereo distance, backed by a front LiDAR.</td>
</tr>
<tr>
<td valign="top"><img src="https://github.com/omgajjar1976/rdk-x5-parallax/raw/main/docs/media/stills/town_taxi_rides.jpg" alt="Top view of the town with four rides"><br><b>Takes rides back to back.</b> Four destinations in one drive, like a small robotaxi.</td>
<td valign="top"><img src="https://github.com/omgajjar1976/rdk-x5-parallax/raw/main/docs/media/gifs/dashboard_board_drive.gif" alt="Live dashboard during a drive"><br><b>Shows its thinking.</b> A live dashboard of what the board sees and decides (recorded on the earlier test road).</td>
</tr>
</table>

**Also:** changes lanes before a turn, after a side LiDAR shows the next lane is free and waiting if it is not, and replans around a
blocked road or for a new destination.

## System architecture

Hardware-in-the-loop, three layers: a world that could be replaced by a real street, a computer that would ride in the car, and a scorer that no car has.

```mermaid
flowchart LR
    W["THE WORLD (laptop)<br/>Webots + SUMO: town,<br/>traffic, signals, the car"]
    subgraph X5["THE CAR'S COMPUTER: RDK X5 4 GB"]
        SEE["SEE<br/>YOLO11m +<br/>LaneLines"] --> MEASURE["MEASURE<br/>stereo distance,<br/>lamps, odometry"] --> THINK["DECIDE<br/>route, junctions,<br/>speed, steering"] --> GUARD["GUARD<br/>safety gate,<br/>e-stop"]
    end
    J["THE JUDGE (laptop)<br/>scorer and<br/>live dashboard"]
    W == "stereo, LiDAR,<br/>speed, IMU, wheels" ==> SEE
    GUARD == "speed + steering" ==> W
    W -. "true positions,<br/>never sent to the car" .-> J
    THINK -. "state" .-> J
    class SEE bpu
    class MEASURE,THINK,GUARD cpu
    class W,J world
    classDef bpu fill:#257de0,stroke:#1a5aa6,color:#fff
    classDef cpu fill:#f47230,stroke:#b3501c,color:#fff
    classDef world fill:#e8eaed,stroke:#8a8f98,color:#191919
```

<sub>Blue: runs on the BPU. Orange: runs on the CPU. Grey: the laptop. The signal timetable and traffic reports also come from the laptop.</sub>

| Layer | Runs on | Would it ride in a real car? |
|---|---|---|
| Camera, LiDAR, odometry, signals, traffic | Laptop (simulated) | replaced by real sensors and services |
| Perception, planning, control, safety | RDK X5 | yes, unchanged in interface |
| Ground truth and scoring | Laptop | no: it only judges |

## Data flow

The perception-to-actuation pipeline: two camera images in, a speed and a steering angle out.

```mermaid
flowchart LR
    CAM["stereo pair<br/>640x352, 15 Hz"] --> IN["input<br/>NV12, one image"]
    IN --> YOLO["YOLO11m<br/>BPU"]
    IN --> LANE["LaneLines<br/>BPU"]
    IN --> LAMP["lamp and<br/>stop-line reading"]
    YOLO --> DIST["stereo distance<br/>per box, C++"]
    DIST --> TRACK["who is in<br/>our lane"]
    LANE --> FIT["lane fit"]
    LIDAR["LiDAR"] --> GUARD["anything solid<br/>ahead or beside"]
    WHEEL["wheels + gyro"] --> ODO["odometry"]
    MAP["town map +<br/>destination"] --> ROUTE["route and<br/>next turn"]
    TRACK --> DEC["decide:<br/>speed + steering"]
    FIT --> DEC
    LAMP --> DEC
    GUARD --> DEC
    ODO --> DEC
    ROUTE --> DEC
    DEC --> SAFE["safety gate"] --> CAR["car"]
    class YOLO,LANE bpu
    class IN,LAMP,DIST,TRACK,FIT,GUARD,ODO,ROUTE,DEC,SAFE cpu
    class CAM,LIDAR,WHEEL,MAP,CAR world
    classDef bpu fill:#257de0,stroke:#1a5aa6,color:#fff
    classDef cpu fill:#f47230,stroke:#b3501c,color:#fff
    classDef world fill:#e8eaed,stroke:#8a8f98,color:#191919
```

One frame, in time order:

```mermaid
sequenceDiagram
    participant W as World (laptop)
    participant I as input
    participant P as perception
    participant D as planner
    participant S as safety
    W->>I: left and right image, same stamp
    I->>P: one stacked NV12 image
    P->>P: YOLO11m, stereo distance, lane, lamps
    P->>D: detections with distance, lane
    D->>D: route, junction, road users, LiDAR
    D->>S: wanted speed and steering
    S->>W: /hil/cmd_drive, limited and watched
    Note over W,S: 106 ms median from image to command while moving
```

## ROS 2 architecture

Five composable C++ nodes in one `component_container_mt`, ROS 2 Humble (TROS) on the board and Jazzy on the laptop, CycloneDDS.

```mermaid
flowchart LR
    bridge(["ros_bridge<br/>(laptop)"])
    subgraph container["component_container_mt on the RDK X5"]
        hil_input
        stereo_yolo
        odometry
        planner
        safety
    end
    bridge -- "/hil/stereo/nv12/image_raw" --> hil_input
    hil_input -- "/image_combine_raw" --> stereo_yolo
    stereo_yolo -- "/stereo_yolo/detections" --> planner
    stereo_yolo -- "/stereo_yolo/lane" --> planner
    planner -- "/hil/planner/held, /heads" --> stereo_yolo
    bridge -- "/hil/ego/imu, /wheels" --> odometry
    odometry -- "/hil/odom" --> planner
    bridge -- "/hil/lidar/points, /hil/lidar_side/points" --> planner
    bridge -- "/hil/ego/speed" --> planner
    bridge -- "/v2x/signal_plan, /traffic" --> planner
    planner -- "/hil/planner/cmd" --> safety
    estop(["operator"]) -- "/hil/estop, /estop_reset" --> safety
    safety -- "/hil/cmd_drive" --> bridge
    class stereo_yolo bpu
    class hil_input,odometry,planner,safety cpu
    class bridge,estop world
    classDef bpu fill:#257de0,stroke:#1a5aa6,color:#fff
    classDef cpu fill:#f47230,stroke:#b3501c,color:#fff
    classDef world fill:#e8eaed,stroke:#8a8f98,color:#191919
```

<details>
<summary><b>Every topic: type, publisher, subscriber, rate, QoS</b></summary>

| Topic | Type | From → to | Rate (sim time) / QoS |
|---|---|---|---|
| `/hil/stereo/nv12/image_raw` | `sensor_msgs/Image` | bridge → hil_input | 15 Hz, sensor data |
| `/hil/stereo/{left,right}/camera_info` | `sensor_msgs/CameraInfo` | bridge → hil_input | 15 Hz, sensor data |
| `/image_combine_raw` | `sensor_msgs/Image` | hil_input → stereo_yolo | 15 Hz, reliable, depth 1 |
| `/image_combine_raw/right/camera_info` | `sensor_msgs/CameraInfo` | hil_input → stereo_yolo, planner | with each pair |
| `/stereo_yolo/detections` | `ai_msgs/PerceptionTargets` | stereo_yolo → planner | each frame |
| `/stereo_yolo/lane` | `std_msgs/String` (JSON) | stereo_yolo → planner | each frame |
| `/stereo_yolo/lane_mask`, `/perf` | `Image`, `String` | stereo_yolo → dashboard | monitoring |
| `/hil/planner/held` | `std_msgs/String` (JSON) | planner → stereo_yolo | depth 1: where to search for the lane |
| `/hil/planner/heads` | `std_msgs/String` (JSON) | planner → stereo_yolo | depth 1: where signal heads should be |
| `/hil/lidar/points` | `sensor_msgs/PointCloud2` | bridge → planner | 10 Hz, sensor data |
| `/hil/lidar_side/points` | `sensor_msgs/PointCloud2` | bridge → planner | 10 Hz, sensor data |
| `/hil/ego/speed` | `std_msgs/Float32` | bridge → planner, stereo_yolo | 50 Hz |
| `/hil/ego/imu`, `/hil/ego/wheels` | `Imu`, `JointState` | bridge → odometry | 50 Hz |
| `/hil/odom` | `nav_msgs/Odometry` | odometry → planner | depth 50 |
| `/v2x/signal_plan` | `std_msgs/String` (JSON) | bridge → planner | 1 Hz |
| `/v2x/traffic`, `/v2x/destination` | `std_msgs/String` | bridge / dashboard → planner | on change or periodic |
| `/hil/planner/cmd` | `ackermann_msgs/AckermannDriveStamped` | planner → safety | 15 Hz, depth 1 |
| `/hil/cmd_drive` | `ackermann_msgs/AckermannDriveStamped` | safety → bridge | 15 Hz, depth 1 |
| `/hil/estop`, `/hil/estop_reset` | `Bool`, `Empty` | operator → safety | latched in the node |
| `/hil/planner/state` | `std_msgs/String` (JSON) | planner → dashboard, logs | each decision |
| `/hil/planner/indicator` | `std_msgs/String` | planner → turn lamps (nothing listens in the simulator) | each decision |

</details>

**Services and actions:** none. Everything between these nodes is a stream where only the newest value matters, so each link is a
topic with a short queue, and a lost message is covered by the next one and by the watchdogs. A new destination is also a topic: the
planner answers through its state.

## Behaviour planning

```mermaid
stateDiagram-v2
    direction LR
    [*] --> FAULT
    FAULT --> DRIVE: 3 healthy results
    DRIVE --> SLOW: something ahead, gentle braking enough
    SLOW --> DRIVE: clear
    DRIVE --> STOP_WAIT: person or obstacle in the stopping distance
    SLOW --> STOP_WAIT: hard brake needed
    STOP_WAIT --> DRIVE: clear
    DRIVE --> FAULT: no result for 0.3 s, old image or no speed
```

A junction has its own stages, so a lamp glimpsed too early can never move the car:

```mermaid
stateDiagram-v2
    direction LR
    approach --> waiting: standing at the stop line
    waiting --> crossing: red to green, lane line held
    crossing --> done: camera lane agrees with the held line
    crossing --> lost: driven too far without that
    done --> approach: ready for the next junction
```

## Fail-safe design

```mermaid
flowchart LR
    A["planner<br/>FAULT on stale result, old image<br/>or missing speed"] --> B["safety node<br/>latched e-stop<br/>0.3 s command watchdog<br/>speed and steering limits"] --> C["car side<br/>brake after 0.5 s<br/>without a command"]
```

Ten repeats of the crossing drive on the board stopped 8.0 to 9.1 m short of the person, with no contact. Four layers can stop the car, and every command is limited on top. The last layer does not depend on the board. The scenario suite tests the emergency stop and reset,
a blind camera, a sudden obstacle and a person on a crossing.

## Benchmarks

All driving numbers: car code on the RDK X5, gigabit Ethernet to the simulator, the 21 scenarios on 12 December 2026
(40 minutes of driving, 33,971 commands). [Raw record](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/benchmarks/data/board_suite_1212.json) ·
[charts and scripts](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/docs/benchmarks.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/omgajjar1976/rdk-x5-parallax/raw/main/docs/figures/drive_map_dark.png">
  <img src="https://github.com/omgajjar1976/rdk-x5-parallax/raw/main/docs/figures/drive_map_light.png" width="100%" alt="Every path the board drove on the town map, 4.2 km, no collisions">
</picture>

### Every scenario

| Scenario | Distance | Simulated time | Image to command, median | 95th | Result |
|---|---|---|---|---|---|
| Lane keeping | 40 m | 14 s | 102 ms | 132 ms | ✅ |
| Signalled junction | 78 m | 20 s | 105 ms | 139 ms | ✅ |
| Right turn | 60 m | 21 s | 104 ms | 138 ms | ✅ |
| Left turn on arrow | 59 m | 56 s | 110 ms | 137 ms | ✅ |
| Lane change | 85 m | 56 s | 105 ms | 137 ms | ✅ |
| Lane change after waiting | 89 m | 56 s | 102 ms | 131 ms | ✅ |
| Emergency stop | 40 m | 15 s | 105 ms | 142 ms | ✅ |
| Camera blackout | 40 m | 11 s | 105 ms | 136 ms | ✅ |
| Sudden obstacle | 13 m | 13 s | 111 ms | 185 ms | ✅ |
| Slow lead car | 159 m | 85 s | 112 ms | 161 ms | ✅ |
| Route: three lefts | 334 m | 173 s | 106 ms | 138 ms | ✅ |
| Route: mixed turns | 228 m | 137 s | 104 ms | 154 ms | ✅ |
| Route: right turns | 209 m | 93 s | 105 ms | 135 ms | ✅ |
| Route: four junctions | 279 m | 139 s | 108 ms | 155 ms | ✅ |
| Four taxi rides | 747 m | 523 s | 109 ms | 162 ms | ✅ |
| Person at a crossing | 80 m | 34 s | 106 ms | 143 ms | ✅ |
| Faster lead car | 157 m | 79 s | 115 ms | 174 ms | ✅ |
| Following gap | 260 m | 63 s | 107 ms | 131 ms | ✅ |
| Rides asked on the map | 748 m | 570 s | 96 ms | 147 ms | ✅ |
| Blocked road, replan | 370 m | 180 s | 108 ms | 138 ms | ✅ |
| New destination | 149 m | 75 s | 106 ms | 145 ms | ✅ |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/omgajjar1976/rdk-x5-parallax/raw/main/docs/figures/scenario_latency_dark.png">
  <img src="https://github.com/omgajjar1976/rdk-x5-parallax/raw/main/docs/figures/scenario_latency_light.png" width="100%" alt="Median and 95th percentile delay from image to command for each of the 21 scenarios">
</picture>

### From image to command

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/omgajjar1976/rdk-x5-parallax/raw/main/docs/figures/latency_hist_dark.png">
  <img src="https://github.com/omgajjar1976/rdk-x5-parallax/raw/main/docs/figures/latency_hist_light.png" width="100%" alt="Histogram of the delay while moving: median 106 ms, 95th percentile 152 ms">
</picture>

| Car | Median | 95th percentile |
|---|---|---|
| Moving | 106 ms | 152 ms |
| Standing | 134 ms | 205 ms |

### Inside one frame

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/omgajjar1976/rdk-x5-parallax/raw/main/docs/figures/frame_time_dark.png">
  <img src="https://github.com/omgajjar1976/rdk-x5-parallax/raw/main/docs/figures/frame_time_light.png" width="100%" alt="Median time per frame: 63 ms with one detection pass, 98 ms with two">
</picture>

| Lamps | Frame time | Results per second |
|---|---|---|
| not needing a second look (one pass) | 63 ms | 13 |
| needing one (two passes, to read the lamps) | 98 ms | 10 |

YOLO11m runs here at 640x640. A 640x384 build of it, measured on the same board, takes the model from 34.1 to 21.7 ms with the same
objects found ([benchmarks](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/docs/benchmarks.md)); it was not used in this run.

### The BPU

| Model on the BPU | Latency (`hrt_model_exec perf`) |
|---|---|
| YOLO11m 640x640 (used) | 34.1 ms |
| YOLO11m 640x384 (measured) | 21.7 ms |
| LaneLines 320x176, ours (used) | 0.59 ms |

### Stereo distance on the CPU

| Per frame, median over 89 simulator frames | Python, 8 threads | C++, 1 thread |
|---|---|---|
| Stereo distance | 32.7 ms | **2.2 ms** |

The C++ matcher calls the Cortex-A55 dot-product instruction directly: the compiler did not use it on its own, and calling it halved the
time with identical results.

### Distance in the simulator

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/omgajjar1976/rdk-x5-parallax/raw/main/docs/figures/sim_distance_dark.png">
  <img src="https://github.com/omgajjar1976/rdk-x5-parallax/raw/main/docs/figures/sim_distance_light.png" width="100%" alt="Median and 90th percentile distance error against the simulator, by range">
</picture>

Every detection's stereo distance from the board beside the simulator's true depth for the same pixels, over the whole run.

| True distance | Detections | Median error | 90th percentile |
|---|---|---|---|
| 2 to 5 m | 498 | 6.2 % | 23.8 % |
| 5 to 10 m | 5,349 | 4.6 % | 15.6 % |
| 10 to 20 m | 8,818 | 6.4 % | 17.7 % |

With these cameras one pixel of disparity is about 1.1 m of distance at 5 m and 4.4 m at 10 m, so the matcher works in fractions of
a pixel.

### Following a car

Behind a slower car (4.5 m/s), the planner caps its speed at the gap divided by 2 s. Over one drive on the board (789 samples, from
10 s after setting off) the time gap had a median of 2.3 s, and 80 % of samples lay between 2.0 and 3.0 s.

### Real camera against a tape measure

<img src="https://github.com/omgajjar1976/rdk-x5-parallax/raw/main/docs/media/stills/real_camera_rig.jpg" width="49%" alt="RDK X5, stereo camera and tape measure"> <img src="https://github.com/omgajjar1976/rdk-x5-parallax/raw/main/docs/media/stills/real_camera_live.jpg" width="49%" alt="Live view measuring at 2.4 m">

| Tape | Camera | Frames agree within |
|---|---|---|
| 0.6 m | 0.633 m, 0.626 m | 0.3 cm |
| 1.2 m | 1.278 m | 0.3 cm |
| 1.8 m | 1.911 m | 0.5 cm |
| 2.4 m | 2.618 m | 2.7 cm |

A textured bin on a rooftop in daylight; the box was drawn by hand, because the detector has no class for a bin, and the distance is
from the car's own stereo matcher over 5 frames. A second, live pass along the same tape read 1.231, 1.894 and 2.582 m at 1.2, 1.8 and 2.4 m.
[Record](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/benchmarks/data/real_camera_distance_2026-12-13.json) · [live pass](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/benchmarks/data/real_camera_live_2026-12-13.json)

| GS130W live on the board, 1280x1088 per eye | |
|---|---|
| Results per second | 7.6 |
| YOLO11m on the BPU / stereo distance, median | 58 ms / 52 ms |
| BPU load, mean / max | 32 % / 52 % |
| CPU, all 8 cores | 71 % (the camera driver takes about 1.9 cores) |
| Memory, temperature | 979 MB of 3062, 68 °C |

[Record](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/benchmarks/data/real_camera_load_2026-12-13.json)

### Board load while driving

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/omgajjar1976/rdk-x5-parallax/raw/main/docs/figures/board_load_dark.png">
  <img src="https://github.com/omgajjar1976/rdk-x5-parallax/raw/main/docs/figures/board_load_light.png" width="100%" alt="BPU and CPU load of the RDK X5 over a run of the scenarios">
</picture>

| While driving | Mean | 95th percentile |
|---|---|---|
| BPU | 42 % | 66 % |
| CPU, all 8 cores | 19 % | 25 % |
| Memory used, of 3062 MB | 541 MB | 556 MB |
| CPU temperature | 64 °C | 65 °C |

The whole car runs in one process that takes about one core and 72 MB. Sampled once a second on the board for 51 minutes with
[`tools/board_bench.py`](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/tools/board_bench.py) · [record](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/benchmarks/data/board_load_1212.json)

## Engineering case studies

### The lane model that looked perfect and was not

<img src="https://github.com/omgajjar1976/rdk-x5-parallax/raw/main/docs/media/stills/lane_before_after.png" width="100%" alt="Lane mask from the quantised off-the-shelf model beside the new network">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/omgajjar1976/rdk-x5-parallax/raw/main/docs/figures/lane_iou_dark.png">
  <img src="https://github.com/omgajjar1976/rdk-x5-parallax/raw/main/docs/figures/lane_iou_light.png" width="100%" alt="Line IoU on the BPU: off-the-shelf variants 0.21 to 0.69, LaneLines 0.96">
</picture>

| Lane finder on a held-out route | Lane found | Centre error at 10 m (median) |
|---|---|---|
| Paint finder | 264 / 271 | 332 mm |
| TwinLiteNet, float, 320x176 (laptop) | 132 / 271 | 19 mm |
| **LaneLines (ours)** | **268 / 271** | **13 mm** |

[How it was found and built](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/benchmarks/lane_own_network_2026-12-07.md)

### Failure modes found by closed-loop testing

| What happened on the road | Fix |
|---|---|
| After a left turn, the old road's lane memory steered the car off the new road | Memory cleared when a crossing completes |
| Starting a turn, the car braked for a vehicle waiting in the next lane | "In our path" judged against the turn path, not a parabola |
| As the car squatted on its springs, the LiDAR saw the road as an obstacle | Flat, low clusters treated as road |
| A lit green arrow rendered almost white and read as nothing | The lit lamp is also read by its position in the head |

### What changed since the Stage 2 plan

Stage 2 named StereoNet as the second BPU model. Driving showed that a distance per detected box was enough for the planner and that
lane lines were the harder need, so the second model on the BPU is LaneLines.

## Reuse it on your RDK X5

| You get | Where |
|---|---|
| Hardware-in-the-loop bench: simulator on a PC, your nodes on the board | [`sim/`](https://github.com/omgajjar1976/rdk-x5-parallax/tree/main/sim), [`deploy.sh`](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/deploy.sh) |
| Scenario suite that scores drives against ground truth | [`town_suite.py`](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/sim/scenarios/town_suite.py) |
| A check for quantised lane models on the output that matters | [`check_quantized.py`](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/tools/lane_model/check_quantized.py) |
| Stereo distance per box in C++ | [`src/native/`](https://github.com/omgajjar1976/rdk-x5-parallax/tree/main/src/native) |
| Quick start, stop, recovery, troubleshooting | [setup](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/docs/setup.md) |
| Calibration · operating limits and recovery | [calibration](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/docs/calibration.md) · [limits and recovery](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/docs/known_issues.md) |
| Stage 2 measures, as built | [stage2_results.md](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/docs/stage2_results.md) |
| Interfaces, architecture, safety | [interfaces](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/docs/interfaces.md) · [architecture](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/docs/architecture.md) · [safety](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/docs/safety.md) |

**Sent back to D-Robotics:**

- [samples PR 21](https://github.com/D-Robotics/x5-hobot-sp-samples/pull/21): samples left `SCALE` outputs as raw integers, giving wrong YOLOv8 boxes; dequantises them.
- [samples PR 22](https://github.com/D-Robotics/x5-hobot-sp-samples/pull/22): five samples used the score threshold as the NMS threshold; `--nms-thres` now works.
- [accessories_doc PR 6](https://github.com/D-Robotics/accessories_doc/pull/6): GS130W quick start now says when to set `mipi_rotation:=90.0`.
- [mipi_cam issue 115](https://github.com/D-Robotics/hobot_mipi_cam/issues/115): default rotation shifts the left and right images vertically, so stereo matching fails.
- [mipi_cam issue 117](https://github.com/D-Robotics/hobot_mipi_cam/issues/117): a second camera launch fails without saying the camera is already in use.
- [stereonet issue 51](https://github.com/D-Robotics/hobot_stereonet/issues/51): shutdown runs a shell command built from an already destroyed string.

## Links and Evidence

- **Demo video (5 min 30 s):** [watch](https://drive.google.com/file/d/1TkTrLrfvU1ofKAionJFP6eJAXuBxJNZt/view) · [download](https://github.com/omgajjar1976/rdk-x5-parallax/releases/download/v1.0/parallax_demo.mp4)
- **Stage evidence:** [quick start: build, launch, stop, recovery](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/docs/setup.md) · [Stage 2 measures as built](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/docs/stage2_results.md)
- **Benchmarks:** [report](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/docs/benchmarks.md) · [raw records](https://github.com/omgajjar1976/rdk-x5-parallax/tree/main/benchmarks/data)
- **Documentation:** [architecture](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/docs/architecture.md) · [interfaces](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/docs/interfaces.md) · [calibration](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/docs/calibration.md) · [safety](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/docs/safety.md) · [known issues and recovery](https://github.com/omgajjar1976/rdk-x5-parallax/blob/main/docs/known_issues.md)

## Known Limitations and Safety

The car, town, traffic and signal timetable are simulated; it is not tested on a real road. It is built for right-hand traffic,
daylight, speeds up to 30 km/h and a map of the town. The real camera is measured to 2.4 m with a textured object; it reads long, by 9 % at 2.4 m.

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
