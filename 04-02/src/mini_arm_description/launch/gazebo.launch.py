import os
import xacro
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def launch_setup(context):
    pkg = get_package_share_directory('mini_arm_description')
    mode = LaunchConfiguration('command_interface').perform(context)   # position 또는 effort
    controllers = os.path.join(pkg, 'config',
                               'controllers.yaml' if mode == 'position' else 'controllers_effort.yaml')
    world = os.path.join(pkg, 'worlds', 'mini_arm_world.sdf')

    robot_desc = xacro.process_file(
        os.path.join(pkg, 'urdf', 'mini_arm_gazebo.urdf.xacro'),
        mappings={'controllers_file': controllers, 'command_interface': mode},
    ).toxml()

    gz = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')),
        launch_arguments={'gz_args': f'-r {world}'}.items(),
    )

    return [
        gz,
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': robot_desc, 'use_sim_time': True}],
             output='screen'),
        Node(package='ros_gz_sim', executable='create',
             arguments=['-topic', 'robot_description', '-name', 'mini_arm'],
             output='screen'),
        Node(package='ros_gz_bridge', executable='parameter_bridge',
             arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'],
             output='screen'),
        Node(package='controller_manager', executable='spawner',
             arguments=['joint_state_broadcaster'], output='screen'),
        Node(package='controller_manager', executable='spawner',
             arguments=['arm_controller'], output='screen'),                # ④
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('command_interface', default_value='position'),
        OpaqueFunction(function=launch_setup),
    ])
