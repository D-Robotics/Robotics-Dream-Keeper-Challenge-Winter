# A Countertop AI Assistant for Everyday Chinese Cooking

- **Participant:** Linhao Zhou ([LinhaoZhou666](https://github.com/LinhaoZhou666))
- **Stage completed:** 2 — Build (system design)
- **Repository:** [RDK X5 Winter Challenge](https://github.com/LinhaoZhou666/rdk-x5-winter-challenge)
- **Demo evidence:** [Stereo camera preview][stereo] · [Live person detection on the X5][person]
- **Community post:** [My Winter Challenge thread on Discord][thread]
- **License:** No project license declared yet.

## Summary

My roommate in Germany once had trouble telling light soy sauce from dark soy sauce. It made me think about the other decisions a recipe leaves to the cook. If I have already sliced 500 g of pork and the recipe calls for 300 g, how much vinegar should I pour into the sauce?

I designed a countertop assistant for people learning to cook Chinese food. The cook can ask what goes into Kung Pao chicken or just what goes into the sauce for yuxiang pork. Once the cook chooses a dish, the assistant will use the weight of one main ingredient to calculate the quantities. For the pork sauce, I plan to use a camera to read my kitchen scale and give spoken cues as I pour. If I say the dish was too sour, the assistant should suggest less vinegar next time and let me decide.

In Stage 1, I ran a live stereo preview and detected a person on the RDK X5. In Stage 2, I designed the cooking workflow, ROS 2 interfaces and test plan. I will test the timing of the spoken stop cue by pouring water before I try it with vinegar.

## Technical Highlights

- **RDK board / image:** RDK X5 running RDKOS 3.5.0 Desktop on microSD. I connected from Windows over Wi-Fi using SSH.
- **AI model and runtime:** I ran YOLOv8n with the supplied ROS 2 Humble example on the left camera stream. For the scale, I plan to crop the display on the CPU and run a digit recognition model on the X5 BPU.
- **Sensors and actuators:** GS130W stereo camera over MIPI CSI-2, wired earphone microphone and a Bluetooth speaker for spoken prompts. The cook presses tare on a battery-powered scale and controls the pour.
- **ROS 2 design:** The scale reader will subscribe to `/image_left_raw`. The cooking guide will combine timestamped readings with voice requests, keep track of the current step and give stop cues priority over longer explanations.
- **BPU evidence and performance:** The [Stage 1 log][detector] shows person detection. I still need to measure BPU inference time and the scale update rate while the microphone is active.

## Architecture

[User workflow, data flow and ROS 2 node graph][architecture]

If a hand blocks the digits, the guide will ask the cook to pause. After the reading settles, the guide can confirm the amount. During cooking, a question or a request to repeat an instruction should leave the cook on the same step. The cook confirms when a timed step begins. Confirmed preferences are stored locally for future sessions.

## Links and Evidence

### Stage 1 — Ignite

- [x] [RDK Studio flashing result][flash] and [SSH session][ssh]
- [x] [Live views from both cameras][stereo]
- [x] [Person detection][person] and [terminal output][detector]
- [x] [Setup notes and launch commands][setup]
- [x] [Stage 1 Discord update][stage1]

### Stage 2 — Build

- [x] [Project proposal and test targets][proposal]
- [x] [System architecture and compute allocation][architecture]
- [x] [Engineering plan, hardware list and risks][plan]
- [x] [Development roadmap][roadmap]
- [x] [Stage 2 Discord update][stage2]

**Planned benchmarks.** I will compare 20 stable camera readings with the scale display, aiming for at least 18 exact matches. In 10 pours targeting 20 g of water, my goal is for at least 8 to settle between 18 and 22 g. I will measure the delay from the camera frame to the audible cue.

## Known Limitations and Safety

My scale looks blue from directly above, so I need to test an angled view with a bowl and a moving hand in the frame. The cook can read the weight aloud if the digits are unclear. Bottle labels and loose spices are later recognition experiments. The cook remains responsible for ingredient checks, heat and timing decisions. The assistant does not control the stove.

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.

[thread]: https://discord.com/channels/1300358874280230994/1580587445320159262
[flash]: https://github.com/LinhaoZhou666/rdk-x5-winter-challenge/blob/main/evidence/flash-complete.png
[ssh]: https://github.com/LinhaoZhou666/rdk-x5-winter-challenge/blob/main/evidence/ssh-camera-topics.png
[stereo]: https://github.com/LinhaoZhou666/rdk-x5-winter-challenge/blob/main/evidence/stereo-preview.png
[person]: https://github.com/LinhaoZhou666/rdk-x5-winter-challenge/blob/main/evidence/live-person.png
[detector]: https://github.com/LinhaoZhou666/rdk-x5-winter-challenge/blob/main/evidence/yolo-terminal.png
[setup]: https://github.com/LinhaoZhou666/rdk-x5-winter-challenge/blob/main/README.md
[proposal]: https://github.com/LinhaoZhou666/rdk-x5-winter-challenge/blob/main/Stage2-Proposal-EN.md
[architecture]: https://github.com/LinhaoZhou666/rdk-x5-winter-challenge/blob/main/Stage2-Architecture.md
[plan]: https://github.com/LinhaoZhou666/rdk-x5-winter-challenge/blob/main/Stage2-Engineering-Plan.md
[roadmap]: https://github.com/LinhaoZhou666/rdk-x5-winter-challenge/blob/main/ROADMAP.md
[stage1]: https://discord.com/channels/1300358874280230994/1580587445320159262/1580961750793199770
[stage2]: https://discord.com/channels/1300358874280230994/1580587445320159262/1581384290636144661
