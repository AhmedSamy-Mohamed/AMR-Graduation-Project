# Course Coding Style & Conventions

This document captures the actual ROS 2 coding conventions, package structures, build configurations, launch patterns, and simulation practices observed directly across the course labs in `~/Graduation_Project/Extracted_Labs/`. Where a pattern is not demonstrated in the course labs and must be chosen for the graduation project, it is explicitly marked as **[Project-Specific / Inferred]**.

---

## 1. Package Organization & Types

1. **Build system**: All course packages use `ament_cmake` (`<build_type>ament_cmake</build_type>` in `package.xml`). No `ament_python` packages are used for nodes; Python is used exclusively for ROS 2 launch files (as explicitly noted in `launch_ws/README.md`: *"Two packages, C++ only (launch files are Python, that is just how ROS 2 launch works)"*).
2. **Separation of concerns**:
   - **Interfaces package** (`interfaces`): holds `msg/`, `srv/`, and `action/` definitions only (`rosidl_generate_interfaces(...)`).
   - **Node packages** (`pub_sub`, `add_three_ints`, `countdown`, `launch_demo_nodes`, `lifecycle_examples`): hold C++ executables in `src/` and headers in `include/<pkg>/` (when needed).
   - **Bringup / Configuration packages** (`launch_demo_bringup`, `robot_description_lab`, `navigation_lab`): hold `launch/`, `config/`, `urdf/`, `worlds/`, `rviz/`, `maps/` installed to `share/${PROJECT_NAME}/`.
3. **Standard subdirectories**:
   - `src/`, `include/<pkg_name>/`, `launch/`, `config/`, `urdf/`, `worlds/`, `rviz/`, `maps/`

---

## 2. `CMakeLists.txt` Conventions

Observed across `pub_sub`, `add_three_ints`, `countdown`, `launch_ws`, `lifecycle_examples`, `robot_description_lab`, and `navigation_lab`:

- **CMake minimum version**: `cmake_minimum_required(VERSION 3.20)` in newer labs (`pub_sub`, `add_three_ints`, `countdown`, `launch_ws`); `3.8` in older `robot_description`/`navigation_lab`. We will standardize on `3.20`.
- **Compiler warnings**:
  ```cmake
  if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
    add_compile_options(-Wall -Wextra -Wpedantic)
  endif()
  ```
- **Target linking (modern ROS 2 CMake style in `pub_sub`, `add_three_ints`, `countdown`, `launch_ws`)**:
  Prefer `target_link_libraries(<exe> PUBLIC rclcpp::rclcpp ...)` (or `${std_msgs_TARGETS}` / `interfaces::interfaces`) over legacy `ament_target_dependencies(...)`.
  ```cmake
  add_executable(sensor src/sensor.cpp)
  target_link_libraries(sensor PUBLIC rclcpp::rclcpp ${std_msgs_TARGETS})
  ```
- **Installing executables**:
  ```cmake
  install(TARGETS sensor controller logger
    DESTINATION lib/${PROJECT_NAME})
  ```
- **Installing non-code directories** (in `launch_demo_bringup`, `robot_description_lab`, `navigation_lab`):
  ```cmake
  install(DIRECTORY launch config
    DESTINATION share/${PROJECT_NAME})
  ```
- **Custom interfaces (`interfaces/CMakeLists.txt`)**:
  ```cmake
  find_package(rosidl_default_generators REQUIRED)
  rosidl_generate_interfaces(${PROJECT_NAME}
    "msg/Num.msg"
    "srv/AddThreeInts.srv"
    "action/Countdown.action"
    DEPENDENCIES
  )
  ```

---

## 3. `package.xml` Conventions

- Format 3 XML (`<package format="3">`).
- `<buildtool_depend>ament_cmake</buildtool_depend>`.
- `<depend>...</depend>` for C++ build+run dependencies (`rclcpp`, `std_msgs`, `geometry_msgs`, etc.).
- `<exec_depend>...</exec_depend>` for launch/runtime-only dependencies (seen in `navigation_lab/package.xml`: `nav2_bringup`, `nav2_map_server`, `nav2_amcl`, `nav2_lifecycle_manager`, `launch_ros`, `ament_index_python`).
- `<test_depend>ament_lint_auto</test_depend>` and `<test_depend>ament_lint_common</test_depend>`.
- `<license>Apache-2.0</license>` in finalized labs (`navigation_lab`, `interfaces`).

---

## 4. C++ Node & Programming Style

Observed across `pub_sub`, `custom_msg_lab`, `add_three_ints`, `countdown`, `launch_demo_nodes`, and `lifecycle_examples`:

