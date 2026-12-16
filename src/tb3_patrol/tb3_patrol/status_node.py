"""로봇 위치를 웹 서버에서 읽어 ROS 2 토픽 /tb3_ops/state 로 1초마다 내보내는 노드.

Docker 안의 ROS 2와 밖의 ROS 2가 서로 토픽을 주고받는지 확인할 때 씁니다.

    ros2 run tb3_patrol status_node
    ros2 topic echo /tb3_ops/state          (다른 터미널)
"""
import json
import os

import rclpy
from rclpy.node import Node
import requests
from std_msgs.msg import String


class StatusNode(Node):

    def __init__(self):
        super().__init__('tb3_ops_status')
        self.url = os.environ.get('ROBOT_URL', 'http://localhost:8080')
        self.pub = self.create_publisher(String, '/tb3_ops/state', 10)
        self.create_timer(1.0, self.tick)

    def tick(self):
        try:
            data = requests.get(self.url + '/api/state', timeout=1).json()
        except requests.RequestException:
            data = {'robot': None, 'error': '웹 서버 연결 안 됨'}
        msg = String()
        msg.data = json.dumps(data, ensure_ascii=False)
        self.pub.publish(msg)


def main():
    rclpy.init()
    node = StatusNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
