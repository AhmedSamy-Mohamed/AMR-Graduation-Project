from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    ld = LaunchDescription()

    pkg_nav = FindPackageShare("amr_navigation")
    default_map = PathJoinSubstitution([pkg_nav, "maps", "amr_facility_map.yaml"])
    default_amcl = PathJoinSubstitution([pkg_nav, "config", "amcl.yaml"])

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

    lifecycle_nodes = ["map_server", "amcl"]

    ld.add_action(Node(
        package="nav2_map_server",
        executable="map_server",
        name="map_server",
        output="screen",
        parameters=[{
            "yaml_filename": LaunchConfiguration("map"),
            "use_sim_time": True,
        }],
    ))

    ld.add_action(Node(
        package="nav2_amcl",
        executable="amcl",
        name="amcl",
        output="screen",
        parameters=[LaunchConfiguration("amcl_params_file")],
    ))

    ld.add_action(Node(
        package="nav2_lifecycle_manager",
        executable="lifecycle_manager",
        name="lifecycle_manager_localization",
        output="screen",
        parameters=[
            {"use_sim_time": True},
            {"autostart": True},
            {"node_names": lifecycle_nodes},
        ],
    ))

    return ld
