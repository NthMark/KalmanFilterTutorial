import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
NAMEWORLD = "empty"
ARGUMENTS = [
    DeclareLaunchArgument(
        "use_sim_time", default_value="true", description="Simulate or not"
    ),
    DeclareLaunchArgument(
        "name", default_value=NAMEWORLD, description="Name for the simulation"
    ),
    DeclareLaunchArgument(
        "x", default_value="0", description="Initial x position"
    ),
    DeclareLaunchArgument(
        "y", default_value="0", description="Initial y position"
    ),
    DeclareLaunchArgument(
        "yaw", default_value="0", description="Initial yaw"
    )
]


def debug_substitution(context, substitution):
    resolved_value = substitution.perform(context)
    print("Resolved value:", resolved_value)
    return []


def generate_launch_description():
    pkg_gazebo_ros = get_package_share_directory("gazebo_ros")
    pkg_turtlebot_simulations = get_package_share_directory("turtlebot_simulations")
    world_cmd = DeclareLaunchArgument(
        "world",
        default_value=os.path.join(
            pkg_turtlebot_simulations, "worlds", f"{NAMEWORLD}.world"
        ),
        description="World file to load",
    )
    use_sim_time = LaunchConfiguration("use_sim_time")
    world = LaunchConfiguration("world")
    x = LaunchConfiguration("x")
    y = LaunchConfiguration("y")
    yaw = LaunchConfiguration("yaw")
    gzserver_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, "launch", "gzserver.launch.py")
        ),
        launch_arguments={"world": world}.items()
    )

    gzclient_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, "launch", "gzclient.launch.py")
        )
    )
    pkg_turtlebot_description = get_package_share_directory("turtlebot_description")
    turtlebot_launch = os.path.join(
        pkg_turtlebot_description, "launch", "turtlebot.launch.py"
    )
    include_turtlebot = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(turtlebot_launch),
        launch_arguments={
            "x": x,
            "y": y,
            "yaw": yaw,
            "use_sim_time": use_sim_time,
        }.items(),
    )
    ls = LaunchDescription(ARGUMENTS)
    ls.add_action(world_cmd)
    ls.add_action(gzserver_cmd)
    ls.add_action(gzclient_cmd)
    ls.add_action(include_turtlebot)
    return ls
