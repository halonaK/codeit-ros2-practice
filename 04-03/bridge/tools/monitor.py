#!/usr/bin/env python3
"""큐브 위치(gz)와 /pick_state, 그리퍼 관절값을 CSV로 기록한다. 사용: monitor.py out.csv"""
import sys, time, threading, signal, math
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from sensor_msgs.msg import JointState
from gz.transport13 import Node as GzNode
from gz.msgs10.pose_v_pb2 import Pose_V

out = open(sys.argv[1], 'w')
out.write('t,state,x,y,z,grip,roll,pitch,yaw\n')
lock = threading.Lock()
cur = {'state': 'START', 'pose': None, 'grip': float('nan')}


def on_pose(msg):
    for p in msg.pose:
        if p.name == 'red_cube':
            with lock:
                o = p.orientation
                r = math.degrees(math.atan2(2*(o.w*o.x+o.y*o.z), 1-2*(o.x*o.x+o.y*o.y)))
                pi_ = math.degrees(math.asin(max(-1, min(1, 2*(o.w*o.y-o.z*o.x)))))
                ya = math.degrees(math.atan2(2*(o.w*o.z+o.x*o.y), 1-2*(o.y*o.y+o.z*o.z)))
                cur['pose'] = (p.position.x, p.position.y, p.position.z, r, pi_, ya)


gz = GzNode()
gz.subscribe(Pose_V, '/world/empty/pose/info', on_pose)

rclpy.init()
n = Node('cube_monitor')
n.create_subscription(String, '/pick_state', lambda m: cur.__setitem__('state', m.data), 10)


def on_js(m):
    if 'gripper_joint_1' in m.name:
        cur['grip'] = m.position[m.name.index('gripper_joint_1')]


n.create_subscription(JointState, '/joint_states', on_js, 10)
stop = False
signal.signal(signal.SIGTERM, lambda *a: globals().__setitem__('stop', True))
signal.signal(signal.SIGINT, lambda *a: globals().__setitem__('stop', True))
t0 = time.time(); last = 0
while not stop and rclpy.ok():
    rclpy.spin_once(n, timeout_sec=0.01)
    now = time.time()
    if now - last >= 0.05:
        last = now
        with lock:
            p = cur['pose']
        if p:
            out.write(f'{now - t0:.2f},{cur["state"]},{p[0]:.4f},{p[1]:.4f},{p[2]:.4f},{cur["grip"]:.4f},{p[3]:.1f},{p[4]:.1f},{p[5]:.1f}\n')
out.close()
rclpy.shutdown()
