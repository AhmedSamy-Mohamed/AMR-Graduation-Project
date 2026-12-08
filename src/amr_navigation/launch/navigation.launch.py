from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.descriptions import ParameterFile
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    ld = LaunchDescription()

    pkg_nav = FindPackageShare("amr_navigation")

    default_map = PathJoinSubstitution([pkg_nav, "maps", "amr_facility_map.yaml"])
    default_amcl = PathJoinSubstitution([pkg_nav, "config", "amcl.yaml"])
    default_nav2 = PathJoinSubstitution([pkg_nav, "config", "nav2_params.yaml"])

    ld.add_action(DeclareLaunchArgument(
        "map",
        default_value=default_map,
        description="Full path to saved map YAML file",
    ))
    ld.add_action(DeclareLaunchArgument(
        "amcl_params_file",
        default_value=default_amcl,
        description="Path to AMCL YAML parameters file",
    ))
    ld.add_action(DeclareLaunchArgument(
        "params_file",
        default_value=default_nav2,
        description="Path to Nav2 YAML parameters file",
    ))

    params_file = ParameterFile(LaunchConfiguration("params_file"), allow_substs=True)

    # Localization (map_server + amcl + lifecycle_manager_localization)
    ld.add_action(IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([pkg_nav, "launch", "localization.launch.py"])
        ),
        launch_arguments={
            "map": LaunchConfiguration("map"),
            "amcl_params_file": LaunchConfiguration("amcl_params_file"),
        }.items(),
    ))

    navigation_lifecycle_nodes = [
        "controller_server",
        "smoother_server",
        "planner_server",
        "behavior_server",
        "bt_navigator",
        "waypoint_follower",
        "velocity_smoother",
    ]

    ld.add_action(Node(
        package="nav2_controller",
        executable="controller_server",
        name="controller_server",
        output="screen",
        parameters=[params_file],
        remappings=[("cmd_vel", "cmd_vel_nav")],
    ))

    ld.add_action(Node(
        package="nav2_smoother",
        executable="smoother_server",
        name="smoother_server",
        output="screen",
        parameters=[params_file],
    ))

    ld.add_action(Node(
        package="nav2_planner",
        executable="planner_server",
        name="planner_server",
        output="screen",
        parameters=[params_file],
    ))

    ld.add_action(Node(
        package="nav2_behaviors",
        executable="behavior_server",
        name="behavior_server",
        output="screen",
        parameters=[params_file],
        remappings=[("cmd_vel", "cmd_vel_nav")],
    ))

    ld.add_action(Node(
        package="nav2_bt_navigator",
        executable="bt_navigator",
        name="bt_navigator",
        output="screen",
        parameters=[params_file],
    ))

    ld.add_action(Node(
        package="nav2_waypoint_follower",
        executable="waypoint_follower",
        name="waypoint_follower",
        output="screen",
        parameters=[params_file],
    ))

    ld.add_action(Node(
        package="nav2_velocity_smoother",
        executable="velocity_smoother",
        name="velocity_smoother",
        output="screen",
        parameters=[params_file],
        remappings=[
            ("cmd_vel", "cmd_vel_nav"),
            ("cmd_vel_smoothed", "/diff_drive_controller/cmd_vel"),
        ],
    ))

    ld.add_action(Node(
        package="nav2_lifecycle_manager",
        executable="lifecycle_manager",
        name="lifecycle_manager_navigation",
        output="screen",
        parameters=[
            {"use_sim_time": True},
            {"autostart": True},
            {"node_names": navigation_lifecycle_nodes},
            {"bond_timeout": 0.0},
        ],
    ))

    return ld
