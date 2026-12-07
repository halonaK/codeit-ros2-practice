import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class CargoPub(Node):
    def __init__(self):
        super().__init__('cargo_pub')
        self.pub = self.create_publisher(String, 'cargo', 10)    # ①
        self.count = 0
        self.create_timer(1.0, self.timer_callback)

    def timer_callback(self):
        msg = String()
        msg.data = f'화물 {self.count}번 준비'
        self.pub.publish(msg)
        self.count += 1


def main():
    rclpy.init()
    node = CargoPub()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
