# RISE-X5: Rescue Intelligent Search Explorer

- **Participant:** Sarang Wankhede, DUG Sagar, India (senior guide: Vishal Kumar Bharti, [@vishal7439](https://github.com/vishal7439))
- **Stage completed:** 2 (Stage 3 in progress; demo video pending)
- **Repository:** <https://github.com/vishal7439/rise-x5> (team repository)
- **Demo video:** To be added
- **Community post:** To be added
- **License:** MIT

## Summary

After an accident or an earthquake, rescuers often enter a room without knowing who is inside. RISE-X5 is a small 3D-printed robot car designed for supervised indoor search drills. An IMX219 camera feeds YOLO11 on the RDK X5 to flag possible people, while InternVL2.5-1B can describe the scene on request. An operator uses an Android phone to watch live video, review sightings and check sensor state. A Raspberry Pi Pico 2 W handles the front distance sensor, the display and a separate motion controller. The team has brought up the camera and AI pipeline on the board, built four ROS 2 executables, and passed 13 simulated rescue checks on the RDK X5. In stationary tests, detection continued at about 30 messages per second while the vision-language model answered a question in about 28 seconds. The simulated checks do not measure real stopping distance, and the public demo video is still to be recorded. Human review is required for every detection and description.

## Technical Highlights

- **RDK board / image:** RDK X5 (4 GB), image 3.5.0, Ubuntu 22.04
- **AI model and runtime:** YOLO11 through TogetheROS `dnn_node_example`; InternVL2.5-1B through `hobot_llamacpp`
- **Sensors and actuators:** IMX219, VL53L0X, SSD1306 OLED, Raspberry Pi Pico 2 W, MX1508 with four N20 motors
- **ROS 2 design:** `pico_bridge`, `rise_brain`, `rise_vision` and `rise_vlm`
- **BPU evidence and performance:** 30.382 detection messages per second over 962 messages; BPU0 load snapshot 93%. This is a topic rate, not per-frame latency.

## Architecture

[Architecture and ROS 2 graph](https://github.com/vishal7439/rise-x5/blob/main/docs/stage2/architecture.md). The RDK X5 runs vision and ROS 2, the Pico runs local hardware, and the phone connects over Wi-Fi.

## Links and Evidence

- Stage 1: [capture summary](https://github.com/vishal7439/rise-x5/tree/main/reports/stage1)
- Stage 2: [roadmap](https://github.com/vishal7439/rise-x5/blob/main/ROADMAP.md), [proposal](https://github.com/vishal7439/rise-x5/blob/main/docs/stage2/proposal.md), [engineering plan](https://github.com/vishal7439/rise-x5/blob/main/docs/stage2/engineering_plan.md), [simulation results](https://github.com/vishal7439/rise-x5/tree/main/reports/stage2)
- Benchmarks: [measurements](https://github.com/vishal7439/rise-x5/blob/main/docs/benchmarks.md)
- Documentation: [technical notes](https://github.com/vishal7439/rise-x5/blob/main/docs/stage3/technical.md)

## Known Limitations and Safety

This is a supervised prototype for drills, not a certified rescue device. Detections can be wrong, scene descriptions were not scored against ground truth, and no stopping distance or distance accuracy has been measured. Motion tests need a clear area, an operator and a physical power cutoff.

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
