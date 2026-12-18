# Vision-Guided Desk Sorter: RDK X5 Eyes on a Fairino FR5 Arm

- **Participant:** ZakiePanahipour
- **Stage completed:** 3
- **Repository:** https://github.com/Spnh2000/rdk-x5-dreamkeeper
- **Demo video:** https://youtu.be/NpMjv79d2dc
- **Community post:** https://discord.com/channels/1300358874280230994/1565637529737105498/1583430429158154300
- **License:** GPL-2.0 (the camera driver is derived from the GPL-2.0 Raspberry Pi Linux driver)

![The arm sorting the desk, the camera view with detections, and RViz](https://github.com/Spnh2000/rdk-x5-dreamkeeper/raw/main/docs/stage3/demo.gif)

## Summary

Industrial arms repeat taught paths well, but only when every object is
always in the same place. This project gives a Fairino FR5 collaborative arm
its own eyes and decisions from a low-cost board on its wrist: an RDK X5 with
an IMX708 camera. There is no PC in the loop. The users are lab staff and
makers who want a tidy work area without teaching the robot where things lie.

The robot tidies a desk:

- **Seeing.** Say "start" and it looks at the table. A YOLOv8n-seg model,
  trained for this project and running on the BPU, finds cups, a banana, two
  kinds of electronics cases and a ruler. Each mask becomes a position and a
  grasp on the table, from the hand-eye calibration and the arm's pose.
- **Planning.** Each pick is planned and every step checked: against the
  work cell, and with the controller's inverse kinematics.
- **Picking.** The arm looks again from straight above and plans again. A
  Jodell gripper grasps the object, and the arm puts it into its bin. It goes
  on until the table is tidy, trying failed grasps again.
- **Voice.** Offline voice commands start it, choose a class or stop it. A
  Bluetooth speaker says what it is doing. The robot starts at power-on.

**Result:**

- The segmentation takes 6.0 ms (165 fps) on the BPU.
- The live pipeline processes every camera frame at 24 fps, 33 ms from frame
  to detections, with the BPU 20 % busy.
- The grasp seen from two views agrees within 3.4 mm (median).
- In the logged runs the robot sorted 27 objects, none into a wrong bin.
- It moves slowly on purpose, about a minute per object, with a watchdog on
  every move.

## Technical Highlights

- **RDK board / image:** D-Robotics RDK X5 on the arm's wrist; RDK OS 3.5.0
  (Ubuntu 22.04, Linux 6.1.83), TogetheROS Humble 2.5.2, `hobot-dnn` 3.0.4.
- **AI models and runtime:**
  - **Instance segmentation on the BPU:** `sorter_v3`, YOLOv8n-seg with
    5 classes, trained on photos from the wrist camera. Converted to INT8
    with OpenExplorer 1.2.8 (640x640 NV12) and run with `hobot_dnn`. The
    masks are decoded in a separate CPU process.
  - **Speech recognition on the CPU:** Vosk 0.3.45 with a closed grammar
    of command words.
  - **Spoken replies:** prepared offline with Piper.
- **Sensors and actuators:**
  - IMX708 12 MP camera over MIPI CSI-2 + I2C (driver ported in Stage 1).
  - The FR5 state stream at 20 Hz: joints, pose, errors, gripper position
    and faults.
  - A USB microphone.
  - The Fairino FR5 6-axis cobot over Ethernet (Fairino SDK).
  - The Jodell EPG40-050 gripper, through the controller.
  - A JBL GO 2 speaker over Bluetooth.
- **ROS 2 design:** one launch file starts the camera, segmenter, sorter
  (tracking, table positions, grasps), arm state, arm bridge (pick plans,
  checks, IK) and the voice and speaker nodes. The runner `pick_run` drives
  the arm and publishes what it does for the speaker. The topics are
  `ai_msgs/PerceptionTargets` for detections and objects, and JSON on
  `std_msgs/String` for state, plans, commands and events. RViz on a laptop
  shows the arm, the scene and the camera picture.
- **Multi-sensor timing:**
  - Positions come only from frames taken after the arm has stood still for
    0.1 s, with a fresh arm state, so the camera and the arm need no tight
    synchronisation.
  - While the speaker talks, the voice node ignores every word except
    "stop", so the robot does not react to its own voice.
- **Concurrent workloads:** all of these run on the board during a sort:
  - segmentation on the BPU;
  - mask decoding, tracking, positions and grasp planning on the CPU;
  - IK checks with the controller;
  - the arm state stream;
  - speech recognition;
  - speech output.
- **BPU evidence and performance:** `hrt_model_exec perf` 6.03 ms and
  165.2 fps; `hrut_somstatus` shows `bpu0` at 75 % during the test. In the
  live pipeline the BPU is busy 20 % at 24 fps (8.1 ms per frame). Camera,
  segmentation and sorter use about 2.7 of the 8 CPU cores with 7 objects in
  view.

## Architecture

```mermaid
flowchart LR
  CAM["IMX708 on the wrist"] --> CN["imx708_cam"]
  CN -- "1920x1080 NV12" --> SEG["segmenter<br/>YOLOv8n-seg on the BPU"]
  SEG -- "/perception/detections" --> SOR["sorter<br/>table positions, grasps"]
  ST["fr5_state<br/>arm state"] --> SOR
  SOR --> BR["fr5_bridge<br/>pick plan, checks, IK"]
  BR --> RUN["pick_run<br/>moves, watchdog"]
  MIC["USB microphone"] --> VO["voice<br/>Vosk"]
  VO -- "/voice/command" --> RUN
  RUN -- "/pick_run/event" --> SPK["speaker<br/>JBL GO 2, Bluetooth"]
  RUN -- "MoveL, gripper" --> FR5["FR5 controller<br/>+ Jodell gripper"]
  FR5 -- "state stream" --> ST
```

The RDK X5 runs the camera, the AI and every decision. The FR5 controller
executes each checked straight-line move. A pick has these steps: look, plan
again from above, open, above, down, close, lift, to the bin, release and
home. The bridge checks every step before the first move:

- the work-cell box;
- travel heights above the bin walls and the tallest object;
- the fingertips above the table;
- the controller's IK, sampled every 20 mm.

During each move the runner's watchdog stops the arm on errors, a stale
state, overspeed, path deviation or the table getting too close. Details:
[ARCHITECTURE.md](https://github.com/Spnh2000/rdk-x5-dreamkeeper/blob/main/docs/stage2/ARCHITECTURE.md).

## Results Against the Stage 2 Targets

| Metric | Target | Measured |
|--------|--------|----------|
| Segmentation rate on the BPU | ≥ 30 fps | 165 fps (model); 24 fps in the pipeline, every camera frame |
| Image to arm command | ≤ 100 ms | 33 ms camera → detections (median, p95 66 ms) |
| Grasp position error | ≤ 10 mm | two views agree within 3.4 mm (median), 28 of 31 within 5.7 mm; calibration 0.46 mm on held-out views |
| Objects in the correct bin | ≥ 80 % of 20 | preliminary: 27 of 37 attempts (73 %) not halted by a since-fixed bug or the operator; no wrong bin |
| Time per object | ≤ 20 s | 58 s (median): missed on purpose, the arm runs at low speed for safety |

Changes from the Stage 2 plan:

- **Objects:** five custom classes and four bins.
- **Control:** voice and a speaker instead of a web page; the browser view
  stays for watching.
- **Safety supervisor:** split into the bridge's checks before a move and
  the runner's watchdog during it.
- **Messages:** JSON on standard messages instead of custom ones.

## Links and Evidence

| # | Stage 3 deliverable | Evidence |
|---|---------------------|----------|
| 1 | Demo video | https://youtu.be/NpMjv79d2dc |
| 2 | Source repository | [README](https://github.com/Spnh2000/rdk-x5-dreamkeeper#readme): [Quick Start](https://github.com/Spnh2000/rdk-x5-dreamkeeper#quick-start) (clone, dependencies, launch, stop, recovery), [safety](https://github.com/Spnh2000/rdk-x5-dreamkeeper#safety), [pinned versions](https://github.com/Spnh2000/rdk-x5-dreamkeeper#software-versions), [GPL-2.0 license](https://github.com/Spnh2000/rdk-x5-dreamkeeper/blob/main/LICENSE) |
| 3 | Technical documentation | [architecture and interfaces](https://github.com/Spnh2000/rdk-x5-dreamkeeper/blob/main/docs/stage2/ARCHITECTURE.md), [calibration](https://github.com/Spnh2000/rdk-x5-dreamkeeper/blob/main/docs/stage3/camera-calibration.md), [safety, known issues, recovery](https://github.com/Spnh2000/rdk-x5-dreamkeeper/blob/main/docs/stage3/safety-and-recovery.md), [vision pipeline](https://github.com/Spnh2000/rdk-x5-dreamkeeper/blob/main/docs/stage3/sorter-node.md), [arm bridge and sorting loop](https://github.com/Spnh2000/rdk-x5-dreamkeeper/blob/main/docs/stage3/arm-bridge.md), [model training and conversion](https://github.com/Spnh2000/rdk-x5-dreamkeeper/blob/main/docs/stage3/sorter-v1-model.md), [speaker and voice](https://github.com/Spnh2000/rdk-x5-dreamkeeper/blob/main/docs/stage3/speaker.md) |
| 4 | Benchmark evidence | [benchmarks.md](https://github.com/Spnh2000/rdk-x5-dreamkeeper/blob/main/docs/stage3/benchmarks.md), [BPU log](https://github.com/Spnh2000/rdk-x5-dreamkeeper/blob/main/docs/stage3/benchmark-bpu.log) (`model_info`, `perf`, `hrut_somstatus`), [live pipeline log](https://github.com/Spnh2000/rdk-x5-dreamkeeper/blob/main/docs/stage3/benchmark-live-segmenter.log) |
| 5 | Community post | https://discord.com/channels/1300358874280230994/1565637529737105498/1583430429158154300 |

Earlier stages:

- **Stage 2:** the design
  ([proposal](https://github.com/Spnh2000/rdk-x5-dreamkeeper/blob/main/docs/stage2/PROPOSAL.md),
  [engineering plan](https://github.com/Spnh2000/rdk-x5-dreamkeeper/blob/main/docs/stage2/ENGINEERING_PLAN.md),
  [roadmap](https://github.com/Spnh2000/rdk-x5-dreamkeeper/blob/main/ROADMAP.md)).
- **Stage 1:** the IMX708 driver and YOLO on the BPU
  ([evidence](https://github.com/Spnh2000/rdk-x5-dreamkeeper#stage-1-evidence)).

## Known Limitations and Safety

**Limitations:**

- **Object classes.** The model knows only its five classes. Anything else
  on the table is not seen and is not treated as an obstacle, so the table
  is kept clear of other things.
- **One camera without depth.** Objects lie on the known table plane, with
  a known height per class.
- **Most common failure.** An object at the edge of the home view may not be
  detected again from above. The arm goes home and tries again, up to
  3 times per object.
- **Speed.** About a minute per object, against a target of 20 s: the speed
  limits are set for safety.
- **Frames.** Tool 1 and work object 1 must be active on the pendant. The
  software refuses to move or teach with any other.

**Safety:**

- **People.** An operator stands at the FR5's emergency stop whenever the
  arm is enabled. The voice command "stop" halts the arm mid-move.
- **Speeds.** The global speed is at most 25 %, each move at most 30 % of
  that, and the tool at most 350 mm/s; moves run at about 50–80 mm/s.
- **Checks before each move:** the work-cell box, the fingertips at least
  5 mm above the table, and IK with no wrist flip or singularity.
- **Watchdog during each move:** see Architecture above. It also reacts to
  a dropped object.
- **Warnings.** A beep before every move, and spoken warnings.
- **Hands off the controller.** The software never changes the mode,
  enables the arm or clears errors.
- **If the board itself failed during a move,** its watchdog could no
  longer stop the arm; the emergency stop is the backstop.
- **Repository images** show objects only. The controller's network address
  is kept out of the repository.

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
