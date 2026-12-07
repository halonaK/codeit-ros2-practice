#!/usr/bin/env python3
"""mini_arm 3축 순기구학"""
import math

H = 0.05     # 바닥 → 어깨 관절 높이 (m)
L1 = 0.20    # 어깨 → 팔꿈치
L2 = 0.15    # 팔꿈치 → 끝점


def fk(t1, t2, t3):
    """관절 각도(rad) → 끝점 위치 (x, y, z)"""
    r = L1 * math.cos(t2) + L2 * math.cos(t2 + t3)   # ①
    x = r * math.cos(t1)
    y = r * math.sin(t1)                             # ②
    z = H + L1 * math.sin(t2) + L2 * math.sin(t2 + t3)   # ③
    return x, y, z


if __name__ == '__main__':
    for deg in [(0, 0, 0), (0, 90, 0), (0, 90, -90), (30, 45, -45)]:
        q = [math.radians(d) for d in deg]
        print(deg, '->', [round(v, 3) for v in fk(*q)])
