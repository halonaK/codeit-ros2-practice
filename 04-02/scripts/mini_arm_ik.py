#!/usr/bin/env python3
"""mini_arm 3축 역기구학 (FK로 검산)"""
import math

H = 0.05
L1 = 0.20
L2 = 0.15


def fk(t1, t2, t3):
    r = L1 * math.cos(t2) + L2 * math.cos(t2 + t3)
    return r * math.cos(t1), r * math.sin(t1), H + L1 * math.sin(t2) + L2 * math.sin(t2 + t3)


def ik(x, y, z, elbow_up=True):
    """끝점 위치 → 관절 각도(rad). 닿지 않으면 None."""
    t1 = math.atan2(y, x)                        # ①
    r = math.hypot(x, y)
    s = z - H
    c3 = (r**2 + s**2 - L1**2 - L2**2) / (2 * L1 * L2)
    if abs(c3) > 1:                              # ②
        return None
    t3 = -math.acos(c3) if elbow_up else math.acos(c3)
    t2 = math.atan2(s, r) - math.atan2(L2 * math.sin(t3), L1 + L2 * math.cos(t3))
    return t1, t2, t3


if __name__ == '__main__':
    target = (0.25, 0.10, 0.10)
    for up in (True, False):
        q = ik(*target, elbow_up=up)
        print('팔꿈치 위' if up else '팔꿈치 아래',
              [round(math.degrees(v), 1) for v in q],
              '검산', [round(v, 3) for v in fk(*q)])
    print('닿지 않는 곳:', ik(0.50, 0.0, 0.05))
