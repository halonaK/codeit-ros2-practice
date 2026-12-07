import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32

LIMIT = 10.0    # 실을 수 있는 최대 무게 (kg)


class WeightSub(Node):
    def __init__(self):
        super().__init__('weight_sub')
        self.create_subscription(Float32, 'cargo_weight', self.listener_callback, 10)

    def listener_callback(self, msg):
        if msg.data > LIMIT:    # ①
            self.get_logger().warn(f'과적! {msg.data:.1f} kg')
        else:
            self.get_logger().info(f'무게 {msg.data:.1f} kg')


def main():
    rclpy.init()
    node = WeightSub()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
