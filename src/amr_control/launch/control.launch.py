from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, LogInfo, RegisterEventHandler
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessExit
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import LifecycleNode, Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    ld = LaunchDescription()

    pkg_control = FindPackageShare("amr_control")
    default_controllers = PathJoinSubstitution([pkg_control, "config", "controllers.yaml"])
    default_ekf = PathJoinSubstitution([pkg_control, "config", "ekf.yaml"])

    ld.add_action(DeclareLaunchArgument(
        "controllers_params",
        default_value=default_controllers,
        description="Path to ros2_control controllers YAML parameters file",
    ))
    ld.add_action(DeclareLaunchArgument(
        "ekf_params",
        default_value=default_ekf,
        description="Path to EKF YAML parameters file",
    ))
    ld.add_action(DeclareLaunchArgument(
        "use_odom_evaluator",
        default_value="true",
        choices=["true", "false"],
        description="Launch C++ node comparing raw wheel odometry vs EKF output",
    ))

    controllers_params = LaunchConfiguration("controllers_params")

    joint_state_broadcaster_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=[
            "joint_state_broadcaster",
            "--controller-manager", "/controller_manager",
            "--param-file", controllers_params,
            "--controller-manager-timeout", "30",
            "--switch-timeout", "30",
        ],
        output="screen",
    )

    diff_drive_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=[
            "diff_drive_controller",
            "--controller-manager", "/controller_manager",
            "--param-file", controllers_params,
            "--controller-manager-timeout", "30",
            "--switch-timeout", "30",
        ],
        output="screen",
    )

    # In ROS 2 Lyrical, robot_localization ekf_node is a LifecycleNode
    ekf_node = LifecycleNode(
        package="robot_localization",
        executable="ekf_node",
        name="ekf_filter_node",
        namespace="",
        output="screen",
        parameters=[LaunchConfiguration("ekf_params")],
        autostart=True,
    )

    odom_evaluator = Node(
        package="amr_control",
        executable="odom_evaluator",
        name="odom_evaluator",
        output="screen",
        parameters=[{"use_sim_time": True, "log_rate_hz": 0.5}],
        condition=IfCondition(LaunchConfiguration("use_odom_evaluator")),
    )

    ld.add_action(joint_state_broadcaster_spawner)

    ld.add_action(RegisterEventHandler(OnProcessExit(
        target_action=joint_state_broadcaster_spawner,
        on_exit=[
            LogInfo(msg="joint_state_broadcaster active: spawning diff_drive_controller"),
            diff_drive_spawner,
        ],
    )))

    ld.add_action(RegisterEventHandler(OnProcessExit(
        target_action=diff_drive_spawner,
        on_exit=[
            LogInfo(msg="diff_drive_controller active: starting EKF sensor fusion"),
            ekf_node,
            odom_evaluator,
        ],
    )))

    return ld
