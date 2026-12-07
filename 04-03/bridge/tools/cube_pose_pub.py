#!/usr/bin/env python3
"""Gazebo의 큐브 위치를 ROS 토픽으로 내보낸다.

  /cube_poses              tf2_msgs/TFMessage   이름에 'cube'가 들어간 모든 모델 (child_frame_id = 모델 이름)
  /cubes/<이름>/pose        geometry_msgs/PoseStamped  큐브 하나씩

기준 프레임: world (= 로봇 link0 원점. joint1은 여기서 x로 -0.01125 떨어져 있음)
출처: gz 토픽 /world/<월드 이름>/pose/info (Gazebo 정답 위치, 카메라 대신)
월드 이름: 파라미터 world (기본값 empty)
"""
import threading
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped, TransformStamped
from tf2_msgs.msg import TFMessage
from gz.transport13 import Node as GzNode
from gz.msgs10.pose_v_pb2 import Pose_V

RATE = 20.0          # Hz
FRAME = 'world'


class CubePosePub(Node):
    def __init__(self):
        super().__init__('cube_pose_pub')
        self.lock = threading.Lock()
        self.latest = {}                      # 이름 -> (stamp, pose)
        self.all_pub = self.create_publisher(TFMessage, '/cube_poses', 10)
        self.one_pub = {}
        world = self.declare_parameter('world', 'empty').value   # Gazebo 월드 이름
        self.gz = GzNode()
        self.gz.subscribe(Pose_V, f'/world/{world}/pose/info', self.on_pose)
        self.get_logger().info(f'월드 {world}의 큐브 위치를 발행합니다')
        self.create_timer(1.0 / RATE, self.publish)

    def on_pose(self, msg):
        st = msg.header.stamp
        with self.lock:
            for p in msg.pose:
                if 'cube' in p.name:
                    self.latest[p.name] = ((st.sec, st.nsec), p)

    def publish(self):
        with self.lock:
            items = list(self.latest.items())
            self.latest_seen = set(self.latest)
            self.latest.clear()            # 사라진 큐브는 더 내보내지 않음
        tfm = TFMessage()
        for name, ((sec, nsec), p) in sorted(items):
            ps = PoseStamped()
            ps.header.stamp.sec, ps.header.stamp.nanosec = sec, nsec
            ps.header.frame_id = FRAME
            ps.pose.position.x, ps.pose.position.y, ps.pose.position.z = p.position.x, p.position.y, p.position.z
            o = p.orientation
            ps.pose.orientation.x, ps.pose.orientation.y, ps.pose.orientation.z, ps.pose.orientation.w = o.x, o.y, o.z, o.w
            if name not in self.one_pub:
                self.one_pub[name] = self.create_publisher(PoseStamped, f'/cubes/{name}/pose', 10)
            self.one_pub[name].publish(ps)
            t = TransformStamped()
            t.header = ps.header
            t.child_frame_id = name
            t.transform.translation.x, t.transform.translation.y, t.transform.translation.z = p.position.x, p.position.y, p.position.z
            t.transform.rotation = ps.pose.orientation
            tfm.transforms.append(t)
        if tfm.transforms:
            self.all_pub.publish(tfm)


def main():
    rclpy.init()
    rclpy.spin(CubePosePub())


if __name__ == '__main__':
    main()
