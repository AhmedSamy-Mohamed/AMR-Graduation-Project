# Localization (`nav2_map_server` + `nav2_amcl`)

## 1. Architecture

Localization is separate from SLAM mapping mode and runs via [localization.launch.py](file:///home/ahmed/amr_ws/src/amr_navigation/launch/localization.launch.py) (and included inside [navigation.launch.py](file:///home/ahmed/amr_ws/src/amr_navigation/launch/navigation.launch.py)):

1. **`map_server`**: Loads the persistent occupancy grid (`amr_facility_map.yaml`) and publishes `/map`.
2. **`amcl`** ([amcl.yaml](file:///home/ahmed/amr_ws/src/amr_navigation/config/amcl.yaml)): Adaptive Monte Carlo Localization matching 2D LiDAR `/scan` (`0.12–12.0 m`, `likelihood_field` model, `800–3000` particles, `DifferentialMotionModel`) against `/map`, publishing `/amcl_pose`, `/particle_cloud`, and the `map -> odom` transform (`tf_broadcast: true`).
3. **`lifecycle_manager_localization`**: Automatically configures and activates `map_server` and `amcl`.

## 2. Initial Pose & Coordinate Alignment

- Because `slam_toolbox` defines `/map` origin `(0, 0)` at the robot's SLAM starting pose (`(-5.0, 1.9)` in Gazebo world coordinates), `amcl.yaml` initializes `initial_pose: {x: 0.0, y: 0.0, z: 0.0, yaw: 0.0}` (`set_initial_pose: true`).
- Initial pose can also be overridden interactively in RViz2 via the **2D Pose Estimate** (`/initialpose`) tool.
