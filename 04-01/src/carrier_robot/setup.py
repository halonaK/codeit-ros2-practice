import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'carrier_robot'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='halona',
    maintainer_email='halona@example.com',
    description='turtlesim 운반 로봇 실습',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'cargo_pub = carrier_robot.cargo_pub:main',
            'cargo_sub = carrier_robot.cargo_sub:main',
            'weight_pub = carrier_robot.weight_pub:main',
            'weight_sub = carrier_robot.weight_sub:main',
            'move_count = carrier_robot.move_count:main',
            'pose_reader = carrier_robot.pose_reader:main',
            'ready_check = carrier_robot.ready_check:main',
            'carrier = carrier_robot.carrier:main',
            'spawn_client = carrier_robot.spawn_client:main',
            'carrier_nav = carrier_robot.carrier_nav:main',
        ],
    },
)
