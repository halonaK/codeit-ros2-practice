import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from nav2_msgs.action import NavigateToPose

# 예시 값입니다. 5-3 표에 적은 지도 좌표로 바꾸세요 (map 기준, m)
STOPS = [
    ('적재 A', 1.5, 0.5),
    ('하역 B', 3.5, 0.0),
    ('적재 A', 1.5, 0.5),
]


class CarrierNav(Node):
    def __init__(self):
        super().__init__('carrier_nav')
        self.client = ActionClient(self, NavigateToPose, 'navigate_to_pose')    # ①
        self.index = 0

    def go_next(self):
        if self.index >= len(STOPS):
            self.get_logger().info('운반 끝 (Ctrl+C로 종료)')
            return
        name, x, y = STOPS[self.index]
        goal = NavigateToPose.Goal()
        goal.pose.header.frame_id = 'map'    # ②
        goal.pose.header.stamp = self.get_clock().now().to_msg()
        goal.pose.pose.position.x = x
        goal.pose.pose.position.y = y
        goal.pose.pose.orientation.w = 1.0
        self.get_logger().info(f'{name}(으)로 출발: ({x}, {y})')
        future = self.client.send_goal_async(goal, feedback_callback=self.on_feedback)
        future.add_done_callback(self.on_goal_response)

    def on_feedback(self, msg):
        self.get_logger().info(
            f'남은 거리 {msg.feedback.distance_remaining:.2f} m', throttle_duration_sec=1.0)

    def on_goal_response(self, future):
        handle = future.result()
        if not handle.accepted:
            self.get_logger().info('목표 거부')
            return
        handle.get_result_async().add_done_callback(self.on_result)

    def on_result(self, future):
        status = future.result().status    # 4이면 성공(SUCCEEDED)
        self.get_logger().info(f'{STOPS[self.index][0]} 도착, 상태 {status}')
        self.index += 1    # ③
        self.go_next()


def main():
    rclpy.init()
    node = CarrierNav()
    node.client.wait_for_server()
    node.go_next()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
