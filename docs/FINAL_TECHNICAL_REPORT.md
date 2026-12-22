# Autonomous Mobile Robot (AMR) — Technical Report

**Platform**: ROS 2 Lyrical · Gazebo Sim 10.7.0 · `ros2_control` 6.10.1 · `robot_localization` 3.10.0 · `slam_toolbox` 2.10.0 · Nav2 1.5.2  
**Workspace**: `/home/ahmed/amr_ws` · **Language**: C++ (`rclcpp` / `rclcpp_action` / `hardware_interface`) & Python Launch Descriptions

---

## 1. Executive Summary & System Objectives

This project implements a complete, modular Autonomous Mobile Robot (AMR) software stack in ROS 2 Lyrical inside a custom `16 m × 12 m` indoor facility simulated in Gazebo Sim. Strictly adhering to the graduation project specifications and course conventions, the system integrates realistic wheel-encoder noise and slip modeling, Extended Kalman Filter (EKF) sensor fusion, real-time 2D LiDAR SLAM mapping, AMCL particle-filter localization, and Nav2 autonomous path planning with dynamic obstacle avoidance and smooth motion control.

---

## 2. System Architecture & Package Design

The workspace is structured into five single-responsibility ROS 2 packages:

1. **`amr_description`**: Modular XACRO robot model (`amr.urdf.xacro`, `inertial_macros.xacro`, `materials.xacro`, `sensors.xacro`, `ros2_control.xacro`) defining a `0.36 m × 0.26 m` differential-drive base (`10` links, `9` joints, `base_footprint` root, `0.06 m` drive wheels separated by `0.31 m`, low-friction rear caster), a 360° 2D `gpu_lidar` (`720` samples, `0.12–12.0 m`, `10 Hz`), a 6-DOF noisy `imu` (`50 Hz`), and a `320×240` RGB forward camera (`10 Hz`).
2. **`amr_gazebo`**: Original `amr_facility.sdf` world containing four distinct procedural floor textures (`concrete`, `corridor_slate`, `checker_west`, `hazard_east`), a `0.95 m` narrow chicane passage, mirror-symmetric West and East bays with pillars, an `11.4 m` featureless North Corridor, and two continuous `TrajectoryFollower` dynamic carts (`dynamic_obstacle_1`, `dynamic_obstacle_2`), paired with `ros_gz_bridge` (`bridge.yaml`) and OGRE-tuned `gui.config`.
3. **`amr_control`**: Implements `NoisyGazeboSimSystem` (`hardware_interface::SystemInterface` C++ plugin), injecting asymmetric right/left wheel slip bias (`±1.5%`) and Gaussian noise on wheel feedback while passing clean commands via `std::isfinite` safety guards. `diff_drive_controller` (`enable_odom_tf: false`) computes raw noisy wheel odometry, while `robot_localization::EkfNode` (`LifecycleNode`) fuses `/diff_drive_controller/odom` (`vx`, `vyaw`) and `/imu` (`vyaw`, `ax`) into `/odometry/filtered` and owns the sole `odom -> base_footprint` TF transform. A C++ `odom_evaluator` node logs drift deltas live.
4. **`amr_navigation`**: Configures `slam_toolbox` (`online_async_launch`), `map_server` + `amcl`, and core Nav2 lifecycle servers (`controller_server` using `DWBLocalPlanner`, `planner_server` using `NavfnPlanner`, `smoother_server`, `behavior_server`, `bt_navigator`, `waypoint_follower`, `velocity_smoother` with `enable_stamped_cmd_vel: true`). Navigation limits are tuned for smooth, safe indoor motion (`0.45 m/s` max linear velocity, `1.1 rad/s` max yaw rate, `0.24 m` robot radius, `0.38 m` local / `0.42 m` global inflation radii).
5. **`amr_bringup`**: Provides end-to-end launch entry points (`simulation.launch.py`, `slam.launch.py`, `navigation.launch.py`), aligned RViz2 configurations (`amr_slam.rviz`, `amr_navigation.rviz`), and the C++ `nav_goal_commander` `NavigateToPose` action client.

---

## 3. Verification Results & Key Observations

- **Sensor Fusion vs. Raw Odometry (`odom_evaluator`)**: During a `4 s` straight-line drive (`vx = 0.30 m/s`), raw wheel odometry drifted laterally to `(0.751, -0.026 m, yaw = -0.073 rad)` due to asymmetric slip, whereas EKF fusion with IMU angular velocity maintained `(0.757, 0.000 m, yaw = 0.000 rad)`, matching Gazebo ground truth (`yaw = 0.000 rad`).
- **SLAM Mapping**: Teleoperated/guided facility exploration mapped all halls, pillars, narrow passageways, and corridors into `/home/ahmed/amr_ws/maps/amr_facility_map.{pgm,yaml}` (`319 × 239` cells at `0.050 m/pix`).
- **AMCL Localization**: Multi-room navigation converged and maintained pose alignment within `~0.08 m` of Gazebo ground truth (`/amcl_pose` `(8.298, -5.524)` vs Gazebo map-offset equivalent `(8.330, -5.606)`).
- **Autonomous Navigation & Dynamic Replanning**: Across multi-goal runs covering the `0.95 m` Narrow Passage `(5.80, 0.00)`, Dynamic Obstacle Zone `(10.50, 0.40)`, Symmetric West/East Bays `(2.10, -5.00)` / `(8.20, -5.70)`, and Long Featureless North Corridor `(-1.80, 2.30) -> (9.80, 2.90)`, goals succeeded with `0` recovery behaviors. During active patrol interception by `dynamic_obstacle_1`, Nav2 generated `54` global replan updates, tracked `0.180 m` minimum front scan clearance, populated `472–2380` local costmap lethal cells, and smoothly modulated linear/angular velocities to zero collisions (`OdomSmoother` errors `= 0`).
- **Live GUI Demonstration**: Verified side-by-side `Gazebo Sim` (`ogre` renderer, `QT_QPA_PLATFORM=xcb`) and `RViz2` visualization in a continuous `5m 39.7s` (`1920×974` VP8) demonstration recording ([graduation_project_demo.webm](../media/graduation_project_demo.webm)) covering live SLAM mapping, map saving, and multi-goal autonomous navigation at `0.45 m/s`.

---

## 4. Technical Challenges Resolved & Future Extensions

- **Gazebo / VirtualBox Rendering**: `ogre2` produced blank viewports under VirtualBox without 3D hardware acceleration; switching the GUI renderer explicitly to `ogre` (`--render-engine ogre`) with procedural PBR textures restored full 3D rendering while retaining `ogre2` for headless `Sensors` simulation.
- **ROS 2 Lyrical API Updates**: Adapted launch descriptions for `robot_localization` 3.10.0 (`LifecycleNode` with `autostart=True` and `base_link_frame_output`), `diff_drive_controller` 6.9.0 (`TwistStamped` velocity commands), and Nav2 1.5.2 lifecycle management (`ParameterFile(..., allow_substs=True)`).
- **VM Memory Management**: Running SLAM (`slam_toolbox` + Gazebo + RViz2) and Nav2 sequentially back-to-back within `5.2 GiB` RAM caused swap pressure and an RViz2 segfault; launching each operational mode cleanly in isolation resolved memory contention completely.
- **Physical Hardware Readiness**: Deploying onto physical hardware matching the reference BOM requires replacing `NoisyGazeboSimSystem` with a real motor driver `SystemInterface` while keeping URDF, `ekf.yaml`, `nav2_params.yaml`, and `amr_navigation` intact.
