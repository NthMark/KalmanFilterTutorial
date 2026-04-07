import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, ExecuteProcess
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
ARGUMENTS=[
    DeclareLaunchArgument('use_sim_time', default_value='true', description='Use simulation (Gazebo) if true'),
    DeclareLaunchArgument('x', default_value='0', description='X position of the robot'),
    DeclareLaunchArgument('y', default_value='0', description='Y position of the robot'),
    DeclareLaunchArgument('yaw', default_value='0.0', description='Y position of the robot'),
]
def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    # Paths
    turtlebot_description_dir = get_package_share_directory('turtlebot_description')
    # Robot description
    robot_description_path = os.path.join(turtlebot_description_dir, 'urdf', 'turtlebot3_burger.urdf')
    spawn_gazebo_model=os.path.join(turtlebot_description_dir, 'urdf', 'model.sdf')
    with open(robot_description_path, 'r') as f:
        robot_description_cmd = f.read()
    # Nodes for simulation
    spawn_gazebo_model = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-entity', 'turtlebot3_burger',
            '-file', spawn_gazebo_model,
            '-x', LaunchConfiguration('x'), 
            '-y', LaunchConfiguration('y'),
            '-Y', LaunchConfiguration('yaw')
            ],
        output='screen',
        condition=IfCondition(LaunchConfiguration('use_sim_time'))
    )
    # )
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description_cmd,'use_sim_time': use_sim_time}],
        condition=IfCondition(LaunchConfiguration('use_sim_time'))
    )
    ls=LaunchDescription(ARGUMENTS)
    ls.add_action(robot_state_publisher)
    ls.add_action(spawn_gazebo_model)
    return ls
