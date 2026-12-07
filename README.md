# AI 로보틱스 [로봇 기구학 및 ROS2 제어] 실습 코드

교재 04-01·04-02·04-03의 실습 코드입니다. 교재의 빈칸(`_blank_`)을 채운 완성 코드이며, 코드 옆의 `# ①` 같은 표시는 교재 빈칸 번호입니다.
커밋은 교재의 큰 단락 순서대로 쌓여 있습니다. 교재 각 단락 끝의 커밋 링크를 열면 그 단락까지의 전체 코드를 볼 수 있습니다.

## 폴더
| 폴더 | 단원 | 내용 |
|---|---|---|
| `04-01/src/` | 04-01 ROS2 기초 | `carrier_robot`(노드), `carrier_interfaces`(메시지·서비스) |
| `04-02/src/` | 04-02 로봇팔의 구조와 좌표 | `mini_arm_description`(URDF·xacro·Gazebo·컨트롤러) |
| `04-02/scripts/` | 04-02 | 회전·FK·IK 계산, 가상 카메라 물체 찾기 |
| `04-03/` | 04-03 OMX-F pick & place | `ik_down.py`, `workspace.py`, `judge.py`, `bridge/`(상태 기계·기록 도구) |

## 실습 환경
- 공통: Ubuntu 24.04, ROS 2 Jazzy, Python 3.12
- 04-01 5번 단락: TurtleBot3(burger), Gazebo Harmonic, Cartographer, Nav2
- 04-02: Gazebo Harmonic, ros2_control(gz_ros2_control, ros2_controllers), MoveIt 2, numpy, OpenCV·cv_bridge(12번)
- 04-03: OMX Docker 컨테이너(open_manipulator, Zenoh), Gazebo Harmonic, MoveIt 2, matplotlib(5번)

## 실행 순서
### 04-01, 04-02 (ROS 2 패키지)
```bash
mkdir -p ~/ros2_ws/src
cp -r 04-01/src/* ~/ros2_ws/src/      # 04-02는 04-02/src/*
cd ~/ros2_ws
colcon build --symlink-install
source install/setup.bash
```
`04-02/scripts/`의 파일은 빌드 없이 `python3 <파일>`로 실행합니다.

### 04-03 (OMX 컨테이너 안 스크립트)
```bash
cd ~/open_manipulator/docker && ./container.sh enter
```
컨테이너 안에서 `zenohd` → `ros2 launch open_manipulator_bringup omx_f_gazebo.launch.py` → `ros2 launch open_manipulator_moveit_config omx_f_moveit.launch.py use_sim:=true` 순서로 켭니다.
`04-03/bridge/`는 컨테이너 안 `~/bridge/`에, `ik_down.py`·`workspace.py`·`judge.py`는 작업 폴더에 둡니다.