1. **Headers & includes**:
   - Standard C++ headers first (`<chrono>`, `<cmath>`, `<memory>`, `<string>`), then ROS 2 headers (`"rclcpp/rclcpp.hpp"`, `"rclcpp_lifecycle/lifecycle_node.hpp"`, message/service/action headers).
   - Both `"rclcpp/rclcpp.hpp"` and `<rclcpp/rclcpp.hpp>` appear; quotes `"..."` are used in `pub_sub`, `launch_ws`, `lifecycle_examples` and match standard ROS 2 style.
2. **Class & naming conventions**:
   - **Class names**: `PascalCase` (`MinimalPublisher`, `NumPublisher`, `AddThreeIntsServer`, `CountdownServer`, `Sensor`, `Controller`, `Logger`, `RangeDriver`).
   - **Node names & executable names**: `snake_case` (`"minimal_publisher"`, `"countdown_server"`, `"range_driver"`, `"sensor"`, `"controller"`).
   - **Member variables**: `snake_case_` with trailing underscore (`publisher_`, `pub_`, `sub_`, `timer_`, `client_`, `service_`, `rate_hz_`, `count_`, `device_`).
   - **Functions / methods**: `snake_case` (`publish_num`, `handle_add_three_ints`, `handle_goal`, `execute`).
   - **Type aliases**: `using` declarations at file/top scope for long message/action/lifecycle types (`using Countdown = interfaces::action::Countdown;`, `using CallbackReturn = rclcpp_lifecycle::LifecycleNode::CallbackReturn;`).
3. **Node inheritance**:
   - Always subclass `rclcpp::Node` (or `rclcpp_lifecycle::LifecycleNode` for managed nodes like `RangeDriver`), initialized via constructor initializer list: `: Node("node_name")`.
   - Single-file nodes (class definition + `main()` in `src/<node>.cpp`) are used for focused nodes; **[Project-Specific / Inferred]**: for larger graduation-project C++ nodes, splitting declarations into `include/<pkg>/<name>.hpp` and implementations into `src/<name>.cpp` is cleaner while preserving the exact same class/member style.
4. **Publishers, Subscribers, Timers, Callbacks**:
   - Two callback styles appear in the course:
     - **Modern lambda callbacks** (preferred in `pub_sub`, `launch_ws`, `lifecycle_examples`):
       ```cpp
       pub_ = create_publisher<Float64>("cmd", 10);
       sub_ = create_subscription<Float64>("range", 10, [this](const Float64 & in) { ... });
       timer_ = create_wall_timer(std::chrono::duration<double>(1.0 / rate_hz_), [this]() { ... });
       ```
     - **`std::bind` callbacks** (used in `custom_msg_lab`, `add_three_ints`, `countdown` for multi-argument service/action callbacks):
       ```cpp
       service_ = this->create_service<AddThreeInts>(
         "add_three_ints",
         std::bind(&AddThreeIntsServer::handle_add_three_ints, this, std::placeholders::_1, std::placeholders::_2));
       ```
5. **Parameters**:
   - Declared directly in the constructor using `declare_parameter("name", default_value)` (often capturing the return value directly, as in `launch_ws`: `rate_hz_ = declare_parameter("rate_hz", 2.0);`), or declared first and read in `on_configure()` for lifecycle nodes (`lifecycle_examples`).
6. **Services & Actions**:
   - **Services**: `create_service` / `create_client`, blocking wait loop with `client_->wait_for_service(1s)` + `rclcpp::ok()` check, `async_send_request`, and `rclcpp::spin_until_future_complete`.
   - **Actions**: `rclcpp_action::create_server` / `create_client`, detaching an `execute()` thread in `handle_accepted`, checking `goal_handle->is_canceling()`, publishing feedback, and calling `succeed` / `canceled`.
   - **Lifecycle Nodes**: subclass `rclcpp_lifecycle::LifecycleNode`, implement `on_configure`, `on_activate`, `on_deactivate`, `on_cleanup`, `on_shutdown`, `on_error`, manage `LifecyclePublisher` via `LifecycleNode::on_activate(state)` and manually `reset()` timers.
7. **Logging & Error Handling**:
   - Use `RCLCPP_INFO`, `RCLCPP_WARN`, `RCLCPP_ERROR`, `RCLCPP_DEBUG` with `get_logger()` / `this->get_logger()`.
   - `main()` pattern:
     ```cpp
     int main(int argc, char ** argv)
     {
       rclcpp::init(argc, argv);
       rclcpp::spin(std::make_shared<MyNode>());
       rclcpp::shutdown();
       return 0;
     }
     ```
     (For lifecycle nodes: `rclcpp::spin(node->get_node_base_interface());`.)

