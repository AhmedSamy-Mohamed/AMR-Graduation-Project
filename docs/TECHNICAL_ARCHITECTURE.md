# Technical Architecture

This document defines the proposed ROS 2 package structure, C++ application nodes, simulation pipeline, TF tree, and navigation stack for the Autonomous Mobile Robot Graduation Project on **Ubuntu 26.04.1 LTS / ROS 2 Lyrical**.

---

## 1. Architectural Alignment with Course Style & Official Requirements

- **Course style foundation**:
  - `ament_cmake` C++ packages with clean separation between robot description, simulation, control/fusion, navigation, bringup, and custom C++ utilities.
  - Python launch files using `DeclareLaunchArgument`, `LaunchConfiguration`, `FindPackageShare`, `PathJoinSubstitution`, `IncludeLaunchDescription`, `GroupAction`, `SetRemap`, and `nav2_lifecycle_manager` (following `launch_ws` and `navigation_lab_1`).
  - `gz sim` + `ros_gz_sim` + `ros_gz_bridge` YAML config (following `robot_description_lab_2`).
  - Nav2 Lyrical YAML configuration (`error_code_name_prefixes`, `::` plugin namespaces, `enable_stamped_cmd_vel`, `use_sim_time: true` as taught in `navigation_lab_1`).
- **Upgrades required by the official Graduation Project PDF**:
  1. Parameterized **XACRO** robot description (`robot_description_lab_2` used plain URDF), plus a **Camera** sensor in addition to IMU and 2D LiDAR.
  2. **`ros2_control`** (`gz_ros2_control` + `joint_state_broadcaster` + `diff_drive_controller`) instead of Gazebo's built-in `DiffDrive` plugin, computing odometry from **noisy wheel joint states**.
  3. **`robot_localization` EKF** fusing noisy wheel odometry and noisy IMU to publish `/odometry/filtered` and the sole `odom -> base_link` TF.
  4. **Custom complex SDF world** featuring long featureless corridors, symmetric areas, narrow passages, varying floor textures, and physically detectable moving dynamic obstacles.
  5. **Genuine SLAM (`slam_toolbox`)** map creation + separate **Localization (`map_server` + `amcl`)** + **Nav2** autonomous navigation and dynamic replanning.

---

## 2. Proposed Workspace & Package Architecture

All new graduation-project packages will use a clean, cohesive `amr_` (*Autonomous Mobile Robot*) namespace prefix so they coexist cleanly and unambiguously:

```text
~/amr_ws/src/
├── amr_description/      # Parameterized XACRO robot model, inertia macros, materials, RViz display launch
├── amr_gazebo/           # Custom complex SDF world, dynamic obstacle plugins/actors, ros_gz_bridge config, Gazebo launch
├── amr_control/          # ros2_control YAML, C++ encoder noise & diagnostics/telemetry nodes, EKF (robot_localization) config
├── amr_navigation/       # slam_toolbox config, AMCL config, Nav2 Lyrical config, saved maps/, SLAM & Nav2 launch files
└── amr_bringup/          # Top-level simulation/mapping/localization/navigation launch files, RViz2 configs, C++ mission/demo tools
```

### Package Responsibilities

1. **`amr_description`** (`ament_cmake`):
   - `urdf/amr.urdf.xacro` (top-level robot model), `urdf/materials.xacro`, `urdf/inertial_macros.xacro`, `urdf/sensors.xacro`, `urdf/ros2_control.xacro`.
   - Links: `base_footprint` -> `base_link` -> `left_wheel_link`, `right_wheel_link`, `caster_wheel_link`, `laser_frame`, `imu_link`, `camera_link`, `camera_optical_frame`.
   - `launch/display.launch.py` for standalone URDF/XACRO verification in RViz2.
2. **`amr_gazebo`** (`ament_cmake`):
   - `worlds/amr_warehouse.sdf`: original custom indoor facility with outer walls, long featureless corridor, symmetric twin bays, narrow passage(s), static obstacles, varying floor textures, and moving dynamic obstacles (Gazebo actors/kinematic box models with collision + geometry so `gpu_lidar` detects them).
   - `config/bridge.yaml`: bridges `/clock`, `/scan` (`LaserScan`), `/imu/data_raw` (`Imu`), `/camera/image_raw` (`Image`), `/camera/camera_info` (`CameraInfo`).
   - `launch/sim.launch.py`: starts `gz sim`, `robot_state_publisher`, `ros_gz_sim create`, and `ros_gz_bridge`.
