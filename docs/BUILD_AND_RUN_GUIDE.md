# Build and Run Guide

## 1. Environment Prerequisites

- **OS**: Ubuntu 26.04.1 LTS (`Resolute Raccoon`)
- **ROS 2 Distribution**: ROS 2 Lyrical (`/opt/ros/lyrical`)
- **Required Packages**:
  - `ros-lyrical-ros-gz`, `ros-lyrical-gz-ros2-control`
  - `ros-lyrical-ros2-control`, `ros-lyrical-ros2-controllers`
  - `ros-lyrical-robot-localization`, `ros-lyrical-slam-toolbox`
  - `ros-lyrical-navigation2`, `ros-lyrical-nav2-bringup`
  - `ros-lyrical-xacro`, `ros-lyrical-joint-state-publisher`, `ros-lyrical-joint-state-publisher-gui`

## 2. Building the Workspace

```bash
source /opt/ros/lyrical/setup.bash
cd ~/amr_ws
colcon build
source ~/amr_ws/install/setup.bash
```

## 3. Launch Modes

### Mode 1: Standalone Robot Model Visualization (RViz2)
```bash
ros2 launch amr_description display.launch.py
```

### Mode 2: Gazebo Simulation + `ros2_control` + EKF
```bash
ros2 launch amr_bringup simulation.launch.py
```
Optional arguments: `headless:=true|false`, `use_rviz:=true|false`.

### Mode 3: SLAM Mapping (`slam_toolbox`)
```bash
ros2 launch amr_bringup slam.launch.py
```
Teleoperate the robot in a second terminal (ROS 2 Lyrical `diff_drive_controller` uses `TwistStamped`):
```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true -r /cmd_vel:=/diff_drive_controller/cmd_vel
```
Save the generated map:
```bash
ros2 run nav2_map_server map_saver_cli -f ~/amr_ws/maps/amr_facility_map
```

### Mode 4: Localization + Autonomous Navigation (Nav2)
```bash
ros2 launch amr_bringup navigation.launch.py
```
Send a goal via RViz2 (`Nav2 Goal` tool) or via the C++ action client:
```bash
ros2 run amr_bringup nav_goal_commander --ros-args -p goal_x:=5.2 -p goal_y:=2.0 -p goal_yaw:=0.0
```
