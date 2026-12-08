from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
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
    pkg_nav = FindPackageShare("amr_navigation")
    default_map = PathJoinSubstitution([pkg_nav, "maps", "amr_facility_map.yaml"])
    default_rviz = PathJoinSubstitution([pkg_bringup, "rviz", "amr_navigation.rviz"])

    ld.add_action(DeclareLaunchArgument(
        "headless", default_value="false", choices=["true", "false"],
        description="Run Gazebo server headless without GUI",
    ))
    ld.add_action(DeclareLaunchArgument(
        "use_rviz", default_value="true", choices=["true", "false"],
        description="Launch RViz2 for Nav2 visualization",
    ))
    ld.add_action(DeclareLaunchArgument(
        "map", default_value=default_map,
        description="Full path to saved map YAML file",
    ))
    ld.add_action(DeclareLaunchArgument(
        "rviz_config", default_value=default_rviz,
        description="Full path to RViz2 configuration file",
    ))

    ld.add_action(IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([pkg_gazebo, "launch", "sim.launch.py"])
        ),
        launch_arguments={"headless": LaunchConfiguration("headless")}.items(),
    ))

    ld.add_action(IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([pkg_control, "launch", "control.launch.py"])
        ),
    ))

    # Delay Nav2 + AMCL startup until ros2_control and EKF odom -> base_footprint TF are active
    ld.add_action(TimerAction(
        period=10.0,
        actions=[
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    PathJoinSubstitution([pkg_nav, "launch", "navigation.launch.py"])
                ),
                launch_arguments={"map": LaunchConfiguration("map")}.items(),
            ),
        ],
    ))

    ld.add_action(TimerAction(
        period=4.0,
        actions=[
            Node(
                package="rviz2",
                executable="rviz2",
                name="rviz2",
                output="screen",
                arguments=["-d", LaunchConfiguration("rviz_config")],
                parameters=[{"use_sim_time": True}],
                additional_env={"QT_QPA_PLATFORM": "xcb"},
                condition=IfCondition(LaunchConfiguration("use_rviz")),
            ),
        ],
    ))

    return ld
