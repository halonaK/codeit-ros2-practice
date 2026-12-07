import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32

MAX_LOAD = 15.0    # 이 무게를 넘으면 하역(0으로)
STEP = 1.5         # 1초마다 늘어나는 무게 (kg)


class WeightPub(Node):
    def __init__(self):
        super().__init__('weight_pub')
        self.pub = self.create_publisher(Float32, 'cargo_weight', 10)
        self.weight = 0.0
        self.create_timer(1.0, self.timer_callback)

    def timer_callback(self):
        self.weight += STEP
        if self.weight > MAX_LOAD:
            self.weight = 0.0
        msg = Float32()
        msg.data = self.weight
        self.pub.publish(msg)


def main():
    rclpy.init()
    node = WeightPub()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
