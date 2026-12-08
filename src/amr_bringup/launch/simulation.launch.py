from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    ld = LaunchDescription()

    pkg_gazebo = FindPackageShare("amr_gazebo")
    pkg_control = FindPackageShare("amr_control")
    pkg_bringup = FindPackageShare("amr_bringup")

    default_rviz = PathJoinSubstitution([pkg_bringup, "rviz", "amr_navigation.rviz"])

    ld.add_action(DeclareLaunchArgument(
        "headless", default_value="false", choices=["true", "false"],
        description="Run Gazebo server headless without GUI",
    ))
    ld.add_action(DeclareLaunchArgument(
        "use_rviz", default_value="true", choices=["true", "false"],
        description="Launch RViz2",
    ))
    ld.add_action(DeclareLaunchArgument(
        "rviz_config", default_value=default_rviz,
        description="RViz2 configuration file",
    ))
    ld.add_action(DeclareLaunchArgument("spawn_x", default_value="-5.0"))
    ld.add_action(DeclareLaunchArgument("spawn_y", default_value="1.9"))
    ld.add_action(DeclareLaunchArgument("spawn_z", default_value="0.05"))
    ld.add_action(DeclareLaunchArgument("spawn_yaw", default_value="0.0"))

    ld.add_action(IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([pkg_gazebo, "launch", "sim.launch.py"])
        ),
        launch_arguments={
            "headless": LaunchConfiguration("headless"),
            "spawn_x": LaunchConfiguration("spawn_x"),
            "spawn_y": LaunchConfiguration("spawn_y"),
            "spawn_z": LaunchConfiguration("spawn_z"),
            "spawn_yaw": LaunchConfiguration("spawn_yaw"),
        }.items(),
    ))

    ld.add_action(IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([pkg_control, "launch", "control.launch.py"])
        ),
    ))

    ld.add_action(Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        output="screen",
        arguments=["-d", LaunchConfiguration("rviz_config")],
        parameters=[{"use_sim_time": True}],
        condition=IfCondition(LaunchConfiguration("use_rviz")),
    ))

    return ld
