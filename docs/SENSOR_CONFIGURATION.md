# Sensor Configuration (`amr_description` & `amr_gazebo`)

All three mandatory sensors are modeled in [sensors.xacro](file:///home/ahmed/amr_ws/src/amr_description/urdf/sensors.xacro), simulated by Gazebo Sim (`gz-sim-sensors-system` + `gz-sim-imu-system`), and bridged to ROS 2 via [bridge.yaml](file:///home/ahmed/amr_ws/src/amr_gazebo/config/bridge.yaml).

---

## 1. 2D LiDAR (`laser_frame`)

- **Gazebo sensor type**: `gpu_lidar`
- **Topic**: `/scan` (`sensor_msgs/msg/LaserScan`)
- **Frame ID**: `laser_frame` (mounted at `x = +0.05 m`, `z = +0.095 m` above `base_link`, unobstructed 360° field of view)
- **Update rate**: `10 Hz`
- **Angular coverage**: `-3.14159 rad` to `+3.14159 rad` (`720` samples, `0.5°` resolution)
- **Range**: `0.12 m` to `12.0 m`, resolution `0.01 m`
- **Noise**: Gaussian range noise (`mean = 0.0`, `stddev = 0.01 m`)
- **Consumers**: `slam_toolbox`, `nav2_amcl`, Nav2 `local_costmap` and `global_costmap`

## 2. Inertial Measurement Unit (`imu_link`)

- **Gazebo sensor type**: `imu`
- **Topic**: `/imu` (`sensor_msgs/msg/Imu`)
- **Frame ID**: `imu_link` (mounted at `x = 0.0`, `y = 0.0`, `z = +0.03 m` inside `base_link`)
- **Update rate**: `50 Hz`
- **Noise parameters (MPU-6050-scale)**:
  - Angular velocity X/Y: Gaussian `stddev = 0.005 rad/s`, `bias_mean = 0.0005`, `bias_stddev = 0.0001`
  - Angular velocity Z (yaw rate): Gaussian `stddev = 0.008 rad/s`, `bias_mean = 0.0008`, `bias_stddev = 0.0002`
  - Linear acceleration X/Y/Z: Gaussian `stddev = 0.02 m/s²`, `bias_mean = 0.005`, `bias_stddev = 0.001`
- **Consumers**: `ekf_filter_node` (`robot_localization`)

## 3. RGB Camera (`camera_link` / `camera_optical_frame`)

- **Gazebo sensor type**: `camera`
- **Topics**: `/camera/image_raw` (`sensor_msgs/msg/Image`), `/camera/camera_info` (`sensor_msgs/msg/CameraInfo`)
- **Frame ID**: `camera_optical_frame` (REP-103 optical orientation `rpy="-pi/2 0 -pi/2"` from `camera_link` at front `x = +0.19 m`, `z = +0.06 m`)
- **Update rate**: `10 Hz`
- **Resolution & FOV**: `320 x 240` (`R8G8B8`), horizontal FOV `1.0472 rad` (`60°`)
- **Noise**: Gaussian pixel noise (`stddev = 0.005`)
- **Consumers**: RViz2 visual monitoring (per project scope, camera is not unnecessarily forced into EKF/SLAM)
