# Milo (SpotMicro-Plant): Crop-Inspecting Quadruped

- **Participant:** Ayesha Qureshi
- **Stage completed:** 3
- **Repository:** https://github.com/ayeshaq27/SpotMicro-Plant
- **Demo video:** https://youtu.be/ck6mrfsxZyk
- **Community post:** [Stage 3 final post on Discord](https://discord.com/channels/1300358874280230994/1562841654505898034/1586891796888162460) · [Stage 2 update on Discord](https://discord.com/channels/1300358874280230994/1562841654505898034/1575735652274929674) · [Stage 1 update on Discord](https://discord.com/channels/1300358874280230994/1562841654505898034/1569480691559694438)
- **License:** MIT

## Summary

I'm building a robot dog for farmers in Sindh, Pakistan. Many smallholder farms there grow several crops side by side, and a diseased plant or a pest outbreak can spread before anyone catches it. My goal is a low-cost SpotMicro quadruped that walks between the rows, looks at the plants with a stereo camera, and tells the farmer what it found as a voice message in their own language, using Uplift AI's Pakistani-language voice technology.

Stage 3 is where the plan became Milo. He walks along a crop row, stops about 40 cm from a pink flag, turns to the plant, and watches the leaf for 35 seconds while a 38-class disease model runs on the BPU. The diagnosis goes over ROS 2 to an alert node, which sends the farmer a WhatsApp photo, a message in Urdu and English, and an Urdu voice note. Then he turns back to the row. In my demo run he took 71 looks at the leaf, and the average was grape black rot at 84%, which was correct. The hardest part was the walk: loose servo horn screws kept throwing off his balance, until I reprinted the shoulder joints with screw holes, used threadlock and lowered his crouch.

## What changed from the Stage 2 plan

| Stage 2 plan | What I built |
|---|---|
| YOLOv8n leaf detector, then a disease classifier | OpenCV finds the leaf photo, then a ResNet18 classifier runs on the BPU |
| 13 ROS 2 nodes with custom messages | 3 nodes (demo, farmer alert, monitor) using standard messages. The walking loop stays in one process |
| Under 250 ms from camera to diagnosis | About half a second per look. One BPU inference takes 2.8–2.9 ms in the demo, and the rest is finding and cleaning up the leaf photo |
| Stereo depth | Not used. Flag distance comes from its size in the picture |
| I steer him between plants | He walks to the flag and turns by himself. The demo has one plant |

## How I got here (Stages 1 and 2)

Stage 1 was about giving the dog a brain. This was my first time flashing a board, and I learn best by building, so a lot of this stage was figuring things out as they broke. I flashed RDKOS 3.5.0 with RDK Studio, got the X5 online, and SSH'd in from my Mac. Then I brought up the RDK Stereo Camera GS130W over MIPI with the `mipi_cam` ROS 2 node, and ran YOLOv8n on the BPU straight from the live feed. Seeing the first "laptop" box pop up in my browser was the moment it all felt real.

Most of my time went into debugging. The camera kept failing with "capture init failure" until I realized the ribbon cables were in upside down: the GS130W wants its contacts facing away from the camera's board, the opposite of its sibling, the GS130WI. The YOLO demo then crashed with a VSE error until I dropped the resolution to 640×480. And when RDK Studio couldn't set up the USB connection, I configured my Mac's network adapter by hand. It's all written up in my repo so the next person can skip the headaches.

Next up: a model that recognizes crops instead of laptops, and teaching the dog to walk.

Stage 2 turned that into a plan I can build. My [proposal](https://github.com/ayeshaq27/SpotMicro-Plant/blob/main/stage2/PROPOSAL.md) sets measurable Stage 3 targets, like at least 15 FPS on the BPU and under 250 ms from camera to diagnosis. It lays out a two-stage plant model (a YOLOv8n leaf detector trained on PlantDoc, then a 38-class PlantVillage disease classifier), a 13-node ROS 2 graph where the walking loop gets its own real-time CPU core, and a BOM of about CAD $1,123 that is already fully bought. My [roadmap](https://github.com/ayeshaq27/SpotMicro-Plant/blob/main/stage2/ROADMAP.md) takes it to the Dec 15 demo in three weeks, and the top five risks each have a trigger and a fallback.

## Technical Highlights

- **RDK board / image:** RDK X5 (8GB), RDKOS 3.5.0, TogetheROS (ROS 2 Humble), `tros-humble-mipi-cam` 2.5.2
- **AI model and runtime:** *Stage 3:* ResNet18, 38 PlantVillage classes, 160×160 input, INT8 `.bin` on the BPU through `hobot_dnn`. 99.2% top-1 on the PlantVillage validation split. *Stage 1:* YOLOv8n (`yolov8_640x640_nv12.bin`, pretrained on COCO, 80 classes), run with `dnn_node_example` on the BPU.
- **Sensors and actuators:** RDK Stereo Camera GS130W (dual SC132GS global-shutter sensors, 1280×1088 per camera) over MIPI CSI-2. 12× DS3225 servos on 2× PCA9685 (I2C), a GY-521 MPU6050 IMU and a 16×2 status LCD, powered by a 2S LiPo through three buck converters.
- **ROS 2 design:** *Stage 3:* `/milo_demo` publishes `/milo/status` and `/milo/diagnosis`. `/farmer_alert` listens for the diagnosis, messages the farmer and publishes `/milo/alert_result`. `/milo_monitor` prints all three topics. *Stage 1:* `mipi_cam` publishes frames over shared memory (`/hbmem_img`). `dnn_node_example` subscribes, runs YOLOv8n on the BPU, and publishes detections on `hobot_dnn_detection`. `hobot_codec` encodes frames to JPEG (`/image`), and `websocket` combines the images and detections for the browser view.
- **BPU evidence and performance:** 2.59 ms average and 385 FPS over 200 frames ([`hrt_model_exec perf` output](https://github.com/ayeshaq27/SpotMicro-Plant/blob/main/stage3/evidence/bpu_perf.txt)), and 2.8–2.9 ms per inference in the live demo. A full look, with finding the leaf and two inferences, runs about twice a second. Walking (50 Hz) and flag detection run at the same time, and so do live inference and the browser camera view.

## Architecture

```mermaid
flowchart LR
    CAM[GS130W camera] --> FLAG[Flag detector<br/>OpenCV]
    CAM --> LEAF[Leaf photo finder<br/>OpenCV]
    LEAF --> MODEL[ResNet18 INT8<br/>on the BPU]
    FLAG --> DEMO["/milo_demo<br/>ROS 2 node"]
    MODEL --> DEMO
    IMU[MPU6050 IMU] --> GAIT[Walk and turn<br/>IK, 50 Hz]
    DEMO --> GAIT --> SERVOS[2x PCA9685<br/>12 servos]
    DEMO --> LCD[16x2 LCD]
    DEMO -->|"/milo/diagnosis"| ALERT["/farmer_alert<br/>ROS 2 node"]
    ALERT -->|"/milo/alert_result"| DEMO
    ALERT --> WA[WhatsApp photo, message<br/>and Uplift AI voice note]
```

The camera feeds the flag detector while Milo walks, and the plant model once he faces the leaf. The walking loop never waits for ROS 2 or the AI. The full diagram, topics and settings are in the [technical doc](https://github.com/ayeshaq27/SpotMicro-Plant/blob/main/stage3/TECHNICAL.md).

The Stage 2 architecture (system flow, state machine, power and I2C, and the ROS 2 node graph) is in my [proposal](https://github.com/ayeshaq27/SpotMicro-Plant/blob/main/stage2/PROPOSAL.md#2-ai-system-architecture), with diagrams in [stage2/docs/images](https://github.com/ayeshaq27/SpotMicro-Plant/tree/main/stage2/docs/images).

## Links and Evidence

- Stage 3 deliverables:
  - Demo video: https://youtu.be/ck6mrfsxZyk
  - Code: https://github.com/ayeshaq27/SpotMicro-Plant/tree/main/stage3/code
  - Technical documentation: https://github.com/ayeshaq27/SpotMicro-Plant/blob/main/stage3/TECHNICAL.md
  - Benchmark table: https://github.com/ayeshaq27/SpotMicro-Plant#benchmarks
  - BPU proof: https://github.com/ayeshaq27/SpotMicro-Plant/blob/main/stage3/evidence/bpu_perf.txt
  - Quick start, stop and safe shutdown: https://github.com/ayeshaq27/SpotMicro-Plant#quick-start
  - 3D print files: https://github.com/ayeshaq27/SpotMicro-Plant/tree/main/hardware
- Stage 2 deliverables:
  - Proposal: https://github.com/ayeshaq27/SpotMicro-Plant/blob/main/stage2/PROPOSAL.md
  - Architecture: https://github.com/ayeshaq27/SpotMicro-Plant/blob/main/stage2/PROPOSAL.md#2-ai-system-architecture
  - Engineering plan (BOM, timeline, risks, repo structure): https://github.com/ayeshaq27/SpotMicro-Plant/blob/main/stage2/PROPOSAL.md#3-engineering-plan
  - Roadmap: https://github.com/ayeshaq27/SpotMicro-Plant/blob/main/stage2/ROADMAP.md
- Stage 1 evidence: [stage1/evidence](https://github.com/ayeshaq27/SpotMicro-Plant/tree/main/stage1/evidence) (flash + SSH, stereo camera feed, YOLO detection)
- Documentation: [README](https://github.com/ayeshaq27/SpotMicro-Plant/blob/main/README.md) (setup, commands, dependencies, troubleshooting) and [stereo camera bring-up notes](https://github.com/ayeshaq27/SpotMicro-Plant/blob/main/docs/camera-setup.md)

## Known Limitations and Safety

- **Printed photos only.** I had no farm to test on in winter, so the demo uses printed leaf photos. Milo hasn't been tested on live plants.
- **Some prints fool the model.** Home prints of potato early blight and corn common rust were read as late blight and gray leaf spot. Averaging many looks and an 80% cutoff help, but don't fix it.
- **Tuned for a wood floor**, with no-skid pads on all four feet. Other floors will need new settings.
- **Servo horn screws must stay tight.** Even one slightly loose screw upsets the whole walk, so I check them before each session.
- **Motion safety:** every servo command is limited, Milo stops and stands if he tilts past 25° or loses the camera while walking, Ctrl+C glides him back to standing, and the rocker switch cuts the battery to everything.
- No Wi-Fi passwords, tokens, or device serials are published. A bystander's face in the Stage 1 YOLO screenshot is blurred.

## Credits

- Original body design: [Spotmicro - robot dog](https://www.thingiverse.com/thing:3445283) by Deok-yeon Kim (KDY0523), Creative Commons Attribution
- Walking gait reference: [spotMicro](https://github.com/mike4192/spotMicro) by Mike (mike4192), MIT License
- Training data: PlantVillage dataset

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
