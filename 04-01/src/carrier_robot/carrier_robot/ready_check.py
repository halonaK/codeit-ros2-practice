import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32
from turtlesim.msg import Pose

LIMIT = 10.0


class ReadyCheck(Node):
    def __init__(self):
        super().__init__('ready_check')
        self.x = None
        self.weight = None
        self.create_subscription(Pose, '/turtle1/pose', self.pose_callback, 10)
        self.create_subscription(Float32, 'cargo_weight', self.weight_callback, 10)    # ①
        self.create_timer(1.0, self.report)

    def pose_callback(self, msg):
        self.x = msg.x

    def weight_callback(self, msg):
        self.weight = msg.data

    def report(self):
        if self.x is None or self.weight is None:    # ②
            return
        state = '출발 불가' if self.weight > LIMIT else '출발 가능'
        self.get_logger().info(f'x={self.x:.2f}, 무게={self.weight:.1f} kg → {state}')


def main():
    rclpy.init()
    node = ReadyCheck()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
