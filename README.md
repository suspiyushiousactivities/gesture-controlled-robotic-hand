# Gesture Controlled Robotic Hand

A real-time gesture-controlled robotic hand simulation developed using computer vision, Python and ROS 2.

## Overview

This project aims to control a robotic hand using natural hand gestures captured through a webcam.

The system uses OpenCV and MediaPipe to detect and track hand landmarks, calculates finger joint bend angles, and transmits the calculated values to an Ubuntu-based ROS 2 environment through UDP communication. ROS 2 processes the joint data and updates an articulated 3D robotic hand model in RViz2.

The current implementation demonstrates the complete software pipeline, from webcam-based gesture detection to real-time robotic hand simulation. Physical servo-based actuation is planned as future development.

## System Architecture

1. Webcam captures the user's hand.
2. OpenCV handles video capture and image processing.
3. MediaPipe detects 21 hand landmarks.
4. Python calculates finger joint bend angles.
5. Joint data is transmitted as JSON packets using UDP.
6. A ROS 2 receiver converts incoming data into JointState messages.
7. Robot State Publisher updates the robot's TF transforms.
8. RViz2 visualizes the articulated robotic hand.

## Technologies Used

- Python 3.11
- OpenCV
- MediaPipe Hand Landmarker
- NumPy
- UDP Socket Communication
- JSON
- ROS 2 Jazzy
- Ubuntu 24.04 / WSL2
- URDF and Xacro
- RViz2

## Features

- Real-time webcam-based hand tracking.
- Detection of 21 hand landmarks using MediaPipe.
- Calculation of finger joint bend angles.
- Independent tracking of all five fingers.
- UDP-based communication between Windows and Ubuntu.
- ROS 2 JointState publishing.
- Real-time 3D robotic hand visualization in RViz2.
- Custom-designed URDF/Xacro robotic hand model.

## Repository Structure

```text
gesture-controlled-robotic-hand/
├── vision/
│   ├── angle_test.py
│   ├── hand_test.py
│   ├── udp_test.py
│   ├── hand_landmarker.task
│   └── requirements.txt
├── ros2_ws/
│   └── src/
│       ├── gesture_hand_description/
│       └── gesture_hand_control/
├── config/
│   └── gesture_hand_demo.rviz
├── README.md
└── .gitignore
```

## Current Joint Configuration

The current virtual hand model contains:

- Five fingers.
- Two revolute joints per finger.
- MCP and PIP joint articulation.
- Ten independently controlled finger joints.

DIP articulation is not included in the current model and may be considered in future mechanical improvements.

## Requirements

### Windows

- Windows 10/11
- Python 3.11
- Webcam
- OpenCV
- MediaPipe
- NumPy

### Ubuntu / WSL2

- Ubuntu 24.04
- ROS 2 Jazzy
- RViz2
- Xacro
- Robot State Publisher
- Colcon build tools

## Installation and Setup

### 1. Clone the Repository

In Ubuntu:

```bash
git clone https://github.com/suspiyushiousactivities/gesture-controlled-robotic-hand.git
cd gesture-controlled-robotic-hand
```

### 2. Set Up the Windows Vision Environment

Open Windows PowerShell:

```powershell
cd D:\gesture-controlled-robotic-hand\vision

py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

The vision scripts and MediaPipe model are located in the `vision/` directory of this repository.

### 3. Set Up ROS 2

Install Ubuntu 24.04 and ROS 2 Jazzy.

Install the required ROS 2 packages:

```bash
sudo apt update

sudo apt install ros-jazzy-desktop ros-jazzy-xacro ros-jazzy-robot-state-publisher python3-colcon-common-extensions
```

Source ROS 2:

```bash
source /opt/ros/jazzy/setup.bash
```

### 4. Build the ROS 2 Workspace

From the repository root:

```bash
cd ros2_ws

source /opt/ros/jazzy/setup.bash

colcon build

source install/setup.bash
```

## Running the Project

The system uses separate terminals for the ROS 2 components and the Windows vision application.

### Terminal 1: Robot State Publisher

From the repository root:

```bash
source /opt/ros/jazzy/setup.bash

ros2 run robot_state_publisher robot_state_publisher --ros-args -p robot_description:="$(xacro ros2_ws/src/gesture_hand_description/urdf/hand.urdf.xacro)"
```

### Terminal 2: UDP Receiver

From the repository root:

```bash
source /opt/ros/jazzy/setup.bash

source ros2_ws/install/setup.bash

ros2 run gesture_hand_control udp_receiver
```

The UDP receiver listens on port 5005.

### Terminal 3: RViz2

From the repository root:

```bash
source /opt/ros/jazzy/setup.bash

rviz2 -d config/gesture_hand_demo.rviz
```

### Windows: Vision Application

Open PowerShell:

```powershell
cd D:\gesture-controlled-robotic-hand\vision

.\.venv\Scripts\Activate.ps1

python angle_test.py
```

Ensure the UDP destination IP configured in the vision script matches the current WSL2 IP address.

Once all components are running, hand movements captured by the webcam should be reflected in the RViz2 robotic hand model.

## Current Limitations

- The current implementation is a software-based simulation.
- Physical servo motors and tendon-based actuation have not yet been integrated.
- DIP joint articulation is not currently implemented.
- The final application-specific mechanical design and material selection are yet to be determined.

## Future Scope

- Develop a physical robotic hand using servo motors and tendon-based actuation.
- Improve finger articulation by incorporating additional joints.
- Refine the mechanical design and material selection according to the selected application.
- Improve gesture tracking and joint angle estimation.
- Integrate the vision pipeline with physical hardware.

## Project Team

Final-year project developed by students of Robotics and Automation Engineering.

- **Piyush Dawane** - Computer vision integration, joint angle calculation, system integration and ROS 2 simulation.
- **Amit Daundkar** - Computer vision and MediaPipe development.
- **Aman Tiwari** - Computer vision and MediaPipe development.
- **Aayush Sreedhar** - CAD and mechanical design.
- **Supreet Vats** - CAD and mechanical design.

## License

This project is shared for academic and educational purposes.
