# Project Overview

## Objective

Design, implement, and validate a complete autonomous differential-drive mobile robot system in **ROS 2 Lyrical** and **Gazebo Sim**, integrating parameterized robot modeling, sensor simulation, `ros2_control` with noisy wheel encoders, EKF sensor fusion, SLAM mapping, AMCL localization, and Nav2 autonomous navigation with dynamic obstacle avoidance and replanning.

## System Architecture

The workspace (`~/amr_ws`) is organized into five `ament_cmake` packages following the course coding conventions:

1. `amr_description`: Parameterized XACRO/URDF robot description (`amr_robot`), analytical inertia macros, 2D LiDAR, noisy IMU, RGB camera, and `ros2_control` hardware tags.
2. `amr_gazebo`: Original `16 m × 12 m` indoor facility SDF world (`amr_facility.sdf`) with all five mandatory challenges (long featureless corridor, symmetric bays, narrow passage, 4 varying floor textures, and 2 physically detectable moving carts) plus `ros_gz_bridge` configuration.
3. `amr_control`: `NoisyGazeboSimSystem` (`gz_ros2_control` C++ plugin injecting encoder noise and slip drift), `joint_state_broadcaster`, `diff_drive_controller`, `robot_localization` EKF (`ekf_filter_node`), and C++ `odom_evaluator`.
4. `amr_navigation`: `slam_toolbox` mapping config, `nav2_amcl` + `map_server` localization config, full Nav2 Lyrical parameter suite, and persistent saved maps.
5. `amr_bringup`: Unified simulation, SLAM, and navigation launch files, RViz2 visualization presets, and C++ `nav_goal_commander` action client.
