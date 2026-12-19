# XiaoChu — Bilingual Chinese Cooking Assistant

- **Participant:** Linhao Zhou ([LinhaoZhou666](https://github.com/LinhaoZhou666))
- **Stage:** 3 — Launch
- **Repository:** [XiaoChu on GitHub](https://github.com/LinhaoZhou666/rdk-x5-winter-challenge)
- **Demo:** [English](https://youtu.be/VlFtFobOesE) · [Chinese](https://youtu.be/h8rdGSQt-X4)
- **Community:** [Discord project thread](https://discord.com/channels/1300358874280230994/1580587445320159262)
- **License:** Apache-2.0

## Summary

XiaoChu is a bilingual AI cooking assistant developed on the RDK X5 to make everyday Chinese cooking more accessible.

The idea came from my experience living in Germany, where I noticed that people unfamiliar with Chinese cuisine often struggle to distinguish seasonings and follow recipes.

## Main Features

- 30 built-in Chinese recipes
- English and Mandarin voice interaction
- Ingredient quantity adjustment
- Step-by-step cooking guidance and voice-controlled timers
- Personalized taste preferences
- Online AI recipe consultation via DeepSeek
- BPU-accelerated seasoning recognition

## Technical Highlights

- **Platform:** RDK X5, RDKOS 3.5.0, ROS 2 Humble and Python 3.10.
- **Computer vision:** PP-OCRv3 detection and recognition models running on the BPU via HBM Runtime.
- **Speech interaction:** Silero VAD, SenseVoice-Small INT8 and Matcha/Vocos running locally on the CPU.
- **Hardware:** GS130W stereo camera, microphone and Bluetooth speaker.
- **Recognition stability:** Local keyword matching and multi-frame confirmation.
- **System communication:** ROS 2 image stream and local Unix socket communication between the vision and voice services.

## Architecture

```mermaid
flowchart LR
    subgraph Voice["Voice Interaction"]
        A[Microphone] --> B[Local VAD and ASR]
    end

    subgraph Vision["Visual Recognition"]
        C[GS130W Camera] --> D[ROS 2 Image Stream]
        D --> E[Image Preprocessing]
        E --> F[BPU PP-OCRv3]
        F --> G[Seasoning Matching and Voting]
    end

    B --> H[Voice Controller]
    G -->|Local Unix Socket| H

    subgraph Cooking["Cooking Intelligence"]
        I[30 Local Recipes]
        J[Quantity Calculation and Cooking Guidance]
        K[Optional DeepSeek API]
        I --> J
    end

    H <--> J
    H <--> K
    H --> L[Local TTS]
    L --> M[Speaker]

    classDef voice fill:#dbeafe,stroke:#2563eb,color:#172554
    classDef vision fill:#dcfce7,stroke:#16a34a,color:#14532d
    classDef cooking fill:#fef3c7,stroke:#d97706,color:#78350f
    classDef control fill:#f3e8ff,stroke:#9333ea,color:#581c87

    class A,B,L,M voice
    class C,D,E,F,G vision
    class I,J,K cooking
    class H control
```

## Performance

| Metric | Recorded Result |
|---|---:|
| Mean camera capture rate | 16.14 FPS |
| Mean reported OCR pipeline latency | 931.8 ms |
| Mean BPU utilization | 31.8% |
| Mean English voice response time | 2.30 s |
| Mean Chinese voice response time | 2.56 s |
| Bilingual recipe workflow tests passed | 60 |
| Seasoning recognition rule tests passed | 17 |

Performance figures are based on recorded operation on the RDK X5. The functional tests were conducted offline. Detailed measurements and testing limitations are included in the benchmark report.

## Project Progress

### Stage 1 — Ignite

- [Board setup and camera preview](https://github.com/LinhaoZhou666/rdk-x5-winter-challenge/blob/main/evidence/stereo-preview.png)
- [Live person detection](https://github.com/LinhaoZhou666/rdk-x5-winter-challenge/blob/main/evidence/live-person.png)

### Stage 2 — Build

- [Project proposal](https://github.com/LinhaoZhou666/rdk-x5-winter-challenge/blob/main/Stage2-Proposal-EN.md)
- [System architecture](https://github.com/LinhaoZhou666/rdk-x5-winter-challenge/blob/main/Stage2-Architecture.md)
- [Engineering plan](https://github.com/LinhaoZhou666/rdk-x5-winter-challenge/blob/main/Stage2-Engineering-Plan.md)

### Stage 3 — Launch

- [Final source code](https://github.com/LinhaoZhou666/rdk-x5-winter-challenge/tree/main/XiaoChu_Stage3)
- [Technical documentation and Quick Start](https://github.com/LinhaoZhou666/rdk-x5-winter-challenge/tree/main/XiaoChu_Stage3/docs)
- [Benchmark and test evidence](https://github.com/LinhaoZhou666/rdk-x5-winter-challenge/tree/main/XiaoChu_Stage3/evidence)

## Limitations

Automatic weighing was explored during development but was not integrated into the final prototype. XiaoChu provides cooking guidance, while physical cooking operations remain under the user's control.

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
