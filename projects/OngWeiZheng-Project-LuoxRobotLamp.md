# Luox Robot Lamp

- **Participant:** Ong Wei Zheng
- **Stage completed:** 2
- **Repository:** https://github.com/weizhengong/luox-robot-lamp
- **Demo video:** Coming in Stage 3. Stage 1 evidence: https://github.com/weizhengong/luox-robot-lamp/tree/main/docs/evidence/stage1
- **Community post:** My thread in the challenge Discord (permalink to be added with the Stage 3 update)
- **License:** MIT

## Summary

People who study or work at a desk easily pick up their phone or drift onto social media and lose time. Luox is a robot desk lamp for someone who works alone at home and gets distracted easily. Its camera follows you, works out whether you're focused, slacking or away, and answers with motion instead of a notification: a quiet nod while you work, an angry shake when you pick up your phone, and a stretch when a 30-minute session ends. Holding its head stops all motion at once.

Everything runs on the RDK X5, with no cloud or PC. D-Robotics' body detection model finds you and your hands, YOLOv8 spots a phone in your hand, and an MPU6050 on the head measures where the lamp really points, because the MG946R servos can't report their position. Camera frames never leave the board.

Stage 1 is done: RDK OS 3.5.0 flashed, a microphone read through ALSA, and YOLOv8 running on the BPU. Stage 2 delivers a proposal with four measurable targets (T1–T4); an architecture with data flow, module table, compute allocation and ROS 2 graph; an engineering plan with BOM, timeline, risks and repository structure; and a roadmap through the final demo. For Stage 3 I'm building a 2-servo head first (base rotation and head tilt), with the full arm only if time allows.

## Technical Highlights

- **RDK board / image:** RDK X5 V1.0, RDK OS 3.5.0 Server (Ubuntu 22.04, ROS 2 Humble with TROS).
- **AI model and runtime:** all on the BPU. Planned: `mono2d_body_detection` (TROS) at 960 × 544 and 30 FPS, and YOLOv8 phone detection at 640 × 640 on every third frame.
- **Sensors and actuators:** OV5647 camera (MIPI CSI), MPU6050 IMU (I2C 0x68), TTP223 touch sensor (GPIO), PCA9685 servo HAT (I2C 0x40), MG946R servos.
- **ROS 2 design:** camera → body detection and `luox_phone` → `luox_focus` → `luox_behaviour` → `luox_servo`. `luox_touch` also goes straight to `luox_servo`, so a hold stops the motors without waiting on behaviour logic.
- **BPU evidence and performance:** in Stage 1, YOLOv8 ran on the BPU (`[BPU_PLAT]` log) and found scissors at 0.93 confidence. Stage 3 targets: detection at ≥ 25 FPS (T1), ≤ 150 ms from camera frame to motors (T2), a phone detected within 8 s in 9 of 10 tries (T3), and motors stopped ≤ 100 ms after a head hold (T4).

## Architecture

The data-flow diagram and ROS 2 node graph are Mermaid diagrams in [ARCHITECTURE.md](https://github.com/weizhengong/luox-robot-lamp/blob/main/docs/ARCHITECTURE.md). The camera feeds the AI models on the BPU. `luox_focus` combines their results with the IMU into a focus state, `luox_behaviour` turns that into joint goals, and `luox_servo` sends them to the PCA9685 with joint limits and slow speed ramps.

## Links and Evidence

- Stage 1 evidence: https://github.com/weizhengong/luox-robot-lamp/tree/main/docs/evidence/stage1
- Proposal: https://github.com/weizhengong/luox-robot-lamp/blob/main/docs/PROPOSAL.md
- Architecture: https://github.com/weizhengong/luox-robot-lamp/blob/main/docs/ARCHITECTURE.md
- Engineering plan: https://github.com/weizhengong/luox-robot-lamp/blob/main/docs/ENGINEERING_PLAN.md
- Roadmap: https://github.com/weizhengong/luox-robot-lamp/blob/main/ROADMAP.md
- Benchmarks: measured in Stage 3

## Known Limitations and Safety

- Holding the lamp's head stops all motion. The touch signal goes straight to the servo node, which stops on its next 20 ms tick.
- The servos move within joint limits and with slow speed ramps. With no new command for 200 ms they hold, then park slowly; on an I2C error the PWM is switched off.
- The 12 V motor supply has its own rocker switch.
- Camera frames stay on the RDK X5 and are never saved or sent.
- The MG946R servos can't report their position, so the IMU is the only check on where the head points. The lamp isn't built yet; Stage 3 will measure the targets.

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
