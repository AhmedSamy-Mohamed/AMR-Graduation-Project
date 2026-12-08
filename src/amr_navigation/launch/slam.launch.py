from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import LifecycleNode
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    ld = LaunchDescription()

    pkg_nav = FindPackageShare("amr_navigation")
    default_slam_params = PathJoinSubstitution([pkg_nav, "config", "slam_toolbox.yaml"])

    ld.add_action(DeclareLaunchArgument(
        "slam_params_file",
        default_value=default_slam_params,
        description="Path to slam_toolbox YAML parameters file",
    ))

    # Course-style LifecycleNode with autostart=True (as taught in lifecycle_examples)
    ld.add_action(LifecycleNode(
        package="slam_toolbox",
        executable="async_slam_toolbox_node",
        name="slam_toolbox",
        namespace="",
        output="screen",
        parameters=[
            LaunchConfiguration("slam_params_file"),
            {"use_sim_time": True},
        ],
        autostart=True,
    ))

    return ld
