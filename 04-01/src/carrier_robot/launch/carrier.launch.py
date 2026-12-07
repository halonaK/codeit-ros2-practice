import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    config = os.path.join(
        get_package_share_directory('carrier_robot'), 'config', 'carrier.yaml')

    sim = Node(
        package='turtlesim',
        executable='turtlesim_node',    # ①
    )
    carrier = Node(
        package='carrier_robot',       # ②
        executable='carrier',
        namespace='turtle1',
        parameters=[config],
    )
    return LaunchDescription([sim, carrier])    # ③
