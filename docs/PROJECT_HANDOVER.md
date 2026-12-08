# Project Handover Document (`~/amr_ws`)

## 1. Project Overview

- **Project Objective**: Complete autonomous differential-drive mobile robot (AMR) graduation project implementing a 3D Gazebo simulation, custom `ros2_control` noisy hardware plugin + EKF sensor fusion, 2D LiDAR SLAM mapping, AMCL localization, Nav2 autonomous navigation with dynamic obstacle avoidance, and unified launch/demonstration tooling.
- **Official Requirements**: Defined in `/home/ahmed/Graduation_Project/Graduation project - Robotics for proffesionals ROS2.pdf` and summarized in `docs/PROJECT_REQUIREMENTS.md`.
- **Target ROS 2 Distribution & OS**: Ubuntu 26.04.1 LTS (Resolute Raccoon, `x86_64`), **ROS 2 Lyrical**, Gazebo Sim 10.7.0, `ros2_control` 6.10.1, `diff_drive_controller` 6.9.0, `robot_localization` 3.10.0, `slam_toolbox` 2.10.0, Nav2 1.5.2, `xacro` 2.1.1.
- **Workspace Path**: `/home/ahmed/amr_ws` (separate Git repository on branch `main`).
- **Preserved Reference Paths (Untouched)**:
  - `/home/ahmed/ros2_ws` (Turtle-Navigator repository — completely unmodified, `git status` clean)
  - `/home/ahmed/Graduation_Project` (original course materials and extracted labs — completely unmodified)
- **Package Architecture**:
  - `amr_description` — Modular XACRO URDF (`10` links, `9` joints, LiDAR, noisy IMU, RGB camera, `ros2_control`)
  - `amr_gazebo` — `16 m × 12 m` `amr_facility.sdf` world, 4 procedural textures, 2 `TrajectoryFollower` carts, `bridge.yaml`, `gui.config`
  - `amr_control` — `NoisyGazeboSimSystem` C++ `hardware_interface` plugin, `controllers.yaml`, `ekf.yaml`, `odom_evaluator` C++ node
  - `amr_navigation` — `slam_toolbox.yaml`, `amcl.yaml`, `nav2_params.yaml`, saved `maps/amr_facility_map.{pgm,yaml}`, launch files
  - `amr_bringup` — Unified `simulation.launch.py`, `slam.launch.py`, `navigation.launch.py`, `nav_goal_commander` C++ `rclcpp_action` client, `amr_slam.rviz`, `amr_navigation.rviz`

---

## 2. Exact Current Progress

**Every mandatory phase (Phases 0–13) is implemented, compiled, and verified.**

