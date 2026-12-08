# Gazebo World and Simulation (`amr_gazebo`)

## 1. Custom Indoor Facility (`amr_facility.sdf`)

The simulation environment ([amr_facility.sdf](file:///home/ahmed/amr_ws/src/amr_gazebo/worlds/amr_facility.sdf)) is an original `16 m × 12 m` indoor warehouse/research facility (`x ∈ [-8, +8]`, `y ∈ [-6, +6]`) built natively for Gazebo Sim 10 (`ogre2` render engine, `2 ms` physics step, shadows disabled for smooth VirtualBox performance).

### Mandatory World Challenges Implemented

1. **Long Featureless Corridor**:
   - North Corridor spanning `y ∈ [3.7, 5.9]` (`2.0 m` clear width) with an unbroken `11.4 m` featureless south partition (`x ∈ [-6.0, +5.4]`), challenging LiDAR longitudinal scan matching and AMCL pose tracking.
2. **Symmetric Areas**:
   - West Bay (`x ∈ [-7.9, -0.1], y ∈ [-5.9, +0.2]`) and East Bay (`x ∈ [+0.1, +7.9], y ∈ [-5.9, +0.2]`) are mirror-symmetric rooms with identical `1.4 m` doorway widths and symmetric `0.55 m × 0.55 m` pillars at `(±5.0, -2.6)` and `(±2.2, -2.6)`.
3. **Narrow Passages**:
   - Central Hall chicane at `x = -1.2` with a `0.95 m` clear opening (`y ∈ [1.45, 2.40]`), requiring properly tuned robot footprint (`radius = 0.24 m`) and costmap inflation.
4. **Dynamic Obstacles**:
   - `dynamic_obstacle_1` (`0.42 × 0.42 × 0.60 m` red cart, `10 kg`) patrolling across the Central-East Hall (`x = 3.0`, `y ∈ [1.0, 2.9]`) via `gz::sim::systems::TrajectoryFollower`.
   - `dynamic_obstacle_2` (`r = 0.22 m, h = 0.60 m` yellow cylinder cart, `10 kg`) patrolling along the North Corridor (`y = 4.8`, `x ∈ [-1.5, +2.5]`).
   - Both obstacles have full physics collision geometries so they are physically detected by the 2D LiDAR (`/scan`) and populate Nav2 costmaps.
5. **Varying Floor Textures**:
   - Four distinct procedural 256×256 PNG PBR textures in `worlds/textures/`:
     - `floor_concrete.png` (Central Hall speckled concrete)
     - `floor_corridor_slate.png` (North Corridor dark ribbed slate)
     - `floor_checker_west.png` (West Bay blue-gray laboratory tiles)
     - `floor_hazard_east.png` (East Bay ochre industrial grid)

## 2. ROS–Gazebo Bridges (`bridge.yaml`)

Configured in [bridge.yaml](file:///home/ahmed/amr_ws/src/amr_gazebo/config/bridge.yaml):
- `/clock` (`gz.msgs.Clock` -> `rosgraph_msgs/msg/Clock`)
- `/scan` (`gz.msgs.LaserScan` -> `sensor_msgs/msg/LaserScan`)
- `/imu` (`gz.msgs.IMU` -> `sensor_msgs/msg/Imu`)
- `/camera/image_raw` (`gz.msgs.Image` -> `sensor_msgs/msg/Image`)
- `/camera/camera_info` (`gz.msgs.CameraInfo` -> `sensor_msgs/msg/CameraInfo`)
