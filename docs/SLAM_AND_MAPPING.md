# SLAM and Mapping (`slam_toolbox`)

## 1. Configuration

SLAM is configured in [slam_toolbox.yaml](file:///home/ahmed/amr_ws/src/amr_navigation/config/slam_toolbox.yaml) (`online_async` mode, `resolution: 0.05 m/pix`, `max_laser_range: 12.0 m`, `base_frame: base_footprint`, `odom_frame: odom`, `map_frame: map`, `scan_topic: /scan`) and launched via [slam.launch.py](file:///home/ahmed/amr_ws/src/amr_bringup/launch/slam.launch.py).

## 2. Genuine Map Generation

The robot was driven through all regions of `amr_facility.sdf` (Central Hall, `0.95 m` narrow passage, East Bay, South Connector, West Bay, and the `11.4 m` featureless North Corridor) with loop closure back to the hall.

The resulting occupancy grid was saved with `nav2_map_server map_saver_cli`:
- Map image: [amr_facility_map.pgm](file:///home/ahmed/amr_ws/maps/amr_facility_map.pgm) (`319 × 239` pixels @ `0.050 m/pix`, covering `15.95 m × 11.95 m`, matching the `16 m × 12 m` Gazebo facility)
- Metadata: [amr_facility_map.yaml](file:///home/ahmed/amr_ws/maps/amr_facility_map.yaml) (`origin: [-2.952, -7.867, 0]`, where `(0, 0)` in map frame corresponds to Gazebo spawn `(-5.0, 1.9)`).
- Installed copy: `amr_navigation/maps/amr_facility_map.{pgm,yaml}`.
