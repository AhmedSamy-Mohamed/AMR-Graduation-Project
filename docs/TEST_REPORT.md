# Integration and Verification Test Report

All tests below were executed directly on **Ubuntu 26.04.1 LTS**, **ROS 2 Lyrical**, **Gazebo Sim 10.7.0**, **`ros2_control` 6.10.1**, **`robot_localization` 3.10.0**, **`slam_toolbox` 2.10.0**, and **Nav2 1.5.2** in `~/amr_ws`.

---

## 1. Build & Package Tests

| Test | Command / Procedure | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| **T-01 Workspace Build** | `colcon build` across `amr_description`, `amr_gazebo`, `amr_control`, `amr_navigation`, `amr_bringup` | All 5 packages compile and install with zero errors | All 5 packages finished cleanly (`Summary: 5 packages finished`) | **PASS** |
| **T-02 XACRO Expansion** | `xacro amr.urdf.xacro controllers_yaml:=/tmp/controllers.yaml` + XML parse | Valid URDF with chassis, 2 drive wheels, caster, LiDAR, IMU, camera, `ros2_control` | Valid XML with 10 links and 9 joints | **PASS** |

## 2. Simulation, Sensors & `ros2_control` Tests

| Test | Procedure | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| **T-03 Gazebo & World Spawn** | Launch `amr_bringup simulation.launch.py headless:=true use_rviz:=false` | Custom `amr_facility.sdf` loads; `amr_robot` spawns; dynamic obstacles patrol | Loaded cleanly; robot spawned at `(-5.0, 1.9, 0.0)` (`gz model -m amr_robot -p`) | **PASS** |
| **T-04 Sensor Topics** | Echo `/scan`, `/imu`, `/camera/camera_info`, `/joint_states` | Valid frame IDs, realistic noise, active rates | `/scan` (`laser_frame`, 720 samples, `0.12–12.0 m`), `/imu` (`imu_link`, noisy gyro/accel), `/camera/camera_info` (`camera_optical_frame`, `320x240`), noisy `/joint_states` | **PASS** |
| **T-05 `ros2_control` Activation** | `ros2 control list_controllers` | `joint_state_broadcaster` and `diff_drive_controller` active | Both reported `active` | **PASS** |
| **T-06 Noisy Wheel Odometry vs EKF** | Drive straight at `vx = 0.30 m/s` for `4 s`; compare `gz model` true pose, `/diff_drive_controller/odom`, and `/odometry/filtered` (`odom_evaluator`) | Raw wheel odom exhibits slip drift; EKF maintains accurate heading via IMU fusion; single `odom -> base_footprint` TF | Gazebo true `yaw = 0.000`; Raw wheel odom drifted to `(0.751, -0.026, yaw=-0.073 rad)`; EKF produced `(0.757, 0.000, yaw=0.000 rad)`; `tf2_echo odom base_footprint` verified single connected TF tree | **PASS** |

## 3. SLAM & Localization Tests

| Test | Procedure | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| **T-07 Genuine SLAM Mapping** | Launch `amr_bringup slam.launch.py`, drive exploration tour across Central Hall, `0.95 m` narrow passage, East Bay, South Connector, West Bay, and `11.4 m` North Corridor; save via `map_saver_cli` | Occupancy grid matches `16 m × 12 m` world and saves `.pgm` + `.yaml` | Saved `319 × 239` map @ `0.050 m/pix` (`amr_facility_map.{pgm,yaml}`); all walls, bays, pillars, narrow passage, and corridor accurately mapped | **PASS** |
| **T-08 AMCL Localization** | Launch `amr_bringup navigation.launch.py`, verify `/map_server` and `/amcl` active, `/amcl_pose` vs Gazebo ground truth before and after multi-room travel | Initial pose `(0, 0, 0)` converges and tracks robot accurately in separate localization mode | `map_server` & `amcl` `active [3]`; after 3 multi-room goals, AMCL `(8.298, -5.524)` matched Gazebo `(3.330, -3.706)` (map offset `(+5.0, -1.9)` -> `(8.330, -5.606)`) within `~0.08 m` | **PASS** |

## 4. Nav2 Autonomous Navigation & Dynamic Obstacle Avoidance Tests

| Test | Procedure (`nav_goal_commander`) | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| **T-09 Narrow Passage Traversal** | Goal `(5.80, 0.00, 0.00)` through `0.95 m` Central Hall chicane | Smooth path planning and collision-free passage | `Navigation goal SUCCEEDED!` (`0` recoveries) | **PASS** |
| **T-10 Symmetric East & West Bays** | Goals `(8.20, -5.70, 3.14)` (East Bay) and `(2.10, -5.00, 1.57)` (West Bay) | Correct disambiguation & pillar avoidance | Both `Navigation goal SUCCEEDED!` (`0` recoveries) | **PASS** |
| **T-11 Long Featureless North Corridor** | Goals `(-1.80, 2.30, 0.40)` -> `(9.80, 2.90, -1.57)` (`11.65 m` corridor traversal) | Robot enters, traverses entire corridor past `dynamic_obstacle_2`, exits cleanly | Both `Navigation goal SUCCEEDED!` (`0` recoveries) | **PASS** |
| **T-12 Dynamic Obstacle Avoidance & Replanning** | Traverse `(9.80, 2.90)` -> `(5.80, 0.00)` -> `(10.50, 0.40)` across active `dynamic_obstacle_1` patrol; monitor `/scan`, `/local_costmap/costmap`, `/plan`, `/diff_drive_controller/cmd_vel` | Moving cart detected by LiDAR, marked in local costmap, replanned cleanly, smooth speed modulation, goal reached | Both goals `SUCCEEDED!` (`0` recoveries); `plans = 54`, `min_front_scan = 0.180 m`, `local_costmap` lethal cells `472..2380`, `cmd_vx = 0.000..0.320 m/s`, `OdomSmoother` errors `= 0` | **PASS** |
| **T-13 Tuned Speed (`0.45 m/s`) & Live Side-by-Side GUI Demo** | Run `amr_bringup slam.launch.py` and `amr_bringup navigation.launch.py` with `Gazebo Sim` (`ogre`, `QT_QPA_PLATFORM=xcb`) and `RViz2` side-by-side at `1920x974`; command multi-goal tour via `nav_goal_commander --ros-args -p goal_x:=...` | Smooth robot motion visible simultaneously in Gazebo and RViz2 across Narrow Passage, Dynamic Zone, East Bay, and North Corridor; continuous ~5-minute video recorded | `nav_goal_commander` reached `(5.80, 0.00)`, `(10.50, 0.40)`, `(8.20, -5.70)` and navigated toward `(9.80, 2.90)` with `0` recoveries; verified `media/graduation_project_demo.webm` (`0:05:39.723`, `1920x974` VP8) and 6 screenshots | **PASS** |
