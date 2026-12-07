#!/usr/bin/env python3
"""회전 행렬과 동차변환 연습"""
import math
import numpy as np

np.set_printoptions(precision=4, suppress=True)


def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def transform(R, t):
    """회전 R(3x3)과 이동 t(3)를 4x4 동차변환 행렬로"""
    T = np.eye(4)
    T[:3, :3] = R     # ①
    T[:3, 3] = t      # ②
    return T


# 1) 회전 순서
p = np.array([0.1, 0, 0])
print('z 먼저 → y:', rot_y(math.pi / 2) @ rot_z(math.pi / 2) @ p)
print('y 먼저 → z:', rot_z(math.pi / 2) @ rot_y(math.pi / 2) @ p)

# 2) 위에서 내려다보는 카메라: base_link에서 (0.25, 0, 0.6), x축으로 180° 돌아 아래를 봄
T_base_cam = transform(rot_x(math.pi), [0.25, 0, 0.6])
p_cam = np.array([0.05, 0.02, 0.55, 1])         # 카메라 좌표계에서 본 물체
p_base = T_base_cam @ p_cam                     # ③
print('base_link 기준 물체 위치:', p_base[:3])

# 3) 거꾸로: base_link 좌표 → 카메라 좌표
print('다시 카메라 기준:', (np.linalg.inv(T_base_cam) @ p_base)[:3])  # ④
