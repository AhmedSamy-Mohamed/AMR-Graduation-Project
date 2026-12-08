# Course Materials Index

This index catalogs all original course files in `~/Graduation_Project` and their extracted study copies in `~/Graduation_Project/Extracted_Labs/`. All original PDFs and ZIP archives remain untouched and unmodified.

---

## 1. Official Project & Hardware Reference PDFs

| Original File | Size | Purpose |
|---|---|---|
| `~/Graduation_Project/Graduation project - Robotics for proffesionals ROS2.pdf` | 379,789 B | Official Graduation Project specification ("Robotics for Professionals Diploma — ROS2 Project: Autonomous Mobile Robot"): mandatory simulation requirements, deliverables, optional bonus challenges, and optional physical hardware component. |
| `~/Graduation_Project/Hardware_BOM.pdf` | 310,439 B | Hardware Bill of Materials ("Differential Drive Mobile Robot — Optional Hardware Implementation Component"): reference hardware specs (Raspberry Pi 4B 8GB, 2D LiDAR LD06/LD19, MPU-6050 IMU, 25GA37 DC gear motors with encoders, L298N/TB6612FNG, Arduino/ESP32/STM32, 3S 18650 power system). |

---

## 2. Original ZIP Archives & Extracted Study Directories

| Original ZIP Archive | Extracted Directory | Packages / Key Contents |
|---|---|---|
| `pub_sub.zip` | `Extracted_Labs/pub_sub/` | `pub_sub`: minimal C++ publisher (`src/publisher.cpp`) and subscriber (`src/subscriber.cpp`) using lambda callbacks and `std_msgs/msg/String`. |
| `custom_msg.zip` | `Extracted_Labs/custom_msg/` | `interfaces` (`msg/Num.msg`), `custom_msg_lab` (`src/num_publisher.cpp` using `std::bind`). |
| `add_three_ints.zip` | `Extracted_Labs/add_three_ints/` | `interfaces` (`msg/Num.msg`, `srv/AddThreeInts.srv`), `add_three_ints` (`src/server.cpp`, `src/client.cpp` service server and client). |
| `countdown.zip` | `Extracted_Labs/countdown/` | `interfaces` (`msg/Num.msg`, `srv/AddThreeInts.srv`, `action/Countdown.action`), `countdown` (`src/server.cpp`, `src/client.cpp` ROS 2 action server and client). |
| `launch_ws.zip` | `Extracted_Labs/launch_ws/` | `launch_demo_nodes` (`sensor.cpp`, `controller.cpp`, `logger.cpp`), `launch_demo_bringup` (`config/robot.yaml`, `launch/01_basic.launch.py` through `08_advanced_robot.launch.py`, `README.md`). Progressive C++ + Python launch reference. |
| `lifecycle_examples.zip` | `Extracted_Labs/lifecycle_examples/` | `lifecycle_examples` (`src/range_driver.cpp` managed `LifecycleNode`, `src/range_bringup.cpp` C++ lifecycle client, `launch/range_driver.launch.py`, `launch/range_driver_events.launch.py`). |
| `robot_description.zip` | `Extracted_Labs/robot_description/` | `robot_description` (earlier Ignition/Fortress-era workspace package with `urdf/mobile_robot.urdf`, `urdf/robot.urdf`, `worlds/my_world.sdf`, `src/TF_to_odom.cpp`, `src/rotate_wheels_tf.cpp`, `launch/display.launch.py`, `launch/gazebo_ign.launch.py`, `X1/` model). |
| `robot_description_lab.zip` | `Extracted_Labs/robot_description_lab/` | `robot_description_lab` (v1, Gazebo Sim `gz sim` + `ros_gz_bridge`): `urdf/robot.urdf`, `urdf/simple.urdf`, `worlds/simple_world.sdf`, `worlds/chicken_racer/`, `config/bridge.yaml` (`/scan`, `/imu`), `launch/display.launch.py`, `launch/gazebo.launch.py` (with `joint_state_publisher_gui`). |
| `robot_description_lab(1).zip` | `Extracted_Labs/robot_description_lab_1/` | `robot_description_lab` (v2): adds `/joint_states` (`gz.msgs.Model` -> `sensor_msgs/msg/JointState`) to `config/bridge.yaml` and updated `urdf/robot.urdf` (without diff-drive plugin yet). |
| `robot_description_lab(2).zip` | `Extracted_Labs/robot_description_lab_2/` | `robot_description_lab` (v3, latest): adds `gz::sim::systems::DiffDrive` plugin to `urdf/robot.urdf`, disables `joint_state_publisher_gui` in `launch/gazebo.launch.py`, and bridges `/cmd_vel`, `/odom`, and `/tf` in `config/bridge.yaml`. |
| `navigation_lab.zip` | `Extracted_Labs/navigation_lab/` | `navigation_lab` (v1): AMCL + map_server lab (`config/amcl.yaml`, `launch/amcl.launch.py`, `maps/{created_map,map,my_world_map,simple_map,slam}.{pgm,yaml}`). |
| `navigation_lab(1).zip` | `Extracted_Labs/navigation_lab_1/` | `navigation_lab` (v2, latest): full Nav2 bringup (`config/navigation.yaml` tuned for ROS 2 Lyrical, `launch/navigation_bringup.launch.py` integrating `map_server`, `amcl`, `nav2_bringup/launch/navigation_launch.py`, dual `nav2_lifecycle_manager` nodes, and `SetRemap('/cmd_vel', '/diff_drive_controller/cmd_vel')`). |

---

## 3. Pre-Existing Packages in `~/amr_ws/src`

Before starting the graduation project, `~/amr_ws` already contained an earlier workspace connected to `https://github.com/AhmedSamy-Mohamed/Turtle-Navigator.git` with the following packages:
- `starting_cpp_pubsub` (`pub.cpp`, `sub.cpp`)
- `speed_monitor_system` (`speed_sensor.cpp`, `speed_monitor.cpp`)
- `temperature_interface` (`temperature_publisher.cpp`)
- `turtle_navigator` (`goal_input.cpp`, `goal_validator.cpp`, `navigation_server.cpp`, `results_monitor.cpp`)
- `turtle_navigator_interfaces`
