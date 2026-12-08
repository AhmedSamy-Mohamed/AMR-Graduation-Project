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
    default_rviz = PathJoinSubstitution([pkg_bringup, "rviz", "amr_slam.rviz"])

    ld.add_action(DeclareLaunchArgument(
        "headless", default_value="false", choices=["true", "false"],
        description="Run Gazebo server headless without GUI",
    ))
    ld.add_action(DeclareLaunchArgument(
        "use_rviz", default_value="true", choices=["true", "false"],
        description="Launch RViz2 for SLAM visualization",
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

    # Delay SLAM startup until controller_manager and EKF TF are active
    ld.add_action(TimerAction(
        period=8.0,
        actions=[
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    PathJoinSubstitution([pkg_nav, "launch", "slam.launch.py"])
                ),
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
