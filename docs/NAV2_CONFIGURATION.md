# Nav2 Autonomous Navigation Configuration

## 1. Overview

The Nav2 stack is configured for **ROS 2 Lyrical** in [nav2_params.yaml](file:///home/ahmed/amr_ws/src/amr_navigation/config/nav2_params.yaml) and launched via [navigation.launch.py](file:///home/ahmed/amr_ws/src/amr_navigation/launch/navigation.launch.py) with `/cmd_vel` remapped to `/diff_drive_controller/cmd_vel`.

## 2. Core Components

- **`bt_navigator`**: Configured with ROS 2 Lyrical `NavigateToPoseNavigator`, `NavigateThroughPosesNavigator`, `bt_search_directories`, `error_code_name_prefixes`, `robot_base_frame: base_footprint`, and `odom_topic: /odometry/filtered`.
- **`planner_server`**: `nav2_navfn_planner::NavfnPlanner` (`use_astar: true`, `tolerance: 0.35`, `allow_unknown: true`).
- **`controller_server`**: `dwb_core::DWBLocalPlanner` (`enable_stamped_cmd_vel: true`, `controller_frequency: 15.0 Hz`) tuned for smooth indoor motion (`max_vel_x: 0.45 m/s`, `max_vel_theta: 1.1 rad/s`, `acc_lim_x: 0.9 m/s²`, `decel_lim_x: -1.1 m/s²`, `xy_goal_tolerance: 0.22 m`, `yaw_goal_tolerance: 0.25 rad`).
- **`smoother_server` & `velocity_smoother`**: Smooths global paths (`SimpleSmoother`) and velocity profiles (`enable_stamped_cmd_vel: true`, `smoothing_frequency: 20.0 Hz`).
- **`behavior_server`**: `Spin`, `BackUp`, `DriveOnHeading`, `Wait`, and `AssistedTeleop` recovery behaviors (`enable_stamped_cmd_vel: true`).

## 3. Costmaps (`robot_radius: 0.24 m`)

- **Local Costmap (`odom` frame, `4 m × 4 m` rolling window @ `0.05 m/cell`, `5 Hz` update)**:
  - `obstacle_layer`: `/scan` (`marking: true`, `clearing: true`, `obstacle_max_range: 5.0 m`, `raytrace_max_range: 6.0 m`).
  - `inflation_layer`: `inflation_radius: 0.38 m`, `cost_scaling_factor: 4.5` — tuned to preserve a navigable center corridor through the `0.95 m` narrow passage while maintaining safe clearance around static and dynamic obstacles.
- **Global Costmap (`map` frame, `0.05 m/cell`, `1 Hz` update)**:
  - `static_layer` + `obstacle_layer` (`/scan`) + `inflation_layer` (`inflation_radius: 0.42 m`, `cost_scaling_factor: 4.0`).
