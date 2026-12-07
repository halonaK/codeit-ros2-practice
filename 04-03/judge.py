#!/usr/bin/env python3
"""큐브 위치로 성공·실패 판정하기"""
import math


def lifted(z_after_up, z_min):
    """들어 올린 단계가 끝났을 때 큐브 z가 기준보다 높으면 '들림'"""
    return z_after_up > z_min                                   # ①


def placed(cube, target, xy_tol, z_expected, z_tol):
    """큐브가 목표(target) 위에 제대로 놓였는가. cube·target = (x, y, z)
    target은 바닥의 놓는 곳이어도 되고, 쌓을 때는 아래 큐브여도 됩니다."""
    xy_gap = math.hypot(cube[0] - target[0], cube[1] - target[1])   # ②
    return xy_gap < xy_tol and abs(cube[2] - z_expected) < z_tol    # ③


if __name__ == '__main__':
    # 기준값 예시 (9-2의 성공·실패 기록을 비교해 정한 값)
    Z_MIN = 0.03
    XY_TOL, Z_EXPECTED, Z_TOL = 0.01, 0.0125, 0.005

    print('들림:', lifted(0.0685, Z_MIN), lifted(0.0125, Z_MIN))
    print('놓임:', placed((0.002, 0.197, 0.0125), (0.0, 0.2, 0.0), XY_TOL, Z_EXPECTED, Z_TOL))
