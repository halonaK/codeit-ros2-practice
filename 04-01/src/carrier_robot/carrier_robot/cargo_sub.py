import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class CargoSub(Node):
    def __init__(self):
        super().__init__('cargo_sub')
        self.create_subscription(String, 'cargo', self.listener_callback, 10)    # ② ③

    def listener_callback(self, msg):
        self.get_logger().info(f'받음: {msg.data}')


def main():
    rclpy.init()
    node = CargoSub()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
