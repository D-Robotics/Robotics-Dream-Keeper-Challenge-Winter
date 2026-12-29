# Home Court Robot

- **Participant:** Shu
- **Stage:** 3 submission (partial live verification)
- **Repository:** https://github.com/shoujiki-panman/rdk-x5-home-court-robot/tree/stage3
- **Demo video:** https://github.com/shoujiki-panman/rdk-x5-home-court-robot/releases/tag/stage3-showcase-2026-12-29 (3:05, 50 s partial real-device footage + clearly marked original game slides; audio removed)
- **Community post:** https://discord.com/channels/1300358874280230994/1566820028366585957 (Stage 3 update posted 29 Dec)
- **License:** MIT (code); see NOTICE for images, voices and third-party parts

## Summary

Home Court Robot extends an existing three-round family debate game into the physical world. Tanukichi, the host, appears on a tabletop StackChan, while the PC keeps the original game, lawyers, and judge. An RDK X5 runs the body detection and face-landmark pipelines simultaneously, providing local visual cues about the seats. Face boxes remain useful for gaze when the distance prevents landmark output.

The participant confirmed that the robot turned toward the detected person on the real device: the game supplies whose turn it is, and the RDK's recent face observations guide the host's gaze. Optional early hints use changes in observable landmarks and quiet time, never a judgment about guilt, truth, or emotions. After six turns the existing deterministic scoring chooses the winner. The host's display is designed to show score, winner, and the harmless penalty roulette. The latest gaze, hint, scoring, music and result-display changes passed synthetic tests. The live filming attempt ended partway; full game completion and audible music changes have not been verified. The Mac produces the existing game's dialogue and audio; this is not an entirely screenless or offline dialogue system.

## Technical Highlights

- **RDK board / image:** RDK X5, RDK OS 3.5.0, TogetheROS.Bot Humble
- **AI models on the BPU:** `multitask_body_head_face_hand_kps_960x544`, `faceLandmark106pts`
- **BPU evidence and performance:** additional raw 60 s run saved as `benchmark-20261229-181931.json`: 901 body and 900 face results (15.0/s each), longest gaps 89/91 ms, CPU 14.7%, BPU 8.0%. Body inference median 10.0 ms, p95 15.0 ms; face inference zeros are not valid latency measurements. The run was labelled during a trial by the launcher, actual overlap should be corroborated by the demo ([benchmark](https://github.com/shoujiki-panman/rdk-x5-home-court-robot/blob/stage3/docs/stage3/benchmark.md)).
- **Visual cue logic:** recent detected seat plus the current game turn; optional hint from visual-change and silence cues, never used to score.
- **Sensors and actuators:** USB camera on the RDK X5, standing apart between the players; microphone on the Mac; StackChan (K151) on the table on its own, with its head motor, display and touch sensor
- **ROS 2:** camera, codec, two inference nodes and `court_eyes`; game cues on `/court/judge_cue`

## Architecture

[Data flow and interfaces](https://github.com/shoujiki-panman/rdk-x5-home-court-robot/blob/stage3/docs/stage3/technical-guide.md#architecture)

USB camera → RDK X5 body and face inference pipelines → local seat observations → Mac game → RDK signed UDP → StackChan head and display. The RDK camera images stay on the board; dialogue is handled by the existing Mac game.

## Links and Evidence

- Quick Start: https://github.com/shoujiki-panman/rdk-x5-home-court-robot/tree/stage3#quick-start
- Technical guide: https://github.com/shoujiki-panman/rdk-x5-home-court-robot/blob/stage3/docs/stage3/technical-guide.md
- Benchmark: https://github.com/shoujiki-panman/rdk-x5-home-court-robot/blob/stage3/docs/stage3/benchmark.md
- [Stage 1](https://github.com/shoujiki-panman/rdk-x5-home-court-robot/blob/main/docs/stage1/README.md) · [Stage 2](https://github.com/shoujiki-panman/rdk-x5-home-court-robot/blob/main/docs/stage2/proposal.md)

## Known Limitations and Safety

The participant observed the head movement in the real filming trial. The latest game fixes passed automated tests; a complete live run has not been verified. The demo uses partial hardware footage and separately identified original game presentation material, not an uninterrupted successful game. The robot is limp until its head is touched. Another touch, or 1.2 s without a signed command, releases the motors. Only the stationary head moves; the earlier trial used 16° to each side. The new firmware is configured for 40° to each side and 25° upward; actual maximum angle is not measured. The dialogue needs the internet and speaks Japanese. The Stage 2 plan changed: the judge no longer walks, the printed body and the judge's chair are not in this version, and recognising objects as evidence is not in this version.

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
