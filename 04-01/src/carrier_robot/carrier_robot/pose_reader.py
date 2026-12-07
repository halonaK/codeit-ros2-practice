import rclpy
from rclpy.node import Node
from turtlesim.msg import Pose


class PoseReader(Node):
    def __init__(self):
        super().__init__('pose_reader')
        self.create_subscription(Pose, '/turtle1/pose', self.pose_callback, 10)    # ①

    def pose_callback(self, msg):
        self.get_logger().info(f'x={msg.x:.2f}, y={msg.y:.2f}, theta={msg.theta:.2f}')    # ②


def main():
    rclpy.init()
    node = PoseReader()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
