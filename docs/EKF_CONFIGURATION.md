# EKF Sensor Fusion (`robot_localization`)

## 1. Configuration Overview

Configured in [ekf.yaml](file:///home/ahmed/amr_ws/src/amr_control/config/ekf.yaml) and launched as a managed `LifecycleNode` (`autostart=True`) in [control.launch.py](file:///home/ahmed/amr_ws/src/amr_control/launch/control.launch.py).

- **Frames**:
  - `map_frame: map`
  - `odom_frame: odom`
  - `base_link_frame: base_footprint`
  - `base_link_frame_output: base_footprint` *(required in `robot_localization` 3.10.0 on ROS 2 Lyrical so the published TF matches `base_footprint` instead of defaulting to `base_link`)*
  - `world_frame: odom`
- **Mode & Rate**: `two_d_mode: true`, `frequency: 30.0 Hz`, `publish_tf: true`, `use_sim_time: true`.

## 2. Selected Sensor Inputs

| Input | Topic | Fused Variables | Rationale |
|---|---|---|---|
| `odom0` | `/diff_drive_controller/odom` | `vx`, `vy`, `vyaw` | Provides continuous linear velocity from noisy wheel encoders while leaving position free to be corrected by fused heading. |
| `imu0` | `/imu` | `yaw` (`imu0_relative: true`), `vyaw` | Provides unbiased yaw and yaw-rate from the noisy 6-DOF IMU, compensating for asymmetric wheel slip drift. |

## 3. Verified Fusion Behavior

During a `4 s` straight-line drive (`vx = 0.30 m/s`), the C++ `odom_evaluator` node recorded:
- **Raw Wheel Odometry (`/diff_drive_controller/odom`)**: `x = 0.751 m, y = -0.026 m, yaw = -0.073 rad` (drifted due to wheel slip bias).
- **EKF Filtered Odometry (`/odometry/filtered`)**: `x = 0.757 m, y = 0.000 m, yaw = 0.000 rad` (matching Gazebo's true straight heading).
- **TF Ownership**: Only `ekf_filter_node` publishes `odom -> base_footprint`; `diff_drive_controller` has `enable_odom_tf: false`.
