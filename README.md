# TurtleBot3 Delivery Mission - ROS 2 Action

An autonomous delivery mission application for TurtleBot3 implemented using ROS 2 Action (Jazzy Jalisco). The system coordinates robot navigation across three distinct mission phases with real-time feedback and configurable execution profiles.

---

## Project Architecture

This workspace consists of two primary packages:
1. delivery_mission_interfaces: A CMake package containing the custom Action definition (DeliveryMission.action).
2. delivery_mission_controller: A Python-based package containing the Action Server Node that manages state loops and velocities.

### Action Definition Structure
* Goal: speed, pickup_duration, delivery_duration, timeout
* Feedback: current_phase, remaining_time
* Result: success, message

---

## Installation & Build

Ensure you are inside the root of your ROS 2 workspace before executing the following commands:

```bash
# Clone or navigate to the workspace
cd ~/workspaces/turtlebot_delivery_mostafaawad

# Clean previous build artifacts
rm -rf build install log

# Build the workspace packages
colcon build

# Source the overlay
source install/setup.bash
How to Run
1. Start the Action Server
Run the custom server node in the first terminal window:

Bash
source install/setup.bash
ros2 run delivery_mission_controller delivery_mission_node
2. Send an Action Goal
Open a secondary terminal, source the environment, and trigger the action with safe execution parameters:

Bash
source install/setup.bash
ros2 action send_goal /delivery_mission delivery_mission_interfaces/action/DeliveryMission "{speed: 0.5, pickup_duration: 3.0, delivery_duration: 4.0, timeout: 20.0}"
Key Technical Features Implemented
Custom ROS 2 interfaces utilizing automated generated build triggers.

Jazzy Jalisco Compatibility: MultiThreaded executor pattern ensuring correct signature handling for goal_callback and cancel_callback.

Comprehensive boundary timeout handling preventing robot stalls.