---

## 5. Launch File Conventions (`launch/*.launch.py`)

Observed in `launch_demo_bringup`, `lifecycle_examples`, `robot_description_lab`, and `navigation_lab`:

- Standard `def generate_launch_description():` building `ld = LaunchDescription()`, calling `ld.add_action(...)`, and returning `ld`.
- File paths resolved cleanly via `FindPackageShare(...)` + `PathJoinSubstitution([...])` (or `get_package_share_directory(...)` + `os.path.join(...)`).
- Launch arguments via `DeclareLaunchArgument` + `LaunchConfiguration` (with `ParameterValue(..., value_type=...)` when passing typed inline params, and `IfCondition` for optional components).
- Modular composition via `IncludeLaunchDescription(PythonLaunchDescriptionSource(...))` wrapped in `GroupAction([PushROSNamespace(...), ...])` or `SetRemap(src=..., dst=...)` (used in `navigation_bringup.launch.py` to remap `/cmd_vel` to `/diff_drive_controller/cmd_vel`).
- Process/lifecycle supervision via `RegisterEventHandler` (`OnProcessStart`, `OnProcessExit`, `OnStateTransition`), `TimerAction`, `respawn=True`, and `nav2_lifecycle_manager`.
- YAML parameter files use `/**/node_name:` wildcard namespace (`launch_ws/config/robot.yaml`) or explicit node names (`navigation_lab/config/navigation.yaml`), and pass `use_sim_time: true` consistently across Gazebo/Nav2 nodes.

---

## 6. URDF, SDF & Gazebo Simulation Conventions

Observed in `robot_description_lab_2` and `navigation_lab_1`:

1. **Coordinate frame convention**: REP-103 (`x` forward, `y` left, `z` up) explicitly documented at top of `robot.urdf`.
2. **Link/Joint structure**:
   - `base_link` as chassis root, `left_wheel` (`+y`), `right_wheel` (`-y`) with `continuous` joints and `<axis xyz="0 1 0"/>`, passive `caster_wheel` with `mu1=0.0`, `mu2=0.0`.
   - Sensors attached with `fixed` joints (`laser_frame` via `laser_joint`, `imu_link` via `imu_joint`).
3. **Gazebo version & plugins**:
   - The course migrated from older `ign gazebo` (`ros_ign_gazebo`, `ros_ign_bridge`) to modern Gazebo Sim (`gz sim`, `ros_gz_sim`, `ros_gz_bridge`) as seen in `robot_description_lab_2`.
   - Sensors use `<gazebo reference="...">` with `<sensor type="gpu_lidar">` and `<sensor type="imu">`, specifying `<gz_frame_id>`, `<topic>`, `<update_rate>`.
   - Bridges use `ros_gz_bridge` `parameter_bridge` with a YAML `config_file` (`config/bridge.yaml`) for sensors/topics and `/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock`.
   - **[Project-Specific / Graduation Requirement]**: While `robot_description_lab_2` used Gazebo's `gz::sim::systems::DiffDrive` plugin directly, the official Graduation Project PDF **explicitly mandates `ros2_control`** (`gz_ros2_control` + `diff_drive_controller` + `joint_state_broadcaster`) calculating odometry from noisy wheel joint states, plus a **camera** sensor, and **XACRO** parameterization (`navigation_bringup.launch.py` in `navigation_lab_1` already anticipates `/diff_drive_controller/cmd_vel` and `/diff_drive_controller/odom`!).

---

## 7. Nav2 & Localization Conventions (`navigation_lab_1`)

- **ROS 2 Lyrical specifics already identified by the course**:
  - `bt_navigator` in ROS 2 Lyrical requires `error_code_name_prefixes` (not the older `error_code_names`).
  - Nav2 plugin names in `navigation.yaml` use `::` (e.g., `nav2_navfn_planner::NavfnPlanner`, `nav2_behaviors::Spin`, `dwb_core::DWBLocalPlanner`).
  - `controller_server` uses `enable_stamped_cmd_vel: true` (matching `diff_drive_controller` in newer ROS 2 when stamped Twist is enabled, or configurable via `use_stamped_vel`).
  - `nav2_bringup/launch/navigation_launch.py` is included alongside separate `map_server`, `amcl`, and dual `nav2_lifecycle_manager` nodes (`lifecycle_manager_localization` and `lifecycle_manager_navigation`).
