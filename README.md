<div align="center">

# Robotics Dream Keeper Challenge — 2026 Winter

<a href="https://d-robotics.github.io/Robotics-Dream-Keeper-Challenge-Winter/"><img src="./assets/poster.png" alt="Robotics Dream Keeper Challenge 2026 Winter" width="720"/></a>

### [See live progress and all projects →](https://d-robotics.github.io/Robotics-Dream-Keeper-Challenge-Winter/)

**Power on. Build. Launch your intelligent robot on RDK X5.**

Registration opens **September 30, 2026** · Final submissions close **December 28, 2026, 23:59 AoE** · Show & Tell **January 14, 2027**

</div>


## Overview

The **Robotics Dream Keeper Challenge** is a **staged, hands-on robotics program** built around real hardware and production-style delivery. Participants progress from first boot on **D-Robotics RDK X5** to a **complete, demo-ready AI / robotics project** with ROS 2 integration, accelerated inference, and community visibility.

Each stage has a suggested milestone window, but submissions can **roll flexibly** across the full program period. **Complete all 3 stages by December 28, 2026, 23:59 AoE** to be considered as having finished the full program.

**Why join:** You gain structured milestones, **embedded Online Bootcamp** sessions, **weekly office hours / Q&A**, and direct **RDK technical support** from the ecosystem team. You improve system design and on-device AI skills, earn **titles, badges, and awards**, and connect with the global **RDK developer community**.

---

## How It Works

| Stage | Window | Goal | Details |
|---|---|---|---|
| **Registration** | **Sep 30–Oct 31, 2026** | Complete onboarding, join the challenge community, and activate RDK Studio. | [Registration](#registration) |
| **Stage 1 — Ignite** | **Nov 1–10, 2026** | Power on your AI robot's brain: board bring-up, sensors, and a first on-device AI task. | [Stage 1](./stages/stage1-ignite.md) |
| **Stage 2 — Build** | **Nov 11–26, 2026** | Design your intelligent robot: concept, architecture, compute plan, and roadmap. | [Stage 2](./stages/stage2-build.md) |
| **Stage 3 — Launch** | **Nov 27–Dec 28, 2026 (AoE)** | Bring the system to life with integrated hardware, BPU-accelerated inference, and a public demo. | [Stage 3](./stages/stage3-launch.md) |
| **Judging** | **Dec 30, 2026–Jan 10, 2027** | Review eligible submissions and feature candidate projects. | [Timeline](./TIMELINE.md) |
| **Show & Tell / Awards** | **Jan 14, 2027** | Announce winners and celebrate the Winter cohort. | [Timeline](./TIMELINE.md) |

Submissions close at **23:59 AoE** (Anywhere on Earth, UTC−12) on the last day of a stage. For Stage 3, that is 11:59 UTC on December 29.

See the full participant schedule in **[TIMELINE.md](./TIMELINE.md)**.

---

## Previous Season Inspiration

New participants can use the **2026 Summer Challenge** as a reference for submission quality, project scope, and the three-stage progression:

- [2026 Summer Challenge repository](https://github.com/D-Robotics/Robotics-Dream-Keeper-Challenge)
- [2026 Summer project wall](https://github.com/D-Robotics/Robotics-Dream-Keeper-Challenge/blob/develop/SHOWCASE.md)
- [Summer Stage 1 — Ignite](https://github.com/D-Robotics/Robotics-Dream-Keeper-Challenge/blob/develop/stages/stage1-ignite.md)
- [Summer Stage 2 — Build](https://github.com/D-Robotics/Robotics-Dream-Keeper-Challenge/blob/develop/stages/stage2-build.md)
- [Summer Stage 3 — Launch](https://github.com/D-Robotics/Robotics-Dream-Keeper-Challenge/blob/develop/stages/stage3-launch.md)

These are references, not Winter submissions. Winter participants must follow the dates and requirements in this repository.

---

## Registration

Complete all onboarding steps to unlock Stage 1 and program support:

1. **Submit the application form:** https://forms.gle/ojG5pRmWXMsM27Vb9
2. **Join the official Discord challenge channel:** https://discord.gg/ydVxBpz3vP
3. **Post a short self-introduction** in your personal Discord forum thread.
4. **Install and activate RDK Studio:** https://developer.d-robotics.cc/en/rdkstudio

Eligible registered participants enter a draw for one of **three RDK stereo cameras**. Final eligibility and shipping terms will be announced by the organizers.

---

## How to Participate

1. Create your own public GitHub repository for code, logs, designs, and experiments.
2. Complete the challenges for the current stage and collect the required evidence.
3. Update your personal Discord challenge thread with links to each stage deliverable.
4. Submit one project showcase document to this official repository by opening a Pull Request that adds a file under [`projects/`](./projects/).

- [Project submission template](./projects/README.md)
- [Step-by-step Pull Request guide](./docs/github-pr-guide.md)
- [RDK X5 challenge guide](./docs/rdk-guide.md)
- [Frequently asked questions](./docs/faq.md)

> Participant source code stays in the participant's own repository. This repository accepts project showcase documents, not full project codebases.

---

## Titles, Rewards, and Awards

- **Stage titles:** RDK Explorer → RDK Builder → RDK Creator.
- **Community recognition:** RDK Advocator.
- **Special awards:** TOP Voice Award and TOP Creator Award.

Eligibility, judging dimensions, rewards, and distribution timing are documented in **[awards.md](./awards.md)**.

---

## Learning and Technical Resources

- [D-Robotics documentation](https://developer.d-robotics.cc/en/documentation)
- [RDK course demos](https://d-robotics.github.io/rdk-course-demos/)
- [RDK Model Zoo](https://github.com/D-Robotics/rdk_model_zoo)
- [RDK Studio](https://developer.d-robotics.cc/en/rdkstudio)
- [D-Robotics GitHub organization](https://github.com/D-Robotics)
- [2026 Summer Challenge archive](https://github.com/D-Robotics/Robotics-Dream-Keeper-Challenge)

---

## Support

| Channel | Link / Contact |
|---|---|
| **Discord challenge channel** | https://discord.gg/ydVxBpz3vP |
| **Program contact** | `developer@d-robotics.cc` |
| **Issues** | Use this repository for repository, rules, and submission questions after publication |
| **Technical samples** | [rdk-course-demos](https://github.com/D-Robotics/rdk-course-demos) · [rdk_model_zoo](https://github.com/D-Robotics/rdk_model_zoo) |

---

## Copyright and Submissions

- Showcase documents merged under `projects/` may be used by the organizers for program promotion, judging, and archives under the terms stated in the Pull Request.
- Source code in participant-owned repositories remains owned by the participant, subject to the license selected by that participant.
- Participants are responsible for third-party code, model, dataset, music, and media licenses.

---

## Repository Map

```text
Robotics-Dream-Keeper-Challenge-Winter/
├── README.md
├── TIMELINE.md
├── SHOWCASE.md
├── awards.md
├── stages/
│   ├── stage1-ignite.md
│   ├── stage2-build.md
│   └── stage3-launch.md
├── docs/
│   ├── rdk-guide.md
│   ├── github-pr-guide.md
│   └── faq.md
├── projects/
│   ├── README.md
│   └── Example-Project-SampleVision.md
└── assets/
    ├── README.md
    ├── stage-banner/
    └── demo-video/
```

Welcome aboard — we look forward to what you build this winter.
