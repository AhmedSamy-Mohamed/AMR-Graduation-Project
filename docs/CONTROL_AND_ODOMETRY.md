# Control and Wheel Odometry (`amr_control`)

## 1. Overview

The `amr_control` package implements the mandatory `ros2_control` architecture on Gazebo Sim using:
- **Custom Hardware Interface Plugin**: `amr_control::NoisyGazeboSimSystem` ([noisy_gazebo_sim_system.cpp](file:///home/ahmed/amr_ws/src/amr_control/src/noisy_gazebo_sim_system.cpp)) extending `gz_ros2_control::GazeboSimSystemInterface`.
- **Controllers** ([controllers.yaml](file:///home/ahmed/amr_ws/src/amr_control/config/controllers.yaml)):
  - `joint_state_broadcaster` (`joint_state_broadcaster/JointStateBroadcaster`)
  - `diff_drive_controller` (`diff_drive_controller/DiffDriveController`)
- **C++ Odometry Evaluator**: `odom_evaluator` ([odom_evaluator.cpp](file:///home/ahmed/amr_ws/src/amr_control/src/odom_evaluator.cpp)) comparing raw noisy wheel odometry (`/diff_drive_controller/odom`) against EKF-filtered odometry (`/odometry/filtered`).

## 2. Noisy Wheel Encoder Simulation

Instead of bypassing wheel state feedback with noiseless ground truth, `NoisyGazeboSimSystem::read()` reads the true Gazebo wheel joint positions and velocities from Gazebo's `EntityComponentManager` (`JointPosition` and `JointVelocity`) and injects realistic encoder imperfections before updating the `ros2_control` state interfaces:
- Gaussian position readout noise (`position_noise_stddev = 0.002 rad`)
- Gaussian velocity readout noise (`velocity_noise_stddev = 0.03 rad/s`)
- Asymmetric wheel slip / effective radius drift (`wheel_slip_bias = 0.015`) plus random walk accumulated only during motion.

Consequently:
1. `/joint_states` published by `joint_state_broadcaster` reflects realistic noisy encoder readings.
2. `/diff_drive_controller/odom` is computed directly from those noisy joint states and exhibits realistic heading/position drift over travel distance.

## 3. Differential Drive Controller Configuration

- `left_wheel_names: ["left_wheel_joint"]`, `right_wheel_names: ["right_wheel_joint"]`
- `wheel_separation: 0.31 m`, `wheel_radius: 0.06 m`
- `enable_odom_tf: false` — disabled so `ekf_filter_node` is the single publisher of `odom -> base_footprint`.
- Velocity & acceleration limits tuned for smooth indoor navigation (`linear.x.max_velocity: 0.48 m/s`, `max_acceleration: 0.9 m/s²`, `angular.z.max_velocity: 1.2 rad/s`, `max_acceleration: 2.2 rad/s²`).
- Command topic: `/diff_drive_controller/cmd_vel` (`geometry_msgs/msg/TwistStamped`, matching ROS 2 Lyrical's `diff_drive_controller`).
