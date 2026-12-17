# Service Robot Kit for Autonomous Navigation on RDK X5

- **Participant:** Apiluck Noppkun (Bruce) · [@banh0001](https://github.com/banh0001)
- **Stage completed:** 3
- **Repository:** https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN (Stage 3 code and docs: [`stage3-launch/`](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/tree/main/stage3-launch))
- **Demo video:** https://youtu.be/MUv2hgpNYK8
  - BPU vs CPU benchmark video: https://www.youtube.com/watch?v=uJ1b2kp6LsA
  - Earlier stages: [Stage 1](https://www.youtube.com/watch?v=c4Peek3lHeY) · [Stage 2](https://youtu.be/NKrLZz1sQlU)
- **Community post:** https://discord.com/channels/1300358874280230994/1563152274644144208
- **License:** MIT for the author's code. The ESP32 firmware adapted from linorobot2_hardware is Apache-2.0. Details: [THIRD_PARTY_NOTICES.md](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage3-launch/THIRD_PARTY_NOTICES.md)

## Summary

Voice assistants rarely understand Thai well, and none can move around a home. Home robots are usually driven from apps or joysticks, which is hard for people who are not comfortable with technology, such as older family members. LULU (ลูลู่) is a service robot that anyone can control by speaking everyday Thai into their own phone browser, with no app to install. English and Chinese also work.

LULU is an indoor 4-wheel mecanum robot built on the D-Robotics RDK X5. YOLO11n runs on the RDK X5 BPU at 18.9 FPS, which is the camera's frame-rate limit. Each detection is fused with the LiDAR scan for distance, so LULU can say what it sees and how far away it is. It can also drive itself to an object it has seen: "ไปหาเก้าอี้" (go to the chair) sends a Nav2 goal 0.7 m from the remembered chair, and the camera then closes in. An ESP32 with micro-ROS runs mecanum kinematics and four wheel PID loops. The RDK X5 runs vision, the LiDAR, the EKF and telemetry. SLAM, Nav2 and the voice stack run on a host PC.

Result: 10 of the 12 measurable goals from Stage 2 were met. These include BPU throughput and latency, LiDAR distance error of 1–2 cm, Thai command recognition at 14/15, immediate stop, and more than one hour on a battery. Voice navigation reached the target in 7 of 9 real-robot trials; the other 2 were stopped by the operator. The LLM path is still too slow (p90 10.8 s). All results, including the misses, are in [RESULTS.md](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage3-launch/docs/RESULTS.md).

## Technical Highlights

- **RDK board / image:** RDK X5 · RDK OS 3.5.0 (Ubuntu 22.04) · ROS 2 Jazzy in Docker (`--net=host`). Host PC: Ubuntu 24.04 + Jazzy.
- **AI model and runtime:**
  - YOLO11n detect, 640×640 NV12, INT8 `.bin` on the BPU via `hbm_runtime`. The sha256 is identical to the RDK Model Zoo file.
  - ASR on the PC: Typhoon (Thai), Whisper-small int8 (English/Chinese).
  - Offline keyword parser, plus a Typhoon LLM agent with robot tools.
  - TTS reply on the phone.
- **Sensors and actuators:** Orbbec Astra Pro RGB 640×480 · RPLidar A1 · MPU6050 IMU · 4× encoder motors with Cytron MD10C drivers · 100 mm mecanum wheels · phone mic and speaker.
- **ROS 2 design:**
  - **RDK X5:** ESP32 (micro-ROS) → agent → `ekf_filter_node` (`/odom`) · `sllidar_node` (`/scan`) · `yolo_relay` (`/yolo/detections` with LiDAR range) · `rdk_monitor` (`/rdk/status`).
  - **PC:** `web_server`, `asr_node`, `intent_node`, `executor_node`, `behavior_node` (find / follow), `object_memory_node`, and `nav_node` (Nav2 + SLAM Toolbox).
  - `twist_mux` is the only `/cmd_vel` writer, with an e-stop lock.
  - Interfaces: [INTERFACES.md](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage3-launch/docs/INTERFACES.md).
- **BPU evidence and performance:**
  - `hrt_model_exec`: **8.86 ms · 112.7 FPS** (1 thread), 187.9 FPS (2 threads).
  - Live robot pipeline: **18.9 FPS, 23.5 ms per frame**. Board CPU **34 %**, **68–70 °C**, with LiDAR, EKF, micro-ROS and telemetry running at the same time.
  - Same board, same frames on the CPU (ONNX FP32, 8 cores): **2.3 FPS, 433 ms, 100 % CPU**.
  - The BPU and CPU detections agree at 93–100 % (IoU 0.99).

## Architecture

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontSize':'16px','fontFamily':'Arial, Helvetica, sans-serif','primaryColor':'#E3F2FD','primaryTextColor':'#1F2A44','primaryBorderColor':'#1565C0','lineColor':'#7A869A','textColor':'#1F2A44','titleColor':'#1F2A44','edgeLabelBackground':'#FFFFFF','clusterBkg':'#F5F7FA','clusterBorder':'#7A869A'}}}%%
flowchart LR
  subgraph S["Sensors"]
    MIC["Phone mic (browser)"]
    RGB["Astra Pro RGB"]
    LIDAR["RPLidar A1"]
    ODO["Encoders + MPU6050"]
  end
  subgraph AI["AI / Perception"]
    ASR["ASR on PC: Typhoon (TH) / Whisper (EN, ZH)"]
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
    SPK["TTS reply on phone"]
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

Sensors feed the AI layer: Speech is transcribed on the PC (Typhoon ASR for Thai, Whisper for English/Chinese) and then the keyword parser or LLM agent, camera frames go to YOLO on the BPU and are fused with LiDAR for distance, and wheel odometry + IMU go to the EKF and SLAM/AMCL. `intent_node` turns requests into Nav2 goals or motion primitives. `twist_mux` arbitrates all velocity sources before the ESP32 drives the wheels. PNG: [system_flow.png](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage2-build/docs/images/system_flow.png). Architecture as built, including multi-sensor timing: [stage3-launch/docs/ARCHITECTURE.md](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage3-launch/docs/ARCHITECTURE.md).

## Benchmarks

| Resolution | Model / runtime | FPS | Latency | CPU load (RDK X5) | Notes |
|---|---|---|---|---|---|
| 640×640 NV12 | YOLO11n INT8, `hrt_model_exec`, 1 thread | 112.7 | 8.86 ms | — | CPU governor `performance` |
| 640×480 camera → 640×640 | YOLO11n INT8, BPU, live robot pipeline | **18.9** | 23.5 ms | **34 %** (full robot stack), 68–70 °C | Camera-limited |
| 640×480 camera → 640×640 | YOLO11n INT8, BPU, `yolo_compare` A/B | 19.0 | 30.0 ms (14.7 ms infer) | 23 % | Same frames as the row below |
| 640×480 camera → 640×640 | YOLO11n FP32, CPU (onnxruntime, 8 threads) | 2.3 | 433 ms (401 ms infer) | 100 % | 93–100 % box agreement with the BPU |

Full table and method: [RESULTS.md §1](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage3-launch/docs/RESULTS.md#1-bpu-benchmark--yolo11n-detect-on-the-rdk-x5) · raw data: [evidence/](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/tree/main/stage3-launch/evidence)

## Links and Evidence

- **Stage 3 evidence:**
  - Demo video: https://youtu.be/MUv2hgpNYK8
  - BPU vs CPU video: https://www.youtube.com/watch?v=uJ1b2kp6LsA
  - Source code and Quick Start (clone, build, launch, stop, recovery): [stage3-launch/README.md](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage3-launch/README.md)
  - Install guides: [RDK X5](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage3-launch/docs/INSTALL_RDK.md) · [PC](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage3-launch/docs/INSTALL_PC.md) · [ESP32 firmware](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage3-launch/docs/FIRMWARE_ESP32.md)
  - Usage: [USAGE.md](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage3-launch/docs/USAGE.md)
  - Architecture as built: [ARCHITECTURE.md](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage3-launch/docs/ARCHITECTURE.md)
  - Interfaces: [INTERFACES.md](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage3-launch/docs/INTERFACES.md)
  - Calibration: [CALIBRATION.md](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage3-launch/docs/CALIBRATION.md)
  - Safety: [SAFETY.md](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage3-launch/docs/SAFETY.md)
  - Known issues and recovery: [KNOWN_ISSUES_RECOVERY.md](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage3-launch/docs/KNOWN_ISSUES_RECOVERY.md)
  - Results, goals G1–G12: [RESULTS.md](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage3-launch/docs/RESULTS.md)
  - Plan vs actual: [PLAN_VS_ACTUAL.md](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage3-launch/docs/PLAN_VS_ACTUAL.md)
  - Lessons learned: [LESSONS_LEARNED.md](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage3-launch/docs/LESSONS_LEARNED.md)
- **Benchmarks:** [RESULTS.md §1](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage3-launch/docs/RESULTS.md) · [evidence/bpu_perf.md](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage3-launch/evidence/bpu_perf.md) · [evidence/yolo_compare/](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/tree/main/stage3-launch/evidence/yolo_compare)
- **Stage 2 evidence:** [PROPOSAL.md](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage2-build/PROPOSAL.md) · [CONCEPT.md, goals G1–G12](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage2-build/docs/CONCEPT.md) · [BOM](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage2-build/docs/BOM.md)
- **Stage 1 evidence:** [stage1-ignite/](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/tree/main/stage1-ignite)

## Known Limitations and Safety

- **LLM path is slow:** p90 10.8 s against a 4 s goal. Keyword commands, such as moving, turning, stopping and finding, skip the LLM and respond in 1–2 s.
- **Small objects:** objects the LiDAR cannot see, such as a bottle below the scan plane, get a size-based distance estimate with about 20–30 % error. Objects the LiDAR does see are within 1–2 cm.
- **Network:** Nav2, SLAM and the voice stack run on a host PC over Wi-Fi. If the network drops, the ESP32 watchdog stops the wheels within 200 ms.
- **Mishearing:** ASR can mishear. One case was found where a misheard "stop" started follow-me. It is documented in [RESULTS.md](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage3-launch/docs/RESULTS.md) with a planned fix.
- **Safety layers:**
  - Firmware speed cap of about 0.25 m/s.
  - ■ STOP button and the spoken "หยุด / stop / 停" go straight to an e-stop lock in `twist_mux`, bypassing the LLM.
  - 200 ms command watchdog on the ESP32.
  - LiDAR guard at 0.35 m.
  - Hardware E-stop on the 12 V motor rail, shown at 5:12 in the demo video.

  Details: [SAFETY.md](https://github.com/banh0001/RDK-Dream-Keeper-Winter-2026-APILUCK-NOPPKUN/blob/main/stage3-launch/docs/SAFETY.md).
- **Not published:** no API keys, Wi-Fi credentials or device serials. YOLO11n (AGPL-3.0) and the D-Robotics BPU model are downloaded at install time, not redistributed.

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
