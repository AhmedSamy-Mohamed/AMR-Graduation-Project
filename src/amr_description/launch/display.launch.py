from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    ld = LaunchDescription()

    pkg_share = FindPackageShare("amr_description")
    default_model = PathJoinSubstitution([pkg_share, "urdf", "amr.urdf.xacro"])
    default_rviz = PathJoinSubstitution([pkg_share, "rviz", "display.rviz"])

    ld.add_action(DeclareLaunchArgument(
        "model",
        default_value=default_model,
        description="Absolute path to robot XACRO file",
    ))
    ld.add_action(DeclareLaunchArgument(
        "use_rviz",
        default_value="true",
        choices=["true", "false"],
        description="Launch RViz2 for visual model inspection",
    ))
    ld.add_action(DeclareLaunchArgument(
        "use_gui",
        default_value="true",
        choices=["true", "false"],
        description="Launch joint_state_publisher_gui",
    ))

    robot_description = ParameterValue(
        Command(["xacro ", LaunchConfiguration("model"), " use_ros2_control:=false"]),
        value_type=str,
    )

    ld.add_action(Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        name="robot_state_publisher",
        output="screen",
        parameters=[{"robot_description": robot_description}],
    ))

    ld.add_action(Node(
        package="joint_state_publisher_gui",
        executable="joint_state_publisher_gui",
        name="joint_state_publisher_gui",
        output="screen",
        condition=IfCondition(LaunchConfiguration("use_gui")),
    ))

    ld.add_action(Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        output="screen",
        arguments=["-d", default_rviz],
        condition=IfCondition(LaunchConfiguration("use_rviz")),
    ))

    return ld
