import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

SPEED = 1.0        # 앞으로 가는 속도
MAX_COUNT = 3      # 보낼 횟수


class MoveCount(Node):
    def __init__(self):
        super().__init__('move_count')
        self.pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.count = 0
        self.timer = self.create_timer(1.0, self.send)    # ②

    def send(self):
        if self.count >= MAX_COUNT:
            self.pub.publish(Twist())    # 모든 값이 0 → 정지
            self.get_logger().info(f'{MAX_COUNT}번 보내고 정지')
            self.timer.cancel()
            return
        cmd = Twist()
        cmd.linear.x = SPEED    # ①
        self.pub.publish(cmd)
        self.count += 1      # ③


def main():
    rclpy.init()
    node = MoveCount()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
