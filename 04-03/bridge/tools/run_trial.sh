#!/bin/bash
# 사용: run_trial.sh <script.py> <tag>   (컨테이너 안, ROS 환경에서)
SCRIPT=$1; TAG=$2; D=/root/bridge/results/logs; mkdir -p $D
CX=${CUBE_X:-0.20}; CY=${CUBE_Y:-0.0}
gz service -s /world/empty/remove --reqtype gz.msgs.Entity --reptype gz.msgs.Boolean --timeout 300 --req 'name: "red_cube" type: MODEL' >/dev/null
sleep 1
ros2 run ros_gz_sim create -name red_cube -x $CX -y $CY -z 0.0125 -string "<sdf version='1.9'><model name='red_cube'><link name='link'><inertial><mass>0.02</mass><inertia><ixx>2.1e-6</ixx><iyy>2.1e-6</iyy><izz>2.1e-6</izz></inertia></inertial><collision name='c'><geometry><box><size>0.025 0.025 0.025</size></box></geometry>${CUBE_SURFACE}</collision><visual name='v'><geometry><box><size>0.025 0.025 0.025</size></box></geometry><material><diffuse>1 0 0 1</diffuse><ambient>1 0 0 1</ambient></material></visual></link></model></sdf>" >/dev/null 2>&1
sleep 2
python3 /root/bridge/tools/monitor.py $D/$TAG.csv & MON=$!
sleep 1
timeout ${TRIAL_TIMEOUT:-120} python3 $SCRIPT > $D/$TAG.log 2>&1
sleep 2
kill -INT $MON; wait $MON 2>/dev/null
echo "$TAG $(python3 /root/bridge/tools/analyze.py $D/$TAG.csv $D/$TAG.log)" | tee -a /root/bridge/results/trials.jsonl