| Component | Key Files | Build Status | Verified Runtime Evidence |
|---|---|---|---|
| `amr_description` | `urdf/amr.urdf.xacro`, `sensors.xacro`, `inertial_macros.xacro`, `materials.xacro`, `ros2_control.xacro`, `launch/display.launch.py`, `rviz/display.rviz` | Built & clean | `xacro` expansion validated (`10` links, `9` joints); robot spawns cleanly in Gazebo and RViz2. |
| `amr_gazebo` | `worlds/amr_facility.sdf`, `worlds/textures/*.png`, `config/bridge.yaml`, `config/gui.config`, `launch/sim.launch.py` | Built & clean | All 4 floor textures load with zero errors (`ogre` GUI renderer); 2 dynamic patrol carts active; `/scan`, `/imu`, `/camera/image_raw`, `/clock` bridged. |
| `amr_control` | `include/amr_control/noisy_gazebo_sim_system.hpp`, `src/noisy_gazebo_sim_system.cpp`, `src/odom_evaluator.cpp`, `config/controllers.yaml`, `config/ekf.yaml`, `launch/control.launch.py` | Built & clean | `joint_state_broadcaster` and `diff_drive_controller` `active`; straight drive verified raw odom drift (`yaw=-0.073 rad`) corrected by EKF (`yaw=0.000 rad`); `odom -> base_footprint` TF owned solely by `ekf_filter_node`. |
| `amr_navigation` | `config/{slam_toolbox,amcl,nav2_params}.yaml`, `maps/amr_facility_map.{pgm,yaml}`, `launch/{slam,localization,navigation}.launch.py` | Built & clean | `slam_toolbox` generated `319×239 @ 0.050 m/pix` map; `amcl` localized within `~0.08 m`; Nav2 reached all test zones with `0` recoveries at `0.45 m/s` cruise speed and replanned `54` times past `dynamic_obstacle_1`. |
| `amr_bringup` | `src/nav_goal_commander.cpp`, `launch/{simulation,slam,navigation}.launch.py`, `rviz/{amr_slam,amr_navigation}.rviz` | Built & clean | Unified launches verified end-to-end in GUI (`QT_QPA_PLATFORM=xcb`) and headless modes; supports `rviz_config:=` argument for custom monitor layouts. |
| Maps | `maps/amr_facility_map.{pgm,yaml}`, `src/amr_navigation/maps/amr_facility_map.{pgm,yaml}` | Persistent | Validated via SLAM tour and AMCL/Nav2 execution. |
| Media | `media/graduation_project_demo.webm` (`5m 39.7s`, `1920×974` VP8), `media/screenshots/*.png` (6 images) | Verified | Visually inspected key frames and confirmed valid WebM/VP8 container via `gst-discoverer-1.0`. |
| Docs | `docs/{FINAL_TECHNICAL_REPORT,PROJECT_HANDOVER,PROJECT_PROGRESS,TEST_REPORT,TECHNICAL_ARCHITECTURE,...}.md`, `README.md` | Complete | All architecture, setup, troubleshooting, test evidence, and final report documents written. |

---

## 3. Verified Commands to Run the System

Always source ROS 2 Lyrical and workspace install setup first (export `QT_QPA_PLATFORM=xcb` and `LIBGL_ALWAYS_SOFTWARE=1` when running Gazebo/RViz2 inside a Wayland VirtualBox VM without 3D hardware acceleration):

```bash
source /opt/ros/lyrical/setup.bash
source ~/amr_ws/install/setup.bash
export QT_QPA_PLATFORM=xcb
export LIBGL_ALWAYS_SOFTWARE=1
```

- **Build entire workspace**:
  ```bash
  cd ~/amr_ws && colcon build --symlink-install
  ```
- **Run Simulation + Control only**:
  ```bash
  ros2 launch amr_bringup simulation.launch.py
  ```
- **Run SLAM Mapping**:
  ```bash
  ros2 launch amr_bringup slam.launch.py
  # Save map once exploration completes:
  ros2 run nav2_map_server map_saver_cli -f ~/amr_ws/maps/amr_facility_map
  ```
- **Run AMCL Localization + Nav2 Autonomous Navigation**:
  ```bash
  ros2 launch amr_bringup navigation.launch.py
  ```
- **Send an Autonomous Goal via C++ Action Client** (note ROS 2 parameter syntax):
  ```bash
  ros2 run amr_bringup nav_goal_commander --ros-args -p goal_x:=5.80 -p goal_y:=0.00 -p goal_yaw:=0.00
  ```

---

## 4. Known Runtime Notes

1. **Run SLAM and Navigation in Separate Sessions**: Inside a `5.2 GiB` RAM VM, close `slam.launch.py` cleanly before launching `navigation.launch.py` so swap thrashing does not stall Gazebo server startup or RViz2 initialization.
2. **Coordinate Offsets**: `amr_robot` spawns at Gazebo world `(-5.0, 1.9, 0.05)`, which corresponds to `/map` origin `(0.0, 0.0, 0.0)`. Key open `/map` goals: `(5.80, 0.00)` (through `0.95 m` narrow passage), `(10.50, 0.40)` (dynamic obstacle zone), `(8.20, -5.70)` (Symmetric East Bay), `(2.10, -5.00)` (Symmetric West Bay), `(-1.80, 2.30) <-> (9.80, 2.90)` (Long North Corridor).

---

## 5. External Publishing Status

- Local Git repository `/home/ahmed/amr_ws` is clean and committed on branch `main`.
- **No external uploads (GitHub push or Google Drive upload) have been performed**, respecting project safety constraints awaiting explicit user authorization.
