import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from carrier_interfaces.msg import CarrierStatus

LOAD_X = 2.0       # 적재 지점 A (1-4에서 정한 값으로)
UNLOAD_X = 9.0     # 하역 지점 B (1-4에서 정한 값으로)
TOLERANCE = 0.1    # 이 거리 안이면 도착으로 봄
SPEED = 1.0
GOAL_TRIPS = 3     # 하역 횟수


class Carrier(Node):
    def __init__(self):
        super().__init__('carrier')
        self.pose = None
        self.target = 'load'    # 지금 가는 곳: 'load'(A) 또는 'unload'(B)
        self.trips = 0
        self.running = True
        self.cmd_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.status_pub = self.create_publisher(CarrierStatus, 'carrier_status', 10)
        self.create_subscription(Pose, '/turtle1/pose', self.pose_callback, 10)
        self.create_timer(0.1, self.move)

    def pose_callback(self, msg):
        self.pose = msg

    def move(self):
        if self.pose is None:
            return
        cmd = Twist()
        if self.running:
            goal_x = LOAD_X if self.target == 'load' else UNLOAD_X
            error = goal_x - self.pose.x
            if abs(error) < TOLERANCE:    # ①
                self.arrive()
            else:
                cmd.linear.x = SPEED if error > 0 else -SPEED    # ②
        self.cmd_pub.publish(cmd)
        self.publish_status()

    def arrive(self):
        if self.target == 'load':
            self.get_logger().info('적재 완료 → 하역 지점으로')
            self.target = 'unload'    # ③
        else:
            self.trips += 1
            self.get_logger().info(f'하역 완료 ({self.trips}/{GOAL_TRIPS})')
            self.target = 'load'
            if self.trips >= GOAL_TRIPS:
                self.running = False
                self.get_logger().info('운반 끝')

    def publish_status(self):
        msg = CarrierStatus()
        if not self.running:
            msg.mode = 'STOP'
        elif self.target == 'load':
            msg.mode = 'TO_LOAD'    # ①
        else:
            msg.mode = 'TO_UNLOAD'
        msg.trips = self.trips    # ②
        self.status_pub.publish(msg)


def main():
    rclpy.init()
    node = Carrier()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
