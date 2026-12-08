# Installation Guide

## 1. System Requirements

- **OS**: Ubuntu 26.04.1 LTS (`Resolute Raccoon`, `x86_64`)
- **ROS 2 Distribution**: ROS 2 Lyrical (`/opt/ros/lyrical`)
- **Recommended VM Resources**: >= 5 GiB RAM, >= 15 GiB free disk space

## 2. Install ROS 2 Lyrical Dependencies

```bash
sudo apt-get update
sudo apt-get install --no-install-recommends \
  ros-lyrical-ros-gz \
  ros-lyrical-gz-ros2-control \
  ros-lyrical-ros2-control \
  ros-lyrical-ros2-controllers \
  ros-lyrical-robot-localization \
  ros-lyrical-slam-toolbox \
  ros-lyrical-navigation2 \
  ros-lyrical-nav2-bringup \
  ros-lyrical-xacro \
  ros-lyrical-joint-state-publisher \
  ros-lyrical-joint-state-publisher-gui
```

## 3. Clone and Build

```bash
mkdir -p ~/amr_ws
cd ~/amr_ws
source /opt/ros/lyrical/setup.bash
colcon build
source ~/amr_ws/install/setup.bash
```
