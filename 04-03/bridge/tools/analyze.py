#!/usr/bin/env python3
"""monitor CSV + 실행 로그 → 한 줄 요약. 사용: analyze.py run.csv run.log"""
import sys, csv, re, json
rows = list(csv.DictReader(open(sys.argv[1])))
log = open(sys.argv[2]).read()
for r in rows:
    for k in 'xyz':
        r[k] = float(r[k])
    r['grip'] = float(r['grip'])
res = {}
states = re.findall(r'\]: (HOME|ABOVE_PICK|DOWN_PICK|GRASP|UP_PICK|ABOVE_PLACE|DOWN_PLACE|RELEASE|UP_PLACE|GO_HOME|DONE|ERROR at \w+|RETRY\w*|GRASP_FAIL\w*|NO_CUBE\w*)', log)
res['last_state'] = states[-1] if states else 'none'
grips = re.findall(r'gripper reached=(\w+) stalled=(\w+) pos=([-\d.]+)', log)
res['grips'] = grips
if not rows:
    print(json.dumps(res, ensure_ascii=False)); sys.exit()
x0, y0, z0 = rows[0]['x'], rows[0]['y'], rows[0]['z']
# first state in which the cube moved >3mm
first = None
for r in rows:
    if ((r['x'] - x0) ** 2 + (r['y'] - y0) ** 2 + (r['z'] - z0) ** 2) ** 0.5 > 0.003:
        first = r['state']; break
res['first_move_state'] = first
zmax = max(rows, key=lambda r: r['z'])
res['zmax'] = round(zmax['z'], 4); res['zmax_state'] = zmax['state']
# per-state end z
per = {}
for r in rows:
    per[r['state']] = (round(r['x'], 3), round(r['y'], 3), round(r['z'], 3))
res['per_state_end'] = per
# drop: after being lifted (z>0.03), first state where z falls below 0.02 again
lifted = False; drop = None
for r in rows:
    if r['z'] > 0.03:
        lifted = True
    elif lifted and r['z'] < 0.02 and r['state'] not in ('DOWN_PLACE', 'RELEASE', 'UP_PLACE', 'GO_HOME', 'DONE'):
        drop = r['state']; break
res['lifted'] = lifted; res['drop_state'] = drop
f = rows[-1]
res['final'] = (round(f['x'], 4), round(f['y'], 4), round(f['z'], 4))
ok = abs(f['x'] - 0.0) <= 0.01 and abs(f['y'] - 0.20) <= 0.01 and f['z'] < 0.02 and res['last_state'] == 'DONE'
res['success'] = ok
print(json.dumps(res, ensure_ascii=False))
