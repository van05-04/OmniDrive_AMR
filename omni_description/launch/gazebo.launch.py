import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.substitutions import LaunchConfiguration,PythonExpression
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch.actions import AppendEnvironmentVariable, DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription
from launch.actions import RegisterEventHandler
from launch.event_handlers import OnProcessExit
import xacro
from os.path import join

def generate_launch_description():

    # Package Directories
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')
    pkg_ros_gz_rbot = get_package_share_directory('omni_description')

    # Parse robot description from xacro
    robot_description_file = os.path.join(pkg_ros_gz_rbot, 'urdf', 'omni.xacro')
    ros_gz_bridge_config = os.path.join(pkg_ros_gz_rbot, 'config', 'ros_gz_bridge_gazebo.yaml')
    
    robot_description_config = xacro.process_file(
        robot_description_file
    )
    robot_description = {'robot_description': robot_description_config.toxml()}

    world_file = os.path.join(pkg_ros_gz_rbot, 'worlds', 'world.sdf')

    # Start Robot state publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='both',
        parameters=[robot_description],
    )

    rviz = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            get_package_share_directory('omni_description'), '/launch/display.launch.py'
        ]),
    )

    # Start Gazebo Sim
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(join(pkg_ros_gz_sim, "launch", "gz_sim.launch.py")),
        launch_arguments={
            "gz_args" : f'-r -v 4 {world_file}'
        }.items()
    )

    # Spawn Robot in Gazebo   
    spawn = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            "-topic", "/robot_description",
            "-name", "omni",
            "-allow_renaming", "true",
            "-z", "0.165",
            "-x", "0.0",
            "-y", "0.0",
            # "-Y", "-2.35"
        ],            
        output='screen',
    )

    # Bridge ROS topics and Gazebo messages for establishing communication
    start_gazebo_ros_bridge_cmd = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        parameters=[{
          'config_file': ros_gz_bridge_config,
        }],
        output='screen'
      )      
    
    joint_state_broadcaster_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster'],
        parameters=[{'use_sim_time': True}],
        output='screen'
    )
 
    # Replaces mecanum_drive_controller — simple pass-through for wheel velocities
    mecanum_drive_controller_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['mecanum_drive_controller'],
        parameters=[{'use_sim_time': True}],
        output='screen'
    )

    velocity_controller_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['velocity_controller'],
        parameters=[{'use_sim_time': True}],
        output='screen'
    )

    robot_localization_node = Node(
    package='robot_localization',
    executable='ekf_node',
    name='ekf_filter_node',
    output='screen',
    parameters=[os.path.join(pkg_ros_gz_rbot, 'config/ekf_localization.yaml'), {'use_sim_time': True}],
)



    return LaunchDescription(
        [
            # Nodes and Launches
            robot_localization_node,
            rviz,
            gazebo,
            spawn,
            start_gazebo_ros_bridge_cmd,
            robot_state_publisher,
            TimerAction(period=5.0, actions=[joint_state_broadcaster_spawner]),
            # TimerAction(period=7.0, actions=[mecanum_drive_controller_spawner]),
            TimerAction(period=7.0, actions=[mecanum_drive_controller_spawner]), 
        ]
    )
