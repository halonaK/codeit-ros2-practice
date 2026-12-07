import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from turtlesim.srv import SetPen
from carrier_interfaces.msg import CarrierStatus
from carrier_interfaces.srv import Carry

TOLERANCE = 0.1
SPEED = 1.0        # 기본 속도


class Carrier(Node):
    def __init__(self):
        super().__init__('carrier')
        self.declare_parameter('load_x', 2.0)      # ①
        self.declare_parameter('unload_x', 9.0)    # ①
        self.pose = None
        self.target = 'load'
        self.trips = 0
        self.goal_trips = 0
        self.speed = SPEED
        self.running = False
        self.cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.status_pub = self.create_publisher(CarrierStatus, 'carrier_status', 10)
        self.create_subscription(Pose, 'pose', self.pose_callback, 10)
        self.pen_client = self.create_client(SetPen, 'set_pen')
        self.create_service(Carry, 'carry', self.carry_callback)
        self.create_timer(0.1, self.move)

    def pose_callback(self, msg):
        self.pose = msg

    def carry_callback(self, request, response):
        if request.trips <= 0:    # ①
            response.accepted = False
            response.message = '하역 횟수는 1 이상이어야 합니다'
            return response
        self.goal_trips = request.trips    # ②
        self.speed = SPEED * request.speed_scale    # ③
        self.trips = 0
        self.running = True
        response.accepted = True
        response.message = f'{self.goal_trips}회 운반 시작'
        return response

    def move(self):
        if self.pose is None:
            return
        cmd = Twist()
        if self.running:
            load_x = self.get_parameter('load_x').value
            unload_x = self.get_parameter('unload_x').value    # ②
            goal_x = load_x if self.target == 'load' else unload_x
            error = goal_x - self.pose.x
            if abs(error) < TOLERANCE:
                self.arrive()
            else:
                cmd.linear.x = self.speed if error > 0 else -self.speed
        self.cmd_pub.publish(cmd)
        self.publish_status()

    def arrive(self):
        if self.target == 'load':
            self.get_logger().info('적재 완료 → 하역 지점으로')
            self.target = 'unload'
            self.set_pen(255, 140, 0)
        else:
            self.trips += 1
            self.get_logger().info(f'하역 완료 ({self.trips}/{self.goal_trips})')
            self.target = 'load'
            self.set_pen(255, 255, 255)
            if self.trips >= self.goal_trips:
                self.running = False
                self.get_logger().info('운반 끝')

    def set_pen(self, r, g, b):
        req = SetPen.Request()
        req.r = r
        req.g = g
        req.b = b
        req.width = 3
        self.pen_client.call_async(req)

    def publish_status(self):
        msg = CarrierStatus()
        if not self.running:
            msg.mode = 'STOP'
        elif self.target == 'load':
            msg.mode = 'TO_LOAD'
        else:
            msg.mode = 'TO_UNLOAD'
        msg.trips = self.trips
        msg.x = self.pose.x    # ③
        self.status_pub.publish(msg)


def main():
    rclpy.init()
    node = Carrier()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
