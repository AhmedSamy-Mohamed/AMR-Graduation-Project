import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    SetEnvironmentVariable,
)
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    ld = LaunchDescription()

    pkg_description = FindPackageShare("amr_description")
    pkg_gazebo = FindPackageShare("amr_gazebo")
    pkg_control = FindPackageShare("amr_control")
    pkg_ros_gz_sim = FindPackageShare("ros_gz_sim")

    default_model = PathJoinSubstitution([pkg_description, "urdf", "amr.urdf.xacro"])
    default_world = PathJoinSubstitution([pkg_gazebo, "worlds", "amr_facility.sdf"])
    default_bridge = PathJoinSubstitution([pkg_gazebo, "config", "bridge.yaml"])
    default_gui_config = PathJoinSubstitution([pkg_gazebo, "config", "gui.config"])
    default_controllers = PathJoinSubstitution([pkg_control, "config", "controllers.yaml"])

    ld.add_action(DeclareLaunchArgument(
        "world", default_value=default_world,
        description="Path to Gazebo SDF world file",
    ))
    ld.add_action(DeclareLaunchArgument(
        "headless", default_value="false", choices=["true", "false"],
        description="Run Gazebo server headless (-s) without GUI",
    ))
    ld.add_action(DeclareLaunchArgument(
        "render_engine", default_value="ogre",
        description="Gazebo rendering engine (ogre recommended for VirtualBox, ogre2 for GPU)",
    ))
    ld.add_action(DeclareLaunchArgument(
        "spawn_x", default_value="-5.0", description="Initial robot X pose",
    ))
    ld.add_action(DeclareLaunchArgument(
        "spawn_y", default_value="1.9", description="Initial robot Y pose",
    ))
    ld.add_action(DeclareLaunchArgument(
        "spawn_z", default_value="0.05", description="Initial robot Z pose",
    ))
    ld.add_action(DeclareLaunchArgument(
        "spawn_yaw", default_value="0.0", description="Initial robot yaw (rad)",
    ))

    gazebo_share = get_package_share_directory("amr_gazebo")
    gazebo_share_parent = os.path.dirname(gazebo_share)
    gazebo_worlds = os.path.join(gazebo_share, "worlds")
    existing_res = os.environ.get("GZ_SIM_RESOURCE_PATH", "")
    res_parts = [gazebo_worlds, gazebo_share_parent]
    if existing_res:
        res_parts.append(existing_res)
    ld.add_action(SetEnvironmentVariable("GZ_SIM_RESOURCE_PATH", ":".join(res_parts)))

    robot_description = ParameterValue(
        Command(["xacro ", default_model, " controllers_yaml:=", default_controllers]),
        value_type=str,
    )

    ld.add_action(Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        name="robot_state_publisher",
        output="screen",
        parameters=[{
            "robot_description": robot_description,
            "use_sim_time": True,
        }],
    ))

    ld.add_action(IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([pkg_ros_gz_sim, "launch", "gz_sim.launch.py"])
        ),
        launch_arguments={
            "gz_args": ["-r -s --render-engine ", LaunchConfiguration("render_engine"), " ", LaunchConfiguration("world")]
        }.items(),
        condition=IfCondition(LaunchConfiguration("headless")),
    ))

    ld.add_action(IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([pkg_ros_gz_sim, "launch", "gz_sim.launch.py"])
        ),
        launch_arguments={
            "gz_args": ["-r --gui-config ", default_gui_config, " --render-engine ", LaunchConfiguration("render_engine"), " ", LaunchConfiguration("world")]
        }.items(),
        condition=UnlessCondition(LaunchConfiguration("headless")),
    ))

    ld.add_action(Node(
        package="ros_gz_sim",
        executable="create",
        name="spawn_amr_robot",
        output="screen",
        arguments=[
            "-name", "amr_robot",
            "-topic", "robot_description",
            "-x", LaunchConfiguration("spawn_x"),
            "-y", LaunchConfiguration("spawn_y"),
            "-z", LaunchConfiguration("spawn_z"),
            "-Y", LaunchConfiguration("spawn_yaw"),
        ],
    ))

    ld.add_action(Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        name="ros_gz_bridge",
        output="screen",
        parameters=[{
            "config_file": default_bridge,
            "use_sim_time": True,
        }],
    ))

    return ld
