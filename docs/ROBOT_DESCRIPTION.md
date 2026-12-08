# Robot Description (`amr_description`)

## 1. Overview

The `amr_description` package defines a parameterized differential-drive Autonomous Mobile Robot (`amr_robot`) in **XACRO/URDF** format following **REP-103** (`+X` forward, `+Y` left, `+Z` up).

## 2. Kinematic & Physical Parameters

Defined in [amr.urdf.xacro](file:///home/ahmed/amr_ws/src/amr_description/urdf/amr.urdf.xacro):

| Parameter | Value | Description |
|---|---|---|
| `chassis_length` | `0.36 m` | Main body length along X |
| `chassis_width` | `0.26 m` | Main body width along Y |
| `chassis_height` | `0.09 m` | Main body height along Z |
| `chassis_mass` | `4.0 kg` | Chassis mass (CoM offset `-0.02 m` behind axle for rear caster stability) |
| `wheel_radius` | `0.06 m` | Drive wheel radius |
| `wheel_width` | `0.032 m` | Drive wheel thickness |
| `wheel_separation` | `0.31 m` | Distance between left and right wheel centers |
| `wheel_mass` | `0.35 kg` | Mass per drive wheel (`mu1 = 1.2`, `mu2 = 1.2`) |
| `caster_radius` | `0.025 m` | Passive rear caster sphere radius (`mu1 = 0.001`, `mu2 = 0.001`) |
| Effective footprint radius | `0.24 m` | Used in Nav2 local/global costmaps for safe narrow-passage clearance |

## 3. Link & Joint Hierarchy

- `base_footprint` (ground plane projection, `z = 0.0`)
  - `base_joint` (`fixed`, `z = 0.06 m`) -> `base_link` (wheel-axle center)
    - `left_wheel_joint` (`continuous`, axis `0 1 0`, `xyz="0.04 +0.155 0"`) -> `left_wheel_link`
    - `right_wheel_joint` (`continuous`, axis `0 1 0`, `xyz="0.04 -0.155 0"`) -> `right_wheel_link`
    - `caster_wheel_joint` (`fixed`, `xyz="-0.14 0 -0.035"`) -> `caster_wheel_link`
    - `front_indicator_joint` (`fixed`) -> `front_indicator_link`
    - `laser_joint` (`fixed`, `xyz="0.05 0 0.095"`) -> `laser_frame` (360° 2D LiDAR)
    - `imu_joint` (`fixed`, `xyz="0 0 0.03"`) -> `imu_link` (6-DOF IMU)
    - `camera_joint` (`fixed`, `xyz="0.19 0 0.06"`) -> `camera_link` -> `camera_optical_joint` -> `camera_optical_frame`

## 4. Macros & Modularity

- [inertial_macros.xacro](file:///home/ahmed/amr_ws/src/amr_description/urdf/inertial_macros.xacro): analytical inertia tensors (`inertial_box`, `inertial_cylinder`, `inertial_sphere`).
- [materials.xacro](file:///home/ahmed/amr_ws/src/amr_description/urdf/materials.xacro): shared RViz2/Gazebo color definitions.
- [sensors.xacro](file:///home/ahmed/amr_ws/src/amr_description/urdf/sensors.xacro): parameterized `amr_lidar`, `amr_imu`, and `amr_camera` Gazebo sensor macros with `<preserveFixedJoint>true</preserveFixedJoint>`.
- [ros2_control.xacro](file:///home/ahmed/amr_ws/src/amr_description/urdf/ros2_control.xacro): `NoisyGazeboSimSystem` hardware plugin declaration and `gz_ros2_control::GazeboSimROS2ControlPlugin` attachment.

## 5. Standalone Inspection

```bash
ros2 launch amr_description display.launch.py
```
