#!/usr/bin/env python3
"""OMX-F: 그리퍼가 아래를 보는 역기구학"""
import math

# ---- OMX-F 치수 (단위 m) ----
BASE_X = -0.01125                     # world 원점에서 joint1까지 앞뒤 거리
SHOULDER_Z = 0.034 + 0.0635           # 바닥에서 joint2까지 높이
L1 = math.hypot(0.0415, 0.11315)      # 어깨 → 팔꿈치
A1 = math.atan2(0.11315, 0.0415)      # 윗팔이 꺾여 있는 각도
L2 = 0.162                            # 팔꿈치 → 손목
WRIST = 0.0287 + 0.09193              # 손목 → 끝단 (아래 방향)


def ik_down(x, y, z, yaw=0.0):
    """끝단을 world 기준 (x, y, z)에 두고 그리퍼가 아래를 보는 관절값. 닿지 않으면 None."""
    j1 = math.atan2(y, x - BASE_X)               # ①
    r = math.hypot(y, x - BASE_X)                # 위에서 본 거리
    wr, wz = r, z + WRIST - SHOULDER_Z           # 손목 위치 (어깨 기준)
    d = math.hypot(wr, wz)
    if d > L1 + L2 or d < abs(L1 - L2):          # ②
        return None
    elbow = math.acos((L1**2 + L2**2 - d**2) / (2 * L1 * L2))   # 팔꿈치 안쪽 각 (코사인 법칙)
    e1 = math.atan2(wz, wr) + math.acos((L1**2 + d**2 - L2**2) / (2 * L1 * d))  # 윗팔이 수평에서 들린 각
    e2 = e1 - (math.pi - elbow)                  # 아랫팔이 수평에서 기운 각
    j2 = A1 - e1
    j3 = -e2 - j2
    j4 = math.pi / 2 - j2 - j3                   # ③
    j5 = (j1 - yaw + math.pi / 4) % (math.pi / 2) - math.pi / 4
    return [j1, j2, j3, j4, j5]


if __name__ == '__main__':
    q = ik_down(0.20, 0.0, 0.0125)
    print('관절값(rad):', [round(v, 3) for v in q])
    print('j2 + j3 + j4 =', round(q[1] + q[2] + q[3], 3))
    print('닿지 않는 곳:', ik_down(0.35, 0.0, 0.0125))
