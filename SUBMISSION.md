# ROS 2 Graduation Project — Official Submission Sheet

**Student / Author**: Ahmed Samy Mohamed  
**GitHub Profile**: https://github.com/AhmedSamy-Mohamed  
**Google Drive Folder (`ROS2 Graduation Project`)**: https://drive.google.com/drive/folders/1nL-8UUBK6BRyiRpNSigRLZduvjcRFu5h?hl=ar  
**Environment**: Ubuntu 26.04.1 LTS · ROS 2 Lyrical · Gazebo Sim 10.7.0 · `ros2_control` · `robot_localization` (EKF) · `slam_toolbox` · Nav2 1.5.2  

---

## Mandatory Deliverables Checklist (Official PDF §3)

### 3.1 Source Code Repository (GitHub)
- **GitHub Account**: https://github.com/AhmedSamy-Mohamed
- **Setup & Run Guide**: [README.md](README.md) · [docs/INSTALLATION_GUIDE.md](docs/INSTALLATION_GUIDE.md) · [docs/BUILD_AND_RUN_GUIDE.md](docs/BUILD_AND_RUN_GUIDE.md)
- **Architecture**: [docs/TECHNICAL_ARCHITECTURE.md](docs/TECHNICAL_ARCHITECTURE.md)
- **ROS 2 Packages (`src/`)**:
  - `amr_description` — Parameterized differential-drive URDF/XACRO (`0.36 m × 0.26 m`), passive caster, 2D GPU LiDAR, noisy IMU, RGB camera (`10 Hz`), `ros2_control` declarations.
  - `amr_gazebo` — Custom `16 m × 12 m` SDF world (`amr_facility.sdf`) with all 5 mandatory challenges (featureless North Corridor, symmetric West/East bays, narrow `0.95 m` passage, 4 floor textures, 2 dynamic `TrajectoryFollower` carts) + `ros_gz_bridge`.
  - `amr_control` — C++ `NoisyGazeboSimSystem` (`±1.5%` wheel slip bias + Gaussian jitter), `joint_state_broadcaster`, `diff_drive_controller`, `ekf_filter_node`, C++ `odom_evaluator`.
  - `amr_navigation` — `slam_toolbox`, `map_server` + `amcl`, Nav2 (`NavfnPlanner`, `DWBLocalPlanner`, `SimpleSmoother`, `velocity_smoother`, `behavior_server`, `bt_navigator`), saved map (`amr_facility_map.{pgm,yaml}`, `319×239 @ 0.050 m/px`).
  - `amr_bringup` — Top-level launch files (`simulation.launch.py`, `slam.launch.py`, `navigation.launch.py`), RViz2 configs, C++ `nav_goal_commander` action client.

### 3.2 Technical Report
- **Concise Technical Report**: [docs/FINAL_TECHNICAL_REPORT.md](docs/FINAL_TECHNICAL_REPORT.md)
- **Supporting Reports**:
  - [docs/PROJECT_REQUIREMENTS.md](docs/PROJECT_REQUIREMENTS.md)
  - [docs/TEST_REPORT.md](docs/TEST_REPORT.md)
  - [docs/CONTROL_AND_ODOMETRY.md](docs/CONTROL_AND_ODOMETRY.md)
  - [docs/EKF_CONFIGURATION.md](docs/EKF_CONFIGURATION.md)
  - [docs/SLAM_AND_MAPPING.md](docs/SLAM_AND_MAPPING.md)
  - [docs/LOCALIZATION.md](docs/LOCALIZATION.md)
  - [docs/NAV2_CONFIGURATION.md](docs/NAV2_CONFIGURATION.md)
  - [docs/DYNAMIC_OBSTACLE_AVOIDANCE.md](docs/DYNAMIC_OBSTACLE_AVOIDANCE.md)

### 3.3 Demonstration Video (5 Minutes)
- **Video File**: [media/AMR_Graduation_Project_Final_Demo_5min.webm](media/AMR_Graduation_Project_Final_Demo_5min.webm)
- **Google Drive Backup**: https://drive.google.com/drive/folders/1nL-8UUBK6BRyiRpNSigRLZduvjcRFu5h?hl=ar
- **Specs**: `05:15.83` (`315.83 s`) · `1280×648` · `12.00 FPS` CFR · VP8/WebM · `50.78 MiB` · `0` decode errors · `0` non-monotonic PTS.
- **Layout**: Pure split-screen — **Gazebo Sim 3D (left)** + **RViz2 (right)**, no slides, no IDE background (`1.75×` playback speed).
- **Timeline**:
  - `00:00 – 01:57` — Live **SLAM** mapping (`slam_toolbox`, 8/8 waypoints)
  - `01:57 – 05:15` — **AMCL** localization + **Nav2** autonomous navigation to all 4 goals (`0` recoveries):
    - Goal 1 — Narrow Passage `(5.80, 0.00)` (`~02:35`)
    - Goal 2 — Dynamic Obstacle Zone `(10.50, 0.40)` (`~03:15`)
    - Goal 3 — Symmetric East Bay `(8.20, -5.70)` (`~04:05`)
    - Goal 4 — Long Featureless North Corridor `(9.80, 2.90)` (`~05:14`)

---

## Verification Summary
- Robot model, sensors (`gpu_lidar`, noisy `imu`, RGB `camera`), `ros2_control`, EKF sensor fusion (`odom -> base_footprint`), SLAM map generation (`319×239 @ 0.050 m/px`), AMCL localization, and 4/4 Nav2 goals (including dynamic obstacle avoidance & replanning) are implemented and verified.
