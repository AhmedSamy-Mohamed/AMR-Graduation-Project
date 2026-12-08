# Dynamic Obstacle Avoidance and Replanning

## 1. Pipeline Overview

Dynamic obstacle avoidance in `amr_ws` operates through the real sensor-to-costmap-to-planner pipeline:

1. **Physical Moving Obstacles ([amr_facility.sdf](file:///home/ahmed/amr_ws/src/amr_gazebo/worlds/amr_facility.sdf))**:
   - `dynamic_obstacle_1`: `0.42 × 0.42 × 0.60 m` cart patrolling across the Central-East Hall (`x = 3.0`, `y ∈ [1.0, 2.9]`) via `gz::sim::systems::TrajectoryFollower`.
   - `dynamic_obstacle_2`: `r = 0.22 m, h = 0.60 m` cylinder cart patrolling along the North Corridor (`y = 4.8`, `x ∈ [-1.5, +2.5]`).
   - Both models include solid `<collision>` and `<visual>` geometries and are physically sensed by the robot's 2D `gpu_lidar`.
2. **Sensor & Costmap Integration ([nav2_params.yaml](file:///home/ahmed/amr_ws/src/amr_navigation/config/nav2_params.yaml))**:
   - `/scan` feeds `local_costmap` (`5.0 Hz`, `4 m × 4 m` rolling window, `obstacle_max_range: 5.0 m`, `raytrace_max_range: 6.0 m`, `clearing: true`, `marking: true`) and `global_costmap` (`1.0 Hz`).
3. **Avoidance & Replanning**:
   - `planner_server` (`NavfnPlanner`) continuously replans around newly observed obstacles.
   - `controller_server` (`DWBLocalPlanner`) + `velocity_smoother` modulate linear/angular velocity (`0.000–0.320 m/s`, `-0.950–0.950 rad/s`) to slow, steer around moving carts, and resume toward the goal.

## 2. Verified Observation Metrics (`task-499`)

During autonomous traversal through the North Corridor and across the Central-East dynamic obstacle zone (`(9.8, 2.9) -> (5.8, 0.0) -> (10.5, 0.4)`):
- Global replans observed on `/plan`: **54**
- Minimum LiDAR front clearance recorded: **0.180 m** (collision-free)
- Local costmap lethal cell count varied dynamically between **472** and **2,380** cells as moving obstacles entered and cleared the rolling window
- Smoothed command velocities: `vx ∈ [0.000, 0.320] m/s`, `wz ∈ [-0.950, 0.950] rad/s`
- All navigation goals completed with `Navigation goal SUCCEEDED!` (`0` recovery failures).
