#!/usr/bin/env python3
"""OMX-F 작업 공간: ik_down()으로 닿는 곳과 닿지 않는 곳을 그린다"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from ik_down import ik_down, BASE_X

STEP = 0.005                        # 격자 간격 (m)
HEIGHTS = [0.0125, 0.0375, 0.0625]  # 바닥 큐브, 2층 큐브, 3층 큐브 중심 높이


def reachable(x, y, z):
    return ik_down(x, y, z) is not None                 # ①


# 1) 위에서 본 그림: 높이마다 닿는 x·y
xs = np.arange(-0.30, 0.30 + 1e-9, STEP)
ys = np.arange(-0.30, 0.30 + 1e-9, STEP)
fig, axes = plt.subplots(1, len(HEIGHTS), figsize=(12, 4))
for ax, z in zip(axes, HEIGHTS):
    pts = [(x, y) for x in xs for y in ys if reachable(x, y, z)]
    px, py = zip(*pts)
    ax.scatter(px, py, s=2)
    ax.plot(BASE_X, 0, 'r+', ms=10)            # joint1 축
    ax.set_title(f'z = {z} m')
    ax.set_aspect('equal'); ax.set_xlim(-0.3, 0.3); ax.set_ylim(-0.3, 0.3)
    ax.set_xlabel('x (m)'); ax.set_ylabel('y (m)')
    rs = [np.hypot(x - BASE_X, y) for x, y in pts]     # ②
    print(f'z={z}: joint1 축에서 거리 {min(rs):.3f} ~ {max(rs):.3f} m')
fig.tight_layout(); fig.savefig('workspace_top.png', dpi=100)

# 2) 옆에서 본 그림: joint1 축에서 거리 r과 높이 z
rs = np.arange(0.0, 0.32 + 1e-9, STEP)
zs = np.arange(-0.05, 0.30 + 1e-9, STEP)
pts = [(r, z) for r in rs for z in zs if reachable(BASE_X + r, 0.0, z)]   # ③
pr, pz = zip(*pts)
fig, ax = plt.subplots(figsize=(5, 5))
ax.scatter(pr, pz, s=2)
ax.axhline(0, color='k', lw=0.5)               # 바닥
ax.set_xlabel('r (m)'); ax.set_ylabel('z (m)'); ax.set_aspect('equal')
fig.tight_layout(); fig.savefig('workspace_side.png', dpi=100)
print('옆에서 본 최고 높이:', round(max(pz), 3), 'm')
