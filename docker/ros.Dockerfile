# ROS 2 Jazzy + tb3_patrol 패키지 이미지
FROM ros:jazzy-ros-base

# 패키지가 필요로 하는 것 + 테스트 도구
RUN apt-get update && apt-get install -y --no-install-recommends \
        python3-flask python3-requests python3-pytest ros-jazzy-ament-flake8 \
    && rm -rf /var/lib/apt/lists/*

# 컨테이너(root)와 내 PC(내 계정)가 공유 메모리 권한 때문에 메시지를 못 받는 문제를 피하려고
# ROS 2 통신을 네트워크(UDP)로만 하게 함
ENV FASTDDS_BUILTIN_TRANSPORTS=UDPv4

WORKDIR /ws
COPY src ./src
RUN . /opt/ros/jazzy/setup.sh && colcon build

# 컨테이너가 켜질 때마다 ROS 2와 우리 패키지를 자동으로 불러오기
COPY docker/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
CMD ["ros2", "run", "tb3_patrol", "fake_robot"]
