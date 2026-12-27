# SafeHome X5

- **Participant:** Himanshu (with help from Vishal Bharti, DUG Sagar lead)
- **Stage completed:** 3
- **Repository:** https://github.com/vishal7439/safehome-x5
- **Demo video:** https://youtu.be/DadKR25cpzc
- **Community post:** Stages 1, 2 and 3 in one thread: https://discord.com/channels/1300358874280230994/1570156453887606865
- **License:** Apache-2.0 (our code)

## Summary

SafeHome X5 is a home automation system for one room, built around the RDK X5. It switches two bulbs, one white and one red, by hand sign, touch or phone app, and the white one also when somebody walks in. It is for people with busy or wet hands, for older people who find a wall switch hard to reach, and for makers who want an offline home project they can rebuild.

The room understands more than switches. Ask the app for your bottle, and the camera turns to the place where it was last seen. The code also works out from the body points which bulb an arm points at, tested in simulation so far. The room notices what people do every evening, and asks before it does the same.

An Arduino UNO with a 3.5-inch touchscreen is the face of the room: clock, month, room climate and air, weather, and two eyes that follow people. It drives the relays, and its keys keep working when the X5 stops. A camera on a printed pan-tilt head follows the person. A person always wins: the newest command pauses automatic mode for ten minutes.

## Technical Highlights

- **RDK board / image:** RDK X5 4 GB, RDK OS 3.5.0 (Ubuntu 22.04)
- **AI models and runtime,** all on the BPU: TROS `mono2d_body_detection` (960×544), `hand_lmk_detection` and `hand_gesture_detection`; YOLO11m (640×640) for things in TROS `dnn_node_example`
- **Sensors and actuators:** IMX219 camera (MIPI CSI), DHT22, MQ-135, touchscreen; two MG90S servos and a 2-channel relay module
- **ROS 2 design:** ROS 2 Humble through TROS. Ten project nodes and one launch file, plus a live page for the browser. The UNO connects over USB serial, the phone app over the home Wi-Fi
- **Sensor fusion:** people from the camera and warmth from the DHT22 decide together about the red bulb; relay reports teach the camera where the bulbs are
- **Measured for 60 minutes with everything on:** people, hands and hand signs at 30.4 FPS, 54 to 66 ms from the picture to the result, 21% of the BPU, at most 72 °C, and no program ended ([table](https://github.com/vishal7439/safehome-x5/blob/main/docs/benchmarks/2026-12-26_2254.md))
- **Camera that follows:** near the middle 89% to 91% of the time while it sees the person. The goal of 90% is not reached reliably yet ([results](https://github.com/vishal7439/safehome-x5/tree/main/docs/benchmarks))

## Architecture

The data flow, decision rules and ROS 2 graph are drawn in Mermaid in https://github.com/vishal7439/safehome-x5/blob/main/docs/architecture.md. The path runs in four steps:

1. **Sensors:** camera, touchscreen, temperature, humidity and air.
2. **AI on the BPU:** body points, hands, hand signs and things.
3. **Decision:** `home_control` for commands and automation, `home_pointing`, `home_memory` and `home_habits` for what people mean, `home_gaze` for the camera.
4. **Action:** relays and screen through the UNO; pan and tilt servos through a PCA9685 board.

## Links and Evidence

- Demo video: https://youtu.be/DadKR25cpzc
- Evidence from the running board, with the models on the BPU, all topics with their speed, and every result: https://github.com/vishal7439/safehome-x5/blob/main/docs/evidence/README.md
- Stage 1 evidence: https://github.com/vishal7439/safehome-x5#stage-1-evidence
- Quick Start, tests and results: https://github.com/vishal7439/safehome-x5#quick-start and https://github.com/vishal7439/safehome-x5#tests
- Proposal: https://github.com/vishal7439/safehome-x5/blob/main/PROPOSAL.md
- Roadmap: https://github.com/vishal7439/safehome-x5/blob/main/ROADMAP.md
- Architecture, interfaces, safety: https://github.com/vishal7439/safehome-x5/blob/main/docs/architecture.md
- Calibration: https://github.com/vishal7439/safehome-x5/blob/main/docs/calibration.md
- Known issues and recovery: https://github.com/vishal7439/safehome-x5/blob/main/docs/known-issues.md
- Phone app, with pictures of all screens: https://github.com/vishal7439/safehome-x5/blob/main/docs/app.md
- Printed stand: https://github.com/vishal7439/safehome-x5/blob/main/hardware/stand/README.md

## Known Limitations and Safety

**Limitations**

- The code can also check for fire and smoke. That model is not trained yet, so it is switched off in this build.
- An arm that points almost straight at the camera looks short in the picture. The room then says that nobody points.
- The code also understands 17 spoken sentences, tested with synthetic voices. This build has no microphone.
- The air sensor compares the room with its own cleanest air. It measures no single gas.

**Safety**

- **230 V:** the relay module and its wires belong in a closed box with a 1 A fuse, a double-pole switch and 30 mA earth-leakage protection, made and checked by a qualified electrician. In the demo video the module still lies open on the desk. Do not copy that.
- **Emergency switch:** one switch at hand height takes the power from everything.
- **Motion:** limits for pan, tilt and speed in the software, end points of the pulses, and printed end stops.
- **Repairs:** a program that crashes is back within ten seconds. When the camera stops, everything starts again, at most three times in an hour.
- SafeHome X5 is a student prototype. It does not replace a smoke alarm.

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
