# Service Robot Kit for Autonomous Navigation on RDK X5

- **Participant:** Apiluck Noppkun (Bruce) · [@banh0001](https://github.com/banh0001)
- **Stage completed:** 2
- **Repository:** https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN
- **Demo video:**
- Stage 1 video: https://www.youtube.com/watch?v=c4Peek3lHeY ·
- Stage 2 evidence: https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage2-build/PROPOSAL.md —
- Stage 2 video: [https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage2-build/PROPOSAL.md](https://youtu.be/NKrLZz1sQlU) —
- Stage 3 demo video planned for 2026-12-10
- **Community post:** https://discord.com/channels/1300358874280230994/1563152274644144208
- **License:** MIT

## Summary

Voice assistants rarely understand Thai well, and none can move around a home. Home robots are usually driven from apps or joysticks, which is hard for people who are not comfortable with technology, such as older family members. LULU (ลูลู่) is a service robot that anyone can control by speaking everyday Thai into their own phone browser, with no app to install.

LULU is an indoor 4-wheel mecanum robot built on the D-Robotics RDK X5. Users hold a button and say "เดินหน้าหนึ่งเมตร" (forward one metre), "ไปห้องครัว" (go to the kitchen) or "เห็นอะไรบ้าง" (what do you see?). It drives to named places on a saved map with Nav2 and answers in Thai voice and text. YOLO11n runs on the RDK X5 BPU, and each detection is fused with the RPLidar A1 scan, so LULU can say how many metres away each person or object is.

An ESP32 with micro-ROS runs mecanum inverse kinematics and four PID wheel loops at 50 Hz. The RDK X5 runs the micro-ROS agent, EKF, LiDAR driver, vision bridge and live telemetry in a ROS 2 Jazzy container. Nav2, SLAM Toolbox and the voice/web stack run on a host PC. Thai ASR and an LLM agent with robot tools use the Typhoon API, and an offline keyword parser keeps core commands working without the Internet.

Current result: the robot base, BPU vision (9.6 FPS, 26–35 ms per frame), distance fusion and the Thai voice interface already work. Stage 2 delivers the full design: concept with 12 measurable goals, architecture, compute allocation, BOM, a day-by-day roadmap and five risks with pivot triggers. Stage 3 targets voice navigation to saved places on the real robot.

## Technical Highlights

- **RDK board / image:** RDK X5 · RDK OS 3.5.0 (Ubuntu 22.04) · ROS 2 Jazzy in Docker (`lulugang:jazzy`, `--net=host`); host PC Ubuntu 24.04 + Jazzy
- **AI model and runtime:** YOLO11n detect, 640×640, NV12, INT8 `.bin` on the BPU via `hbm_runtime` (80 COCO classes, Thai labels) · Typhoon Thai ASR + LLM with function calling (cloud) · offline Thai keyword parser · Thai TTS (gTTS / MMS-TTS-tha)
- **Sensors and actuators:** Orbbec Astra Pro RGB 640×480 · RPLidar A1 (~10 Hz) · MPU6050 IMU · 4× IG32E-100K encoder motors with Cytron MD10C drivers · 100 mm mecanum wheels · phone mic/speaker
- **ROS 2 design:** ESP32 `lulu_robot_base_node` → micro-ROS agent → `ekf_filter_node` (`/odom`) · `sllidar_node` (`/scan`) · `yolo_bpu_relay` (`/yolo/detections`, `vision_msgs/Detection2DArray`) · `rdk_monitor` (`/rdk/status`) on the RDK X5; `web_server`, `asr_node`, `intent_node`, `tts_node`, `executor_node`, `nav_node` (NavigateToPose action) + Nav2 + SLAM Toolbox on the PC; `twist_mux` is the only `/cmd_vel` writer (joystick > keyboard > voice > follow > Nav2, plus e-stop lock). Full interface table: [ARCHITECTURE.md §5](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage2-build/docs/ARCHITECTURE.md#5-ros-2-node-graph)
- **BPU evidence and performance:** YOLO11n on BPU **9.6 FPS, 26–35 ms/frame**; RDK X5 with the full robot stack idle **CPU ≈ 13 %, 57 °C**; `/odom` ≈ 40 Hz, `/scan` ≈ 10 Hz. BPU/CPU load, temperature and FPS are shown live on the phone (`/rdk/status`).

## Architecture

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontSize':'16px','fontFamily':'Arial, Helvetica, sans-serif','primaryColor':'#E3F2FD','primaryTextColor':'#1F2A44','primaryBorderColor':'#1565C0','lineColor':'#7A869A','textColor':'#1F2A44','titleColor':'#1F2A44','edgeLabelBackground':'#FFFFFF','clusterBkg':'#F5F7FA','clusterBorder':'#7A869A'}}}%%
flowchart LR
  subgraph S["Sensors"]
    MIC["Phone mic"]
    RGB["Astra Pro RGB"]
    LIDAR["RPLidar A1"]
    ODO["Encoders + MPU6050"]
  end
  subgraph AI["AI / Perception"]
    ASR["Thai ASR (cloud)"]
    NLU["Keyword parser / LLM agent"]
    YOLO["YOLO11n on BPU"]
    FUSE["Camera + LiDAR range"]
    LOC["EKF + SLAM / AMCL"]
  end
  subgraph P["Planning / State"]
    INT["intent_node"]
    NAV["Nav2"]
    MOT["Motion primitives"]
    MUX["twist_mux + e-stop"]
  end
  subgraph A["Actuators"]
    ESP["ESP32 IK + PID"]
    WHL["4x mecanum wheels"]
    SPK["Thai TTS on phone"]
  end
  MIC --> ASR --> NLU --> INT
  RGB --> YOLO --> FUSE --> INT
  LIDAR --> FUSE
  LIDAR --> LOC
  ODO --> LOC --> NAV
  INT --> NAV --> MUX
  INT --> MOT --> MUX
  MUX --> ESP --> WHL
  INT --> SPK

  classDef sen fill:#BBDEFB,stroke:#1565C0,stroke-width:2px,color:#1F2A44
  classDef ai  fill:#E1BEE7,stroke:#6A1B9A,stroke-width:2px,color:#1F2A44
  classDef pln fill:#FFE0B2,stroke:#E65100,stroke-width:2px,color:#1F2A44
  classDef act fill:#C8E6C9,stroke:#2E7D32,stroke-width:2px,color:#1F2A44
  classDef pwr fill:#FFF59D,stroke:#F9A825,stroke-width:2px,color:#1F2A44
  classDef ext fill:#B2EBF2,stroke:#00838F,stroke-width:2px,color:#1F2A44
  class MIC,RGB,LIDAR,ODO sen
  class ASR,NLU,YOLO,FUSE,LOC ai
  class INT,NAV,MOT,MUX pln
  class ESP,WHL,SPK act
  style S fill:#E3F2FD,stroke:#1565C0,color:#0D47A1,stroke-width:2px
  style AI fill:#F3E5F5,stroke:#6A1B9A,color:#4A148C,stroke-width:2px
  style P fill:#FFF3E0,stroke:#E65100,color:#BF360C,stroke-width:2px
  style A fill:#E8F5E9,stroke:#2E7D32,color:#1B5E20,stroke-width:2px
  linkStyle default stroke:#7A869A,stroke-width:2px
```

Sensors feed the AI layer: Thai speech goes to the cloud ASR and then the keyword parser or LLM agent, camera frames go to YOLO on the BPU and are fused with LiDAR for distance, and wheel odometry + IMU go to the EKF and SLAM/AMCL. `intent_node` turns requests into Nav2 goals or motion primitives. `twist_mux` arbitrates all velocity sources before the ESP32 drives the wheels. PNG: [system_flow.png](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage2-build/docs/images/system_flow.png). Hardware topology, detailed flow and the full ROS 2 graph: [ARCHITECTURE.md](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage2-build/docs/ARCHITECTURE.md).

## Benchmarks

| Resolution | Model | FPS | Inference latency | CPU load (RDK X5) | BPU load |
|---|---|---|---|---|---|
| 640×480 camera → 640×640 input | YOLO11n detect, INT8, NV12 | 9.6 | 26–35 ms | ≈ 13 % (stack idle); full-demo value measured on 2026-12-08 | 25–45 % expected; measured on 2026-12-08 |

## Links and Evidence

- Stage 2 evidence:
  - Proposal (Challenges 1–3): https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage2-build/PROPOSAL.md
  - Concept and measurable goals: https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage2-build/docs/CONCEPT.md
  - Architecture (flow, modules, compute, ROS 2 graph, core-affinity table): https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage2-build/docs/ARCHITECTURE.md
  - BOM: https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage2-build/docs/BOM.md
  - Roadmap: https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage2-build/ROADMAP.md
  - Risks: https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage2-build/docs/RISKS.md
  - Project structure: https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage2-build/docs/PROJECT_STRUCTURE.md
  - Diagrams (PNG): https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/tree/main/stage2-build/docs/images
- Stage 1 evidence:
  - Screenshots A, B, C: https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/tree/main/stage1-ignite/images
  - Logs and raw images: https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/tree/main/stage1-ignite/evidence
  - Guide: https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage1-ignite/README.md
- Benchmarks: table above; full-demo CPU/BPU load to be added on 2026-12-08

## Known Limitations and Safety

- Navigation (Nav2 + SLAM) was tuned on an earlier mecanum base and in simulation; it is not yet verified on LULU. Fallback if fewer than 6/10 runs succeed by 12-06: two short waypoints, then voice motion primitives.
- Distance is camera bearing + LiDAR (the Astra depth stream is not used yet) and is not yet calibrated. Objects outside the LiDAR plane use a coarse size-based estimate.
- Thai ASR and the LLM need Internet; without it only keyword commands and typed input work.
- Nav2/SLAM and the voice stack run on a host PC over Wi-Fi, so a network drop stops navigation (the robot halts safely).
- Safety: speed capped in firmware at ≈ 0.25 m/s; STOP button and the word "หยุด" override every source through twist_mux with an e-stop lock; ESP32 stops the motors if no command arrives for 200 ms; LiDAR guard blocks forward motion under 0.35 m; hardware E-stop on the 12 V motor rail.
- No API keys, Wi-Fi credentials or device serials are published. YOLO11n is AGPL-3.0 (Ultralytics) and D-Robotics samples/models are referenced, not redistributed.

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
