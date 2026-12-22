# Autonomous Mobile Robot — ROS 2 Graduation Project

A complete, modular autonomous differential-drive mobile robot (AMR) system built on **Ubuntu 26.04.1 LTS**, **ROS 2 Lyrical**, **Gazebo Sim 10.7.0**, **`ros2_control` 6.10.1**, **`robot_localization` (EKF) 3.10.0**, **`slam_toolbox` 2.10.0**, and **Nav2 1.5.2**, following the Robotics for Professionals Diploma curriculum.

> **Status**: Complete and verified end-to-end in simulation (`~/amr_ws` — URDF/XACRO robot model, complex Gazebo facility with dynamic obstacles, noisy `ros2_control` wheel encoders + EKF sensor fusion, genuine SLAM mapping, AMCL localization, Nav2 autonomous navigation & dynamic replanning, screenshots, 5-minute split-screen demo video, and technical documentation).

---

## Submission Links (Official Deliverables)

| Deliverable (PDF §3) | Link |
|---|---|
| **3.1 Source Code Repository (GitHub)** | [github.com/AhmedSamy-Mohamed](https://github.com/AhmedSamy-Mohamed) · [Submission Sheet (`SUBMISSION.md`)](SUBMISSION.md) |
| **Google Drive Folder (`ROS2 Graduation Project`)** | [Open Google Drive Folder](https://drive.google.com/drive/folders/1nL-8UUBK6BRyiRpNSigRLZduvjcRFu5h?hl=ar) |
| **3.2 Technical Report** | [docs/FINAL_TECHNICAL_REPORT.md](docs/FINAL_TECHNICAL_REPORT.md) |
| **3.3 Demonstration Video (`05:15`, Gazebo + RViz2)** | [media/AMR_Graduation_Project_Final_Demo_5min.webm](media/AMR_Graduation_Project_Final_Demo_5min.webm) |

---

## Project Overview & Objective

The objective of this graduation project is to design, integrate, simulate, and validate a full autonomous navigation software stack for a differential-drive mobile robot in **ROS 2 Lyrical** and **Gazebo Sim**. Rather than bypassing realism with ground-truth odometry, the system simulates realistic asymmetric wheel slip and sensor noise, fuses wheel odometry with IMU measurements through an Extended Kalman Filter (EKF), builds persistent 2D occupancy grid maps via SLAM, localizes with AMCL, and navigates autonomously through narrow passages, symmetric bays, featureless corridors, and moving obstacles using Nav2.

---

## System Architecture & Package Responsibilities

```text
~/amr_ws/
├── src/
│   ├── amr_description/   # Parameterized XACRO URDF (diff-drive base, caster, 2D LiDAR, noisy IMU, RGB camera, ros2_control)
│   ├── amr_gazebo/        # Custom 16m x 12m SDF indoor facility, 4 floor textures, 2 dynamic carts, gz bridge & OGRE GUI config
│   ├── amr_control/       # NoisyGazeboSimSystem C++ plugin, controllers.yaml, EKF fusion (ekf.yaml), odom_evaluator C++ node
│   ├── amr_navigation/    # slam_toolbox, AMCL, Nav2 (DWB + Navfn + VelocitySmoother), saved maps & navigation launches
│   └── amr_bringup/       # Top-level simulation/SLAM/Nav2 launches, aligned RViz2 configs, C++ nav_goal_commander action client
├── maps/                  # Persistent SLAM map (amr_facility_map.pgm / .yaml, 319 x 239 @ 0.050 m/px)
├── media/                 # Continuous demonstration video & verified Gazebo+RViz2 screenshots
├── docs/                  # Architecture, technical report, installation/run guides, test report & course references
├── README.md
└── .gitignore
```

1. **`amr_description`**: Parameterized differential-drive XACRO (`0.36 m × 0.26 m` chassis, `0.06 m` wheels, `0.31 m` separation, low-friction passive caster) embedding `gpu_lidar`, noisy 6-DOF `imu`, `320×240` RGB `camera`, and `ros2_control` hardware declarations ([ROBOT_DESCRIPTION.md](docs/ROBOT_DESCRIPTION.md)).
2. **`amr_gazebo`**: Original `16 m × 12 m` [amr_facility.sdf](src/amr_gazebo/worlds/amr_facility.sdf) world featuring outer/partition walls, a `11.4 m` featureless North Corridor, mirror-symmetric West/East bays, a `0.95 m` narrow passage, 4 procedural floor textures, and 2 physics-enabled `TrajectoryFollower` dynamic carts, plus `ros_gz_bridge` topic mapping ([WORLD_AND_SIMULATION.md](docs/WORLD_AND_SIMULATION.md)).
3. **`amr_control`**: C++ `NoisyGazeboSimSystem` (`gz_ros2_control::GazeboSimSystemInterface`) injecting Gaussian jitter and `±1.5%` wheel slip bias, `joint_state_broadcaster` + `diff_drive_controller`, `robot_localization` EKF (`ekf_filter_node`), and C++ `odom_evaluator` ([CONTROL_AND_ODOMETRY.md](docs/CONTROL_AND_ODOMETRY.md), [EKF_CONFIGURATION.md](docs/EKF_CONFIGURATION.md)).
4. **`amr_navigation`**: Parameter and launch configurations for `slam_toolbox` mapping, `map_server` + `amcl` localization, and Nav2 (`NavfnPlanner` A\*, `DWBLocalPlanner`, `SimpleSmoother`, `velocity_smoother`, `behavior_server`, `bt_navigator`) ([NAV2_CONFIGURATION.md](docs/NAV2_CONFIGURATION.md)).
5. **`amr_bringup`**: Integrated launch entry points (`simulation.launch.py`, `slam.launch.py`, `navigation.launch.py`), RViz2 views, and C++ `nav_goal_commander` `NavigateToPose` client.

---

## End-to-End Data Flow & TF Tree

```text
map ──(slam_toolbox OR amcl)──► odom ──(ekf_filter_node)──► base_footprint ──► base_link ──► wheels / caster / sensors
```

- **Robot Description & Simulation**: `xacro` expands [amr.urdf.xacro](src/amr_description/urdf/amr.urdf.xacro) for `robot_state_publisher` (publishing static transforms) and spawns `amr_robot` inside Gazebo Sim running `amr_facility.sdf`.
- **Sensors & Bridging**: Gazebo publishes `/clock`, 2D LiDAR `/scan` (`laser_frame`, `10 Hz`, `0.12–12.0 m`), noisy IMU `/imu` (`imu_link`, `50 Hz`), and RGB camera `/camera/image_raw` + `/camera/camera_info` (`camera_optical_frame`, `320×240 @ 10 Hz`) into ROS 2 via `ros_gz_bridge`.
- **`ros2_control` & Wheel Odometry**: `NoisyGazeboSimSystem` applies wheel velocity commands in Gazebo and injects encoder noise/slip bias into `/joint_states`. `diff_drive_controller` computes raw noisy `/diff_drive_controller/odom` with `enable_odom_tf: false` so no duplicate TF publisher conflicts with the EKF.
- **EKF & TF**: `ekf_filter_node` (`robot_localization` `LifecycleNode`) fuses `/diff_drive_controller/odom` (`vx`, `vyaw`) and `/imu` (`yaw`, `vyaw`), publishing smoothed `/odometry/filtered` and the sole `odom -> base_footprint` transform.
- **SLAM & Saved Map**: During mapping mode, `slam_toolbox` combines `/scan` with `odom -> base_footprint` to publish `map -> odom` and build `/map`, which `map_saver_cli` persists to [maps/amr_facility_map.yaml](maps/amr_facility_map.yaml).
- **AMCL Localization**: During navigation mode, `map_server` loads the saved occupancy grid and `amcl` localizes the robot using `/scan` particle filtering, publishing `map -> odom`.
- **Nav2 Planning & Dynamic Replanning**: `nav_goal_commander` (or RViz2 `Nav2 Goal`) sends `NavigateToPose` goals to `bt_navigator`. `planner_server` (`NavfnPlanner`) computes paths over global static+obstacle+inflation costmaps, while `controller_server` (`DWBLocalPlanner`) reacts to static walls and moving `TrajectoryFollower` carts in the local rolling costmap, outputting smoothed `TwistStamped` commands via `velocity_smoother` to `/diff_drive_controller/cmd_vel`.

*(See [Technical Architecture](docs/TECHNICAL_ARCHITECTURE.md) for the full design specification.)*

---

## Setup & Installation (Ubuntu 26.04 / ROS 2 Lyrical)

### 1. System Prerequisites

- **OS**: Ubuntu 26.04.1 LTS (`Resolute Raccoon`, `x86_64`)
- **ROS 2 Distribution**: ROS 2 Lyrical (`/opt/ros/lyrical`)
- **Resources**: `>= 5 GiB` RAM and `>= 15 GiB` free disk space recommended for Gazebo + Nav2

### 2. Install Required ROS 2 Packages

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

For additional setup notes, see the [Installation Guide](docs/INSTALLATION_GUIDE.md).

---

## Build, Launch & Demonstration Steps

### 1. Build the Workspace

```bash
source /opt/ros/lyrical/setup.bash
cd ~/amr_ws
colcon build --symlink-install
source ~/amr_ws/install/setup.bash
```

> **Note for VirtualBox / Wayland without 3D hardware acceleration**: Export `export QT_QPA_PLATFORM=xcb LIBGL_ALWAYS_SOFTWARE=1` before starting Gazebo GUI or RViz2. Also close `slam.launch.py` cleanly before launching `navigation.launch.py` when running inside a `5.2 GiB` VM.

### 2. Verify Standalone URDF/XACRO Model (Optional)

```bash
ros2 launch amr_description display.launch.py
```

### 3. Simulation, `ros2_control` & EKF Odometry Verification

```bash
ros2 launch amr_bringup simulation.launch.py
```

Optional launch arguments: `headless:=true|false`, `use_rviz:=true|false`.

### 4. Live SLAM Mapping & Map Saving

```bash
ros2 launch amr_bringup slam.launch.py
```

Drive the robot in a second sourced terminal (ROS 2 Lyrical `diff_drive_controller` expects `TwistStamped`):

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true -r /cmd_vel:=/diff_drive_controller/cmd_vel
```

Save the generated occupancy grid map:

```bash
ros2 run nav2_map_server map_saver_cli -f ~/amr_ws/maps/amr_facility_map
```

### 5. AMCL Localization & Autonomous Nav2 Navigation

```bash
ros2 launch amr_bringup navigation.launch.py
```

Send navigation goals via the RViz2 `Nav2 Goal` tool or the C++ `nav_goal_commander` action client in a second sourced terminal (`/map` frame):

```bash
# 1) Narrow passage traversal (0.95 m doorway)
ros2 run amr_bringup nav_goal_commander --ros-args -p goal_x:=5.80 -p goal_y:=0.00 -p goal_yaw:=0.00

# 2) Dynamic obstacle zone
ros2 run amr_bringup nav_goal_commander --ros-args -p goal_x:=10.50 -p goal_y:=0.40 -p goal_yaw:=-1.57

# 3) Symmetric East Bay
ros2 run amr_bringup nav_goal_commander --ros-args -p goal_x:=8.20 -p goal_y:=-5.70 -p goal_yaw:=3.14

# 4) Long Featureless North Corridor
ros2 run amr_bringup nav_goal_commander --ros-args -p goal_x:=9.80 -p goal_y:=2.90 -p goal_yaw:=3.14
```

*(See [Build and Run Guide](docs/BUILD_AND_RUN_GUIDE.md) and [Troubleshooting](docs/TROUBLESHOOTING.md) for additional commands.)*

---

## Demonstration Media

- **Final 5-Minute Split-Screen Demonstration Video (`05:15.83`, `1280×648`, `12.00 FPS` CFR, WebM/VP8, `50.78 MiB`)**: [media/AMR_Graduation_Project_Final_Demo_5min.webm](media/AMR_Graduation_Project_Final_Demo_5min.webm)
  - Side-by-side **Gazebo Sim 3D (left)** + **RViz2 (right)**, no intro/transition slides, no IDE background, `1.75×` playback speed.
  - `00:00 – 01:57`: Live SLAM mapping (`slam_toolbox`, 8/8 waypoints)
  - `01:57 – 05:15`: AMCL localization + Nav2 autonomous navigation across all 4 goals (`Narrow Passage`, `Dynamic Obstacle Zone`, `Symmetric East Bay`, `Long Featureless North Corridor`) — all `SUCCEEDED` with `0` recoveries.
- **Verified Screenshots**:
  - [SLAM Mapping Overview](media/screenshots/slam_mapping.png)
  - [SLAM Narrow Passage & Onboard Camera](media/screenshots/slam_camera_narrow_passage.png)
  - [Nav2 Narrow Passage Traversal](media/screenshots/nav2_narrow_passage.png)
  - [Nav2 Dynamic Obstacle Avoidance](media/screenshots/nav2_dynamic_obstacle.png)
  - [Nav2 Symmetric East Bay](media/screenshots/nav2_east_bay.png)
  - [Nav2 North Corridor Approach](media/screenshots/nav2_north_corridor.png)

---

## Documentation Index

- **[Final Technical Report](docs/FINAL_TECHNICAL_REPORT.md)** — Concise technical report, verified test metrics, and resolved engineering issues
- **[Installation Guide](docs/INSTALLATION_GUIDE.md)** & **[Build and Run Guide](docs/BUILD_AND_RUN_GUIDE.md)**
- **[Technical Architecture](docs/TECHNICAL_ARCHITECTURE.md)** & **[Project Requirements](docs/PROJECT_REQUIREMENTS.md)**
- **[Test Report](docs/TEST_REPORT.md)** — Executed verification matrix (`T-01` through `T-13`)
- **[Project Handover](docs/PROJECT_HANDOVER.md)** & **[Project Progress](docs/PROJECT_PROGRESS.md)**
- **Subsystem Docs**: [Robot Description](docs/ROBOT_DESCRIPTION.md) · [Sensors](docs/SENSOR_CONFIGURATION.md) · [World & Sim](docs/WORLD_AND_SIMULATION.md) · [Control & Odom](docs/CONTROL_AND_ODOMETRY.md) · [EKF](docs/EKF_CONFIGURATION.md) · [SLAM](docs/SLAM_AND_MAPPING.md) · [Localization](docs/LOCALIZATION.md) · [Nav2](docs/NAV2_CONFIGURATION.md) · [Dynamic Obstacles](docs/DYNAMIC_OBSTACLE_AVOIDANCE.md) · [Troubleshooting](docs/TROUBLESHOOTING.md)
- **Course Alignment**: [Course Materials Index](docs/COURSE_MATERIALS_INDEX.md) · [Course Coding Style](docs/COURSE_CODING_STYLE.md)
