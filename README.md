# tb3_ops

TurtleBot3 순찰 프로그램(08번)을 팀이 함께 고치고, Docker로 묶고, 자동으로 검사하고, 로봇에 배포하기 위한 실습 저장소입니다.

- `src/tb3_patrol/` : ROS 2 패키지 (순찰 프로그램, 가짜 로봇 서버, 상태 토픽 노드)

## 실행 방법

    ros2 run tb3_patrol fake_robot
    ros2 run tb3_patrol patrol

기본 순찰은 1바퀴입니다.