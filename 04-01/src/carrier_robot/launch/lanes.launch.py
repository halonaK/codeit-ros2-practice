import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    config = os.path.join(
        get_package_share_directory('carrier_robot'), 'config', 'lanes.yaml')

    sim = Node(package='turtlesim', executable='turtlesim_node')
    spawn = Node(
        package='carrier_robot',
        executable='spawn_client',
        parameters=[{'y': 8.0, 'name': 'turtle2'}],    # ②
    )
    lane1 = Node(package='carrier_robot', executable='carrier',
                 namespace='turtle1', parameters=[config])
    lane2 = Node(package='carrier_robot', executable='carrier',
                 namespace='turtle2', parameters=[config])    # ③
    return LaunchDescription([sim, spawn, lane1, lane2])
