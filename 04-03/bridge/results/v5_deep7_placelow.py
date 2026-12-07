#!/usr/bin/env python3
"""OMX-F: 위에서 집는 IK + 컨트롤러 액션으로 큐브 하나 pick & place"""
import math

import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from control_msgs.action import FollowJointTrajectory, GripperCommand
from trajectory_msgs.msg import JointTrajectoryPoint
from std_msgs.msg import String

# ---- OMX-F 치수 (open_manipulator_description/urdf/omx_f) ----
BASE_X = -0.01125                     # joint1 위치 (베이스 앞뒤)
SHOULDER_Z = 0.034 + 0.0635           # joint2 높이
L1 = math.hypot(0.0415, 0.11315)      # 어깨 → 팔꿈치
A1 = math.atan2(0.11315, 0.0415)      # 윗팔이 꺾여 있는 각도
L2 = 0.162                            # 팔꿈치 → 손목
WRIST = 0.0287 + 0.09193              # 손목 → 끝단 (아래 방향)

JOINTS = ['joint1', 'joint2', 'joint3', 'joint4', 'joint5']
HOME = [0.0, -1.57, 1.57, 1.57, 0.0]
OPEN, CLOSE = 1.0, 0.1                # 2번에서 확인한 값으로

# ---- 작업 설정 ----
CUBE = 0.025                          # 큐브 한 변
PICK = (0.20, 0.00, 0.0)              # 큐브 x, y, 회전(rad)
PLACE = (0.00, 0.20, 0.0)             # 놓을 x, y, 회전
LEVEL = 0                             # 쌓는 층 (0 = 바닥)
LIFT = 0.06                           # 위에서 기다리는 높이


def ik_down(x, y, z, yaw=0.0):
    """끝단을 (x, y, z)에 두고 그리퍼는 아래를 보게 하는 관절값. 닿지 않으면 None."""
    j1 = math.atan2(y, x - BASE_X)
    r = math.hypot(y, x - BASE_X)
    wr, wz = r, z + WRIST - SHOULDER_Z          # 손목(joint4) 위치, 어깨 기준
    d = math.hypot(wr, wz)
    if d > L1 + L2 or d < abs(L1 - L2):
        return None
    elbow = math.acos((L1**2 + L2**2 - d**2) / (2 * L1 * L2))
    e1 = math.atan2(wz, wr) + math.acos((L1**2 + d**2 - L2**2) / (2 * L1 * d))
    e2 = e1 - (math.pi - elbow)
    j2 = A1 - e1
    j3 = -e2 - j2
    j4 = math.pi / 2 - j2 - j3                  # 2+3+4 = 90° → 아래를 봄
    j5 = (j1 - yaw + math.pi / 4) % (math.pi / 2) - math.pi / 4
    return [j1, j2, j3, j4, j5]


class Bridge(Node):
    def __init__(self):
        super().__init__('pick_place_bridge')
        self.arm = ActionClient(self, FollowJointTrajectory,
                                '/arm_controller/follow_joint_trajectory')
        self.grip = ActionClient(self, GripperCommand,
                                 '/gripper_controller/gripper_cmd')
        self.state_pub = self.create_publisher(String, '/pick_state', 10)
        self.arm.wait_for_server()
        self.grip.wait_for_server()

    def _wait(self, future):
        rclpy.spin_until_future_complete(self, future)
        return future.result()

    def state(self, name):
        self.state_pub.publish(String(data=name))
        self.get_logger().info(name)

    def move(self, q, sec=2.0):
        if q is None:
            return False
        goal = FollowJointTrajectory.Goal()
        goal.trajectory.joint_names = JOINTS
        pt = JointTrajectoryPoint(positions=q)
        pt.time_from_start.sec = int(sec)
        pt.time_from_start.nanosec = int((sec % 1) * 1e9)
        goal.trajectory.points = [pt]
        handle = self._wait(self.arm.send_goal_async(goal))
        if not handle.accepted:
            return False
        res = self._wait(handle.get_result_async()).result
        return res.error_code == 0

    def gripper(self, pos):
        goal = GripperCommand.Goal()
        goal.command.position = pos
        goal.command.max_effort = 10.0
        handle = self._wait(self.grip.send_goal_async(goal))
        res = self._wait(handle.get_result_async()).result
        self.get_logger().info(f'  gripper reached={res.reached_goal} stalled={res.stalled} pos={res.position:.4f}')
        return True

    def run(self):
        px, py, pyaw = PICK
        qx, qy, qyaw = PLACE
        grasp_z = CUBE / 2 - 0.007
        place_z = CUBE / 2 + LEVEL * CUBE - 0.0085
        steps = [
            ('HOME', lambda: self.move(HOME, 3) and self.gripper(OPEN)),
            ('ABOVE_PICK', lambda: self.move(ik_down(px, py, grasp_z + LIFT, pyaw))),
            ('DOWN_PICK', lambda: self.move(ik_down(px, py, grasp_z, pyaw), 1.5)),
            ('GRASP', lambda: self.gripper(CLOSE)),
            ('UP_PICK', lambda: self.move(ik_down(px, py, grasp_z + LIFT, pyaw), 4)),
            ('ABOVE_PLACE', lambda: self.move(ik_down(qx, qy, place_z + LIFT, qyaw), 6)),
            ('DOWN_PLACE', lambda: self.move(ik_down(qx, qy, place_z, qyaw), 1.5)),
            ('RELEASE', lambda: self.gripper(OPEN)),
            ('UP_PLACE', lambda: self.move(ik_down(qx, qy, place_z + LIFT, qyaw), 1.5)),
            ('GO_HOME', lambda: self.move(HOME, 3)),
        ]
        for name, act in steps:
            self.state(name)
            if not act():
                self.state(f'ERROR at {name}')
                return
        self.state('DONE')


def main():
    rclpy.init()
    node = Bridge()
    node.run()
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
