#!/bin/bash
# ROS 2 환경과 우리 패키지(/ws/install)를 불러온 뒤, 받은 명령을 그대로 실행합니다.
set -e
source /opt/ros/jazzy/setup.bash
if [ -f /ws/install/setup.bash ]; then      # 개발 컨테이너처럼 아직 빌드 전이면 건너뜀
  source /ws/install/setup.bash
fi
exec "$@"
