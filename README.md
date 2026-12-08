# Autonomous Mobile Robot — ROS 2 Graduation Project

A complete, modular autonomous differential-drive mobile robot (AMR) system built on **ROS 2 Lyrical**, **Gazebo Sim 10.7**, **`ros2_control` 6.10**, **`robot_localization` (EKF) 3.10**, **`slam_toolbox` 2.10**, and **Nav2 1.5**, following the Robotics for Professionals Diploma curriculum.

> **Status**: Complete and verified end-to-end in `/home/ahmed/amr_ws` (Simulation, Noisy `ros2_control` Hardware Plugin + EKF Fusion, SLAM Mapping, AMCL Localization, Nav2 Autonomous Navigation & Dynamic Obstacle Avoidance, Live 5-Minute Demo Video & Technical Report).

---

## Workspace Structure

```text
~/amr_ws/
├── src/
│   ├── amr_description/   # Parameterized XACRO URDF (diff-drive base, 2D LiDAR, IMU, RGB camera, ros2_control)
│   ├── amr_gazebo/        # 16m x 12m indoor facility SDF world, procedural textures, dynamic carts, gz bridge
│   ├── amr_control/       # NoisyGazeboSimSystem C++ hardware plugin, diff_drive_controller, EKF fusion, odom_evaluator
│   ├── amr_navigation/    # slam_toolbox, AMCL, Nav2 (DWB + Navfn + VelocitySmoother), saved facility maps
│   └── amr_bringup/       # Unified launch files, aligned RViz2 configs, C++ nav_goal_commander client
├── maps/                  # Persistent SLAM map (amr_facility_map.pgm / .yaml, 319x239 @ 0.05m/px)
├── media/                 # 5m40s live demonstration video & verified Gazebo+RViz2 screenshots
├── docs/                  # Architecture, technical report, test report, handover & course references
├── README.md
└── .gitignore
```

---

## Quick Start

### 1. Build the Workspace

```bash
source /opt/ros/lyrical/setup.bash
cd ~/amr_ws
colcon build --symlink-install
source ~/amr_ws/install/setup.bash
```

> **Note for VirtualBox / Wayland without 3D acceleration**: Export `export QT_QPA_PLATFORM=xcb LIBGL_ALWAYS_SOFTWARE=1` before running Gazebo GUI or RViz2.

### 2. Simulation & EKF Odometry Check

```bash
ros2 launch amr_bringup simulation.launch.py
```

### 3. Live SLAM Mapping

```bash
ros2 launch amr_bringup slam.launch.py
# Save generated map:
ros2 run nav2_map_server map_saver_cli -f ~/amr_ws/maps/amr_facility_map
```

### 4. AMCL Localization & Autonomous Navigation

```bash
ros2 launch amr_bringup navigation.launch.py
```

Command autonomous goals in `/map` coordinates using the C++ `rclcpp_action` client:

```bash
# Narrow passage traversal (0.95 m doorway)
ros2 run amr_bringup nav_goal_commander --ros-args -p goal_x:=5.80 -p goal_y:=0.00 -p goal_yaw:=0.00

# Dynamic obstacle zone
ros2 run amr_bringup nav_goal_commander --ros-args -p goal_x:=10.50 -p goal_y:=0.40 -p goal_yaw:=-1.57

# Symmetric East Bay
ros2 run amr_bringup nav_goal_commander --ros-args -p goal_x:=8.20 -p goal_y:=-5.70 -p goal_yaw:=3.14

# Long Featureless North Corridor
ros2 run amr_bringup nav_goal_commander --ros-args -p goal_x:=9.80 -p goal_y:=2.90 -p goal_yaw:=3.14
```

---

## Demonstration Media

- **Continuous Live Demonstration Video (~5 min 40 s, `1920×974` WebM/VP8)**: [media/graduation_project_demo.webm](media/graduation_project_demo.webm)
- **Verified Screenshots**:
  - [SLAM Mapping Overview](media/screenshots/slam_mapping.png)
  - [SLAM Narrow Passage & Onboard Camera](media/screenshots/slam_camera_narrow_passage.png)
  - [Nav2 Narrow Passage Traversal](media/screenshots/nav2_narrow_passage.png)
  - [Nav2 Dynamic Obstacle Avoidance](media/screenshots/nav2_dynamic_obstacle.png)
  - [Nav2 Symmetric East Bay](media/screenshots/nav2_east_bay.png)
  - [Nav2 North Corridor Approach](media/screenshots/nav2_north_corridor.png)

---

## Documentation Index

- **[Final Technical Report](docs/FINAL_TECHNICAL_REPORT.md)** — Concise system summary, verified metrics, and engineering findings
- **[Project Handover](docs/PROJECT_HANDOVER.md)** — Complete deliverable inventory, commands, and operational notes
- **[Test Report](docs/TEST_REPORT.md)** — Executed verification matrix (`T-01` through `T-13`)
- **[Technical Architecture](docs/TECHNICAL_ARCHITECTURE.md)** & **[Project Requirements](docs/PROJECT_REQUIREMENTS.md)**
- **Guides & Subsystems**: [Installation](docs/INSTALLATION_GUIDE.md) · [Build & Run](docs/BUILD_AND_RUN_GUIDE.md) · [Robot Description](docs/ROBOT_DESCRIPTION.md) · [Sensors](docs/SENSOR_CONFIGURATION.md) · [World & Sim](docs/WORLD_AND_SIMULATION.md) · [Control & Odom](docs/CONTROL_AND_ODOMETRY.md) · [EKF](docs/EKF_CONFIGURATION.md) · [SLAM](docs/SLAM_AND_MAPPING.md) · [Localization](docs/LOCALIZATION.md) · [Nav2](docs/NAV2_CONFIGURATION.md) · [Dynamic Obstacles](docs/DYNAMIC_OBSTACLE_AVOIDANCE.md) · [Troubleshooting](docs/TROUBLESHOOTING.md)
- **Course Alignment**: [Course Materials Index](docs/COURSE_MATERIALS_INDEX.md) · [Course Coding Style](docs/COURSE_CODING_STYLE.md)
