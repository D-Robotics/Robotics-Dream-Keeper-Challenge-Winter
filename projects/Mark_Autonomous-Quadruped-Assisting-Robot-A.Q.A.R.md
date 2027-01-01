# Autonomous-Quadruped-Assisting-Robot-A.Q.A.R — Stage 3

- **Participant:** Mark Charukit Thummawuttikul
- **Stage completed:** 3
- **Repository:** https://github.com/markthesuperpro/RDK-X5-A.Q.A.R-Stage3
- **Demo video:** [Video of A.Q.A.R on multi-waypoints navigation + Yolov8m Falldown Detection Stack](https://youtu.be/aV60QgwEVpk)
- **Detailed Description on A.Q.A.R Hardware Components:** [A.Q.A.R Hardware Components Demonstration and Integration on the Robot with RDK X5 Main Processing](https://www.youtube.com/watch?v=3nUdkZkm-bU)
- **Community post:** [Discord](https://discord.com/channels/1300358874280230994/1503706103752429618/threads/1565947368782831757)
- **License:** [MIT License](https://github.com/markthesuperpro/RDK-X5-A.Q.A.R-Stage3/blob/main/LICENSE)

## Summary

Our robot, even though it is home-built and the costs for making it are really cheap, it is capable of navigating across environments and runs fall-down detection with great accuracy. RDK X5 acts as our processing unit. It handles both ROS and AI Inferences (As In My Demo Video). In our project, our robot navigates by ROS Easynav as said in our Readme. Our robot also has multi-waypoints capability where it can navigate to each of the pre-set waypoints in known maps. Our robot communication is also 100% wireless, all ros2 topics and nodes are handled by ROS2 UDP protocol. 

For AI integration, we use the RDK X5 quantized Yolov8m model. Our model is capable of multi-person fall-down detection. By calculating the slope of the predicted body, we are able to achieve 90% fall-down detection accuracy. However, it also depends on the pose estimate accuracy of the person. Overall, it is almost realtime detection. Our AI integration stack is also capable of alerting fall-down detection via LINE bot message and images notifications.

With RDK powerful CPU and BPU, it together enables us to be able to smoothly compute data across topics with great stability. Even with many ROS topics as you see in my Readme files, it never fails once. BPU and D-Robotic's own ML ultralyticyolo library are also very simple to use for beginners and enables us to use BPU Acceleration for AI inference with great efficiency and reliability. RDK's documentation is also the best start for beginners. Since this is my first ever ROS2 and RDK X5 project, I learnt a lot using it because of its easy documentation and simple OS system. 

Actually, my project can still have many more features to implement, and still have lots of space for development. If anyone goes and reads my project documentation, you can see that even though the robot may look fragile, if you follow my guide, you will learn a lot from it. To be fair, I will even recommend it to my friends because of its costs and simpleness.

## Technical Highlights

- **RDK board / image:** RDK X5 + RDKOS 3.5.0
- **AI model and runtime:** RDK X5 quantized Yolov8m model
- **ROS 2 design:** ROS2 Humble + D-Robotics TROS
- **Sensors and actuators:**

| Component | Model / Specification |
|---|---|
| RaspberryPi Camera | - |
| LiDAR | MS200 |
| Servo Motors | MicroServo motors (x12 - Motion , x2 Camera Pan/Tilt) |

- **BPU evidence and performance:** Yolov8m Pose Detection BPU Acceleration Benchmark at 640x480 Resolution [Here](https://github.com/markthesuperpro/RDK-X5-A.Q.A.R-Stage3/tree/main#5-yolov8m-pose-fall-down-detection--challenge-15)

## Architecture

A.Q.A.R. uses a distributed ROS 2 architecture, with the **D-Robotics RDK X5** responsible for high-level computation, mapping, localization, autonomous navigation, and AI inference. Dedicated microcontrollers handle hardware-specific operations, while a Raspberry Pi Zero with Camera provides the camera streaming interface.

The architecture is divided into three main parts:

1. **Robot Motion Control & LiDAR Acquisition** — ESP32 and ESP32-C3 Super Mini Custom Firmware responsible for quadruped locomotion, servo control, LiDAR acquisition, and optional manual input.
2. **RDK X5 Mapping & Navigation** — ROS 2 nodes responsible for sensor processing, timestamp synchronization, odometry, SLAM mapping, localization, and autonomous navigation using EasyNav.
3. **Waypoint Execution & AI Fall-Down Detection** — High-level Python programs responsible for waypoint patrol, camera-based human pose detection, fall-down monitoring, and LINE notifications.

### Architecture Diagram

```mermaid
flowchart LR

    %% =====================================================
    %% PART 1: HARDWARE, SENSOR ACQUISITION AND MOTION
    %% =====================================================

    subgraph HW["1. Robot Hardware, Sensor Acquisition & Motion Control"]
        direction TB

        MS200["MS200 LiDAR"]

        C3["ESP32-C3<br/>MS200 Serial Acquisition<br/>Micro-ROS Client"]

        JOY["Optional Joystick"]

        CAMERA["Raspberry Pi Camera"]

        PI["Raspberry Pi Zero 2 W<br/>rpicam-mjpeg-http<br/>MJPEG Streaming Server"]

        ESP32["ESP32 DEVKIT<br/>Micro-ROS Client<br/>Gait & Inverse Kinematics"]

        SERVOS["12 Servo Motors<br/>3 Servos Per Leg"]

        MS200 -->|"UART / Serial"| C3
        JOY -.->|"Optional Manual Input"| C3

        CAMERA -->|"Camera Capture"| PI

        ESP32 -->|"Servo PWM Signals"| SERVOS
    end


    %% =====================================================
    %% PART 2: RDK X5 MAPPING AND NAVIGATION
    %% =====================================================

    subgraph RDK["2. RDK X5 — ROS 2, Mapping & Navigation"]
        direction TB

        %% LIDAR ROS INPUT
        subgraph LIDAR_RX["LiDAR ROS 2 Input"]
            direction TB

            AGENT_L["Micro-ROS Agent<br/>LiDAR UDP Port"]

            SCAN["/scan<br/>sensor_msgs/msg/LaserScan"]

            STAMP["topic_tools transform<br/>RDK X5 System Clock"]

            SCAN_STAMPED["/scan_stamped<br/>sensor_msgs/msg/LaserScan"]

            AGENT_L --> SCAN
            SCAN --> STAMP
            STAMP --> SCAN_STAMPED
        end

        %% MAPPING AND ODOMETRY
        subgraph MAPPING["Mapping, Odometry & TF"]
            direction TB

            RF2O["RF2O Laser Odometry<br/>Laser Scan Matching"]

            ODOM["/odom<br/>nav_msgs/msg/Odometry"]

            TF_SUPPORT["TF Tree<br/>map → odom → base_link → laser_frame"]

            SLAM["SLAM Toolbox<br/>Environment Mapping"]

            MAP_SAVER["Nav2 Map Saver"]

            MAP_FILE["Saved Map<br/>YAML + PNG"]

            URDF["robot_state_publisher<br/>URDF Robot Model"]

            STATIC_TF["Static Transform Publisher<br/>base_link → laser_frame"]

            SCAN_STAMPED --> RF2O
            RF2O --> ODOM

            RF2O -.->|"Odometry Transform"| TF_SUPPORT

            SCAN_STAMPED --> SLAM
            ODOM --> SLAM
            TF_SUPPORT -.-> SLAM

            SLAM -->|"Map Output"| MAP_SAVER
            MAP_SAVER --> MAP_FILE

            URDF -.-> TF_SUPPORT
            STATIC_TF -.-> TF_SUPPORT
        end

        %% AUTONOMOUS NAVIGATION
        subgraph NAV["EasyNav Autonomous Navigation"]
            direction TB

            MAP_MANAGER["EasyNav Maps Manager"]

            SENSORS["EasyNav SensorsNode<br/>LaserScan Input"]

            EASY["EasyNav System<br/>Localizer<br/>Planner<br/>Controller<br/>Recovery"]

            RVIZ["RViz2<br/>2D Goal Pose"]

            GOAL["/goal_pose<br/>geometry_msgs/msg/PoseStamped"]

            NAV_BRIDGE["easynav_nav2_bridge<br/>Nav2 Bridge"]

            CMD_VEL["/cmd_vel<br/>geometry_msgs/msg/Twist"]

            VEL2TXT["vel2txt.py<br/>Twist → Direction String<br/>Availability Check"]

            CMD_STR["/cmd_str<br/>std_msgs/msg/String"]

            AGENT_M["Micro-ROS Agent<br/>Motion Control UDP Port"]

            AVAIL["/esp32/availability<br/>std_msgs/msg/Bool"]

            MAP_FILE --> MAP_MANAGER
            MAP_MANAGER --> EASY

            SCAN_STAMPED --> SENSORS
            SENSORS --> EASY

            ODOM --> EASY

            TF_SUPPORT -.-> SENSORS
            TF_SUPPORT -.-> EASY

            RVIZ --> GOAL
            GOAL --> EASY

            NAV_BRIDGE -->|"Navigation Goals"| EASY

            EASY -->|"Velocity Commands"| CMD_VEL
            CMD_VEL --> VEL2TXT
            VEL2TXT --> CMD_STR

            CMD_STR --> AGENT_M

            AVAIL -->|"Command Availability Gate"| VEL2TXT
        end
    end


    %% =====================================================
    %% PART 3: WAYPOINTS AND AI PERCEPTION
    %% =====================================================

    subgraph TASKS["3. Waypoint Execution & AI Fall-Down Monitoring"]
        direction TB

        WAYPOINT["patrolling_node.py<br/>Nav2 Simple Commander"]

        ACTION["/navigate_to_pose<br/>NavigateToPose Action"]

        YOLO["YOLOv8m Pose Detection<br/>RDK X5 BPU Acceleration"]

        FALL["Fall-Down Detection<br/>Pose Keypoint Analysis"]

        LINE["LINE Messaging API<br/>Alert Notification"]

        MANUAL["Manual Command Publisher<br/>Terminal / Optional Joystick"]

        WAYPOINT --> ACTION
        YOLO --> FALL
        FALL --> LINE
    end


    %% =====================================================
    %% INTER-COMPONENT COMMUNICATION
    %% =====================================================

    %% LIDAR TRANSPORT
    C3 -->|"Wi-Fi / Micro-ROS UDP"| AGENT_L

    %% MANUAL COMMANDS
    C3 -.->|"Optional Manual Input Forwarding"| MANUAL
    MANUAL -->|"String Commands"| CMD_STR

    %% WAYPOINT ACTION BRIDGE
    ACTION -->|"NavigateToPose Goal"| NAV_BRIDGE

    %% CAMERA STREAM
    PI -->|"MJPEG / HTTP over Wi-Fi"| YOLO

    %% MOTOR COMMAND TRANSPORT
    AGENT_M -->|"Wi-Fi / Micro-ROS UDP"| ESP32

    %% AVAILABILITY FEEDBACK
    ESP32 -->|"Availability Feedback"| AGENT_M
    AGENT_M --> AVAIL

    %% AI SAFETY SIGNAL
    FALL -->|"Fall Detection Availability"| AVAIL


    %% =====================================================
    %% STYLING
    %% =====================================================

    classDef sensor fill:#dbeafe,stroke:#2563eb,color:#172554
    classDef compute fill:#ede9fe,stroke:#7c3aed,color:#2e1065
    classDef control fill:#ffedd5,stroke:#ea580c,color:#431407
    classDef output fill:#dcfce7,stroke:#16a34a,color:#14532d

    class MS200,C3,JOY,CAMERA,PI sensor
    class AGENT_L,SCAN,STAMP,SCAN_STAMPED,RF2O,ODOM,SLAM,MAP_SAVER,MAP_FILE,TF_SUPPORT,URDF,STATIC_TF,MAP_MANAGER,SENSORS,EASY,RVIZ,GOAL,NAV_BRIDGE,CMD_VEL,YOLO,FALL,WAYPOINT,ACTION compute
    class VEL2TXT,CMD_STR,AGENT_M,AVAIL,MANUAL,ESP32 control
    class SERVOS,LINE output
```

### Component Responsibilities

**1. Robot Motion Control & LiDAR Acquisition**

- The MS200 LiDAR connects to the ESP32-C3 through a serial interface. The ESP32-C3 processes incoming LiDAR data and publishes ROS 2 `LaserScan` messages through a dedicated micro-ROS UDP Agent.
- The ESP32 handles low-level locomotion, gait execution, inverse kinematics, and control of the robot's 12 servo motors.
- The ESP32 receives movement commands through `/cmd_str` and publishes availability feedback through `/esp32/availability`.
- An optional joystick can provide manual input through the ESP32-C3 and RDK X5.

**2. RDK X5 Mapping & Navigation**

- The RDK X5 receives LiDAR messages through `/scan`. A `topic_tools transform` node replaces the incoming timestamp with the RDK X5 ROS clock and republishes the data as `/scan_stamped`.
- RF2O Laser Odometry processes `/scan_stamped` to calculate robot odometry, publishing `/odom` and the corresponding `odom → base_link` transform.
- SLAM Toolbox uses the stamped LiDAR scans, odometry, and TF information to generate an environment map. The resulting map can be saved as YAML and PNG files.
- During autonomous navigation, EasyNav uses the saved map, LiDAR input, odometry, and TF information. Its components include the localizer, planner, controller, and recovery system.
- EasyNav generates `/cmd_vel` messages containing velocity commands. The custom `vel2txt.py` node converts these Twist messages into predefined movement strings and publishes `/cmd_str`.
- Separate micro-ROS UDP Agent ports are used for LiDAR acquisition and ESP32 Robot Locomotion Communication.

**3. Waypoint Execution & AI Fall-Down Detection**

- `patrolling_node.py` uses Nav2 Simple Commander to execute predefined waypoint sequences through `NavigateToPose` actions.
- `easynav_nav2_bridge` connects the Nav2 Simple Commander interface to EasyNav, allowing waypoint navigation without replacing EasyNav as the primary navigation framework.
- RViz2 also provides an interactive `/goal_pose` input for individual navigation goals.
- The Raspberry Pi Zero with Raspberry Pi Camera, which provides an MJPEG HTTP stream over Wi-Fi to the RDK X5.
- The RDK X5 executes YOLOv8m Pose Detection with BPU acceleration to estimate human body keypoints and perform fall-down detection.
- The AI detection program publishes availability information to `/esp32/availability` and sends LINE notifications when a fall-down event is detected.

**4. Future Works**

- Multiple Robot Navigation On the Same Map
- Report Robot Detection Position to LINE Message API

## Links and Evidence

# Stage 1 — Ignite Evidence
 - [SSH_logs](https://github.com/markthesuperpro/RDK-X5-A.Q.A.R-Stage2/blob/main/evidence/Flash_ssh.log)
 - [Sensors](https://github.com/markthesuperpro/RDK-X5-A.Q.A.R-Stage2/blob/main/evidence/Sensor.png)
 - [AI Demo](https://github.com/markthesuperpro/RDK-X5-A.Q.A.R-Stage2/blob/main/evidence/Yolo11_demo.png)
 - [Hardware setup](https://github.com/markthesuperpro/RDK-X5-A.Q.A.R-Stage2/blob/main/evidence/hardware.png)

# Stage 2 — Build Deliverables
 - [Proposal](https://github.com/markthesuperpro/RDK-X5-A.Q.A.R-Stage2/blob/main/PROPOSAL.md)
 - [Architecture](https://github.com/markthesuperpro/RDK-X5-A.Q.A.R-Stage2/blob/main/ARCHITECTURE.md)
 - [Roadmap](https://github.com/markthesuperpro/RDK-X5-A.Q.A.R-Stage2/blob/main/ROADMAP.md)
 - [Engineering_plan](https://github.com/markthesuperpro/RDK-X5-A.Q.A.R-Stage2/blob/main/docs/ENGINEERING_PLAN.md)

# Stage 3
 - [Video of A.Q.A.R on multi-waypoints navigation + Yolov8m Falldown Detection Stack](https://youtu.be/aV60QgwEVpk)
 - [A.Q.A.R Hardware Components Demonstration and Integration on the Robot with RDK X5 Main Processing](https://www.youtube.com/watch?v=3nUdkZkm-bU)
 - [All The Videos As A Single Playlist](https://youtube.com/playlist?list=PLTIDtQrRLxYI&si=CntpoTX8GkpKnkB9)
 - [Video of Single Waypoints A.Q.A.R Navigation](https://youtu.be/ByNSVmKMi0U?si=MIVmINDAOnj_lfjH)
 - [Video of Multi Waypoints A.Q.A.R Navigation](https://youtu.be/HZZOqJVW12U)
 - [Closeup Video of A.Q.A.R Navigation](https://youtu.be/kmccFm0IkKU)
 - [Stage 3 Documentation, Setup, Examples, Evidences, etc.](https://github.com/markthesuperpro/RDK-X5-A.Q.A.R-Stage3/tree/main#stage-3--launch)
 - [Benchmark](https://github.com/markthesuperpro/RDK-X5-A.Q.A.R-Stage3/tree/main#5-yolov8m-pose-fall-down-detection--challenge-15)

## Known Limitations and Safety

| # | Risk | Trigger | Mitigation |
|---|------|---------|------------|
| 1 | Robot Weight | Robot is small-sized and can only carry limited weight | Use RDK X5 as control computation node. All data go to RDK X5 via UDP. |
| 2 | RDK X5 -> ESP32 Micro-ROS-Agent communication failure | Dropped messages, timeout or stale commands | Restart Connection |
| 3 | Servos Burn-out | Different distributers have different quality of microServos | Servo Replacement |
| 4 | Battery Limitations| x12 Servo Motors, Lidar and ESP32 continuos Micro-ROS communication takes large amount of power. When sharing battery between them and Raspberrypi Camera, there were not enough power for them. | Split Battery Compartments between RaspberryPi Camera and Low-Level Control |
| 5 | High Battery Consumption in Long Runs | Even with spliting Battery between Each Components, Battery drains is still high between long runs. | Introduce Extension Power Cords for Testing, Prepare a Second and Third Batch of External Replacement Battery. |

---

I agree that this showcase document may be used by the Robotics Dream Keeper Challenge organizers for program promotion, judging, and archives as described in the official README.