3. **`amr_control`** (`ament_cmake` + C++ nodes):
   - `config/controllers.yaml`: `controller_manager`, `joint_state_broadcaster`, and `diff_drive_controller` (`enable_odom_tf: false` so EKF owns `odom -> base_link`!).
   - `config/ekf.yaml`: `robot_localization::ekf_node` fusing `/diff_drive_controller/odom` (vx, vyaw) and `/imu` (vyaw, orientation/accel as appropriate).
   - **C++ Nodes (course-style `rclcpp::Node` subclasses)**:
     - `encoder_noise_injector` (if needed after verifying `gz_ros2_control` capabilities): or custom `SystemInterface` / wheel-state noise & odometry comparison logger (`odom_evaluator` C++ node logging raw wheel odometry vs. EKF filtered odometry). Let's verify during Phase 6/7 whether `gz_ros2_control` supports sensor noise natively or whether a course-style C++ noise/relay node or custom `ros2_control` hardware/filter approach is cleanest.
     - Important TF rule: **only EKF** publishes `odom -> base_link` (or `odom -> base_footprint`), never `diff_drive_controller` simultaneously!
4. **`amr_navigation`** (`ament_cmake` + C++ nodes if needed):
   - `config/slam_toolbox.yaml`: online async SLAM configuration.
   - `config/amcl.yaml`: `nav2_amcl` parameters tuned for our LiDAR & differential drive motion model.
   - `config/nav2_params.yaml`: full Nav2 Lyrical parameter file (`bt_navigator`, `controller_server` with DWB or Regulated Pure Pursuit, `planner_server`, `behavior_server`, `smoother_server`, `velocity_smoother`, `local_costmap`, `global_costmap`).
   - `maps/`: persistent maps saved via `nav2_map_server/map_saver_cli`.
   - `launch/slam.launch.py`, `launch/localization.launch.py`, `launch/navigation.launch.py`.
5. **`amr_bringup`** (`ament_cmake` + C++ nodes):
   - `launch/bringup.launch.py`: unified top-level launch supporting `mode:=sim|slam|navigation` (and `use_rviz:=true|false`), cleanly starting Gazebo, `ros2_control`, EKF, SLAM or Localization+Nav2, and RViz2 without duplicate nodes.
   - `rviz/amr_navigation.rviz`, `rviz/amr_slam.rviz`: dedicated RViz2 configurations showing RobotModel, TF, LaserScan, Camera, raw vs. filtered Odometry, Map, Global/Local Costmaps, Global/Local Paths, and AMCL particle cloud.
   - Optional C++ mission/demo node (e.g., `nav_goal_commander` using `rclcpp_action` client for `nav2_msgs/action/NavigateToPose`, directly extending the `countdown` action client lab!).

---

## 3. TF Tree & Data Flow

```text
map  ──(AMCL or slam_toolbox)──►  odom  ──(EKF / robot_localization)──►  base_footprint
                                                                               │
                                                                         (fixed joint)
                                                                               ▼
                                                                           base_link
                                           ┌───────────────┬──────────────┬────┴───────┬──────────────┐
                                           ▼               ▼              ▼            ▼              ▼
                                   left_wheel_link  right_wheel_link  caster_link  laser_frame   imu_link / camera_link
```

### Control & Sensor Pipeline

1. **Command path**: Nav2 `controller_server` / `velocity_smoother` (or `teleop_twist_keyboard`) -> `/diff_drive_controller/cmd_vel` (`TwistStamped` or `Twist` matched consistently) -> `diff_drive_controller` -> Gazebo `gz_ros2_control` wheel velocity commands.
2. **Odometry & Fusion path**:
   - Gazebo wheel joints -> noisy wheel encoder joint states -> `diff_drive_controller` -> `/diff_drive_controller/odom` (`enable_odom_tf: false`).
   - Gazebo IMU (`gz::sim` IMU sensor with Gaussian noise) -> `ros_gz_bridge` -> `/imu`.
   - `ekf_filter_node` (`robot_localization`) fuses `/diff_drive_controller/odom` + `/imu` -> publishes `/odometry/filtered` + TF `odom -> base_footprint`.
3. **Perception & Navigation path**:
   - Gazebo `gpu_lidar` -> `ros_gz_bridge` -> `/scan` -> `slam_toolbox` / `amcl` / `local_costmap` & `global_costmap`.
   - Gazebo `camera` -> `ros_gz_bridge` -> `/camera/image_raw` + `/camera/camera_info`.
