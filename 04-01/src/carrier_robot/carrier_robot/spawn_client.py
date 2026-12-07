import rclpy
from rclpy.node import Node
from turtlesim.srv import Spawn


class SpawnClient(Node):
    def __init__(self):
        super().__init__('spawn_client')
        self.declare_parameter('y', 8.0)
        self.declare_parameter('name', 'turtle2')
        self.client = self.create_client(Spawn, '/spawn')    # ①
        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('/spawn 서비스 기다리는 중')

    def spawn(self, x, y, name):
        req = Spawn.Request()    # ②
        req.x = x
        req.y = y
        req.theta = 0.0    # 오른쪽을 보게 (A ↔ B 직선 왕복용)
        req.name = name
        return self.client.call_async(req)    # ③


def main():
    rclpy.init()
    node = SpawnClient()
    y = node.get_parameter('y').value
    name = node.get_parameter('name').value
    future = node.spawn(5.5, y, name)
    rclpy.spin_until_future_complete(node, future)
    node.get_logger().info(f'생성: {future.result().name}')
    node.destroy_node()
    rclpy.shutdown()
