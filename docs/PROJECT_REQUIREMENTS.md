# Project Requirements Checklist

Source: `~/Graduation_Project/Graduation project - Robotics for proffesionals ROS2.pdf` and `~/Graduation_Project/Hardware_BOM.pdf`.

---

## 1. Mandatory Requirements (Simulation — Differential Drive)

| ID | Category | Requirement | Verification Criteria | Status |
|---|---|---|---|---|
| **M-1.1** | Robot Model (XACRO) | Parameterized URDF/XACRO model for a differential-drive mobile robot. | `.xacro` compiles cleanly via `xacro` into valid URDF with configurable dimensions/properties. | Pending |
| **M-1.2** | Drive & Caster Wheels | Two actuated drive wheels and at least one passive caster wheel with realistic chassis, inertia, collision, visual, and friction parameters. | Robot spawns stably in Gazebo without sinking, tipping, or caster drag. | Pending |
| **M-1.3** | IMU Sensor | Simulated IMU sensor with realistic noise parameters. | `/imu` (`sensor_msgs/msg/Imu`) publishes realistic noisy angular velocity and linear acceleration with valid `frame_id`. | Pending |
| **M-1.4** | 2D LiDAR Sensor | Simulated 2D LiDAR sensor. | `/scan` (`sensor_msgs/msg/LaserScan`) publishes scans detecting walls, static obstacles, and dynamic obstacles. | Pending |
| **M-1.5** | Camera Sensor | Simulated camera sensor. | Camera image (`sensor_msgs/msg/Image`) and `camera_info` topics publish live frames in ROS 2 and display in RViz2. | Pending |
| **M-2.1** | Custom SDF World | Original, non-trivial indoor SDF world (e.g., warehouse/facility) with outer walls, partitions, static obstacles, and multiple routes. | World loads in Gazebo Sim (`gz sim`) with no missing model URIs or physics glitches. | Pending |
| **M-2.2** | World Feature: Long Corridors | Long, featureless corridors challenging LiDAR scan matching / localization. | Present in SDF world and verified in SLAM/AMCL tests. | Pending |
| **M-2.3** | World Feature: Symmetric Areas | Symmetric rooms/hallways challenging localization disambiguation. | Present in SDF world and verified during localization tests. | Pending |
| **M-2.4** | World Feature: Dynamic Obstacles | Moving obstacles inside Gazebo physically detectable by LiDAR (not invisible visual-only animations). | Moving actors/models appear in `/scan` and trigger local costmap updates and replanning. | Pending |
| **M-2.5** | World Feature: Narrow Passages | Narrow passages requiring tuned footprint, inflation, and smooth control. | Robot navigates cleanly through narrow passages without collision or getting stuck. | Pending |
| **M-2.6** | World Feature: Varying Floor Textures | Distinct floor textures/materials across zones of the indoor world. | Visually distinct floor surfaces visible in Gazebo and robot camera feed. | Pending |
| **M-3.1** | `ros2_control` Setup | Interface simulated hardware with `ros2_control` (`gz_ros2_control`, `joint_state_broadcaster`, `diff_drive_controller`). | `ros2 control list_controllers` shows active `joint_state_broadcaster` and `diff_drive_controller`. | Pending |
| **M-3.2** | Noisy Wheel Encoders | Simulation publishes noisy joint states (mimicking real wheel encoders) for the drive wheels. | Wheel joint states reflect intentional realistic encoder noise (not ideal noiseless ground truth). | Pending |
| **M-3.3** | Wheel Odometry | Odometry calculated by `ros2_control` `diff_drive_controller` from the noisy joint states (not bypassing the wheel pipeline with ground truth). | `/diff_drive_controller/odom` exhibits realistic drift compared to Gazebo ground truth. | Pending |
| **M-3.4** | Sensor Fusion (EKF) | Configure `robot_localization` EKF (or custom EKF) fusing noisy wheel odometry and simulated IMU to produce filtered `odom -> base_link` TF and `/odometry/filtered`. | Single `odom -> base_link` publisher (EKF); filtered odometry improves heading/pose accuracy over raw wheel odometry. | Pending |
| **M-4.1** | SLAM Mapping | Use ROS 2 SLAM (`slam_toolbox`) to drive through the custom world and build a genuine persistent occupancy grid map. | Map matches actual Gazebo geometry; saved `.pgm` + `.yaml` in `maps/`. | Pending |
| **M-4.2** | Localization | Load saved map (`nav2_map_server`) and localize robot (`nav2_amcl`) across multiple parts of the world, publishing `map -> odom` TF. | Robot localizes accurately with convergent AMCL particle cloud in localization mode (separate from SLAM). | Pending |
| **M-4.3** | Autonomous Navigation (Nav2) | Configure Nav2 stack (`planner_server`, `controller_server`, `behavior_server`, `bt_navigator`, `smoother_server`, `velocity_smoother`, costmaps) to navigate from start to goal, avoiding static & dynamic obstacles with dynamic replanning. | Robot autonomously reaches multiple goals across corridors, rooms, narrow passages, and dynamic obstacles. | Pending |
| **M-5.1** | GitHub Repository | Complete, well-documented repository (`README.md` with setup, launch steps, architecture) containing all packages, launch files, XACRO, SDF world, maps, and docs. | Verified repo pushed after user approval, free of build/install/log artifacts. | Pending |
| **M-5.2** | Technical Report | Concise 1–2 page final technical report covering every implementation step and verified results. | Complete formatted report ready for submission. | Pending |
| **M-5.3** | 5-Minute Demonstration Video | Genuine ~5-minute live recording (`media/graduation_project_demo.mp4`) showing SLAM mapping, saving map, localization, and autonomous navigation (including dynamic obstacle avoidance & replanning). | Playable ~5-minute MP4 verified via `ffprobe`/player. | Pending |

