# Troubleshooting Guide

Issues encountered and resolved during ROS 2 Lyrical integration:

1. **Gazebo `gz` CLI not found in default environment**:
   - *Cause*: `gz` resides in `/opt/ros/lyrical/opt/gz_tools_vendor/bin/gz` and requires sourcing `/opt/ros/lyrical/setup.bash`.
   - *Fix*: Always `source /opt/ros/lyrical/setup.bash` before running Gazebo or `colcon build`.
2. **`diff_drive_controller` parameter rejection (`wheel_separation` 0.0)**:
   - *Cause*: Controller parameters were not forwarded by `controller_manager` to the controller node without `--param-file`.
   - *Fix*: Pass `--param-file <controllers.yaml>` and `--switch-timeout 30` to `controller_manager/spawner` in [control.launch.py](file:///home/ahmed/amr_ws/src/amr_control/launch/control.launch.py).
3. **`ekf_filter_node` stays unconfigured in ROS 2 Lyrical**:
   - *Cause*: `robot_localization` 3.10.0 implements `ekf_node` as a `LifecycleNode`.
   - *Fix*: Launch `ekf_node` using `launch_ros.actions.LifecycleNode` with `autostart=True`.
4. **Disconnected TF tree (`odom -> base_link` vs `base_footprint -> base_link`)**:
   - *Cause*: `robot_localization` 3.10.0 uses `base_link_frame_output` (defaulting to `base_link`) independently of `base_link_frame`.
   - *Fix*: Explicitly set `base_link_frame_output: base_footprint` in [ekf.yaml](file:///home/ahmed/amr_ws/src/amr_control/config/ekf.yaml).
5. **Pre-activation `NaN` wheel velocity commands in Gazebo**:
   - *Cause*: `ros2_control` initializes command interfaces to `NaN` before controller activation.
   - *Fix*: Guard `std::isfinite(raw_cmd)` in `NoisyGazeboSimSystem::write()`, defaulting non-finite values to `0.0`.
6. **Nav2 Lyrical `bt_navigator` & `diff_drive_controller` `TwistStamped`**:
   - *Cause*: Nav2 Lyrical requires `error_code_name_prefixes` + `navigators` plugin definitions, and `diff_drive_controller` expects `TwistStamped`.
   - *Fix*: Set `enable_stamped_cmd_vel: true` across Nav2 velocity nodes and remap `/cmd_vel` to `/diff_drive_controller/cmd_vel`.