---

## 2. Optional Bonus Challenges (Evaluate Only After All Mandatory Requirements Pass)

1. **Challenge 1**: Mecanum Wheel Drive platform (new XACRO + `ros2_control` + Nav2).
2. **Challenge 2**: Custom C++ PID velocity controller.
3. **Challenge 3**: Multi-sensor fusion (3+ sensors including visual/LiDAR odometry) + GPS + `navsat_transform_node` + second EKF + AMCL/GPS fusion.
4. **Challenge 4.4**: Node passing a predefined path from start pose to goal pose.
5. **Challenge 4.5**: Global path and velocity command smoothing (note: `smoother_server` and `velocity_smoother` are already standard Nav2 components we can include in the base stack).

---

## 3. Optional Physical Hardware Component (Reference Only — Not Mandatory)

Extracted from `Graduation project` PDF Section 5 and `Hardware_BOM.pdf` for hardware-awareness and reference:

| Subsystem | Reference Hardware (`Hardware_BOM.pdf`) | Relevance to Simulation |
|---|---|---|
| Compute | Raspberry Pi 4 Model B (8GB), 32GB MicroSD | Target SBC spec (keep CPU/RAM footprint reasonable). |
| 2D LiDAR | Compact 360° 2D LiDAR (e.g., LD06 / LD19) | Inspires realistic 2D LiDAR scan range (e.g., 0.12–12 m) & update rate (10–15 Hz). |
| IMU | MPU-6050 (GY-521, 6-DOF accel + gyro) | 6-DOF IMU without magnetometer -> EKF fuses `vyaw` (angular velocity Z) and `ax` (or angular velocity + orientation from simulated filter) with realistic MPU-6050-scale noise. |
| Actuation | 2x 25GA37 12V DC gear motors with encoders + L298N/TB6612FNG + MCU | Differential drive kinematics + noisy wheel encoder simulation. |
| Mechanical | Differential drive frame, 2 drive wheels, 1 load-rated caster wheel | Matches mandatory URDF/XACRO topology. |
| Power & Wiring | 3S 18650 BMS pack, 5V buck / USB power bank, switch, fuse, JST | Physical build reference only (not simulated). |
