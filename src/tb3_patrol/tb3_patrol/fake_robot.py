"""가짜 로봇 서버.

07번 nav2_web_server.py와 같은 주소(API)로 대답하지만, ROS 2도 실제 로봇도 필요 없습니다.
목표를 받으면 초당 FAKE_SPEED 미터로 그쪽을 향해 움직이는 척합니다.
테스트, Docker, CI에서 '로봇 대신' 쓰기 위한 프로그램입니다.

    python3 -m tb3_patrol.fake_robot          (또는 ros2 run tb3_patrol fake_robot)
"""
import math
import os
import threading
import time

from flask import Flask, jsonify, request

LIMIT = 20.0                                   # 이 범위(m)를 벗어난 목표는 거절합니다


def create_app(speed=None):
    """Flask 앱을 만듭니다. 테스트에서 속도를 바꿔 여러 개 만들 수 있게 함수로 둡니다."""
    speed = float(speed if speed is not None else os.environ.get('FAKE_SPEED', '1.0'))
    app = Flask(__name__)
    lock = threading.Lock()
    s = {'x': 0.0, 'y': 0.0, 'yaw': 0.0, 'goal': None, 'status': 'UNKNOWN', 't': time.time()}

    def update():
        """마지막으로 물어본 뒤 흐른 시간만큼 로봇을 목표 쪽으로 옮깁니다."""
        now = time.time()
        dt, s['t'] = now - s['t'], now
        if s['goal'] is None:
            return
        gx, gy, gyaw = s['goal']
        dx, dy = gx - s['x'], gy - s['y']
        d = math.hypot(dx, dy)
        step = speed * dt
        if d <= step:
            s.update(x=gx, y=gy, yaw=gyaw, goal=None, status='SUCCEEDED')
        else:
            s['x'] += dx / d * step
            s['y'] += dy / d * step

    def number(v):
        return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)

    @app.get('/health')
    def health():
        return jsonify(ok=True)

    @app.get('/api/state')
    def api_state():
        with lock:
            update()
            return jsonify(robot={'x': round(s['x'], 3), 'y': round(s['y'], 3), 'yaw': s['yaw']},
                           navigating=s['goal'] is not None)

    @app.get('/api/nav/status')
    def api_nav_status():
        with lock:
            update()
            return jsonify(navigating=s['goal'] is not None, status=s['status'])

    @app.post('/api/goal')
    def api_goal():
        g = request.get_json(silent=True) or {}
        x, y, yaw = g.get('x'), g.get('y'), g.get('yaw', 0.0)
        if not all(number(v) for v in (x, y, yaw)):
            return jsonify(success=False, error='x, y, yaw는 숫자여야 합니다'), 400
        if abs(x) > LIMIT or abs(y) > LIMIT:
            return jsonify(success=False, error='지도 밖 목표'), 200
        with lock:
            update()
            s['goal'] = (float(x), float(y), float(yaw))
            s['status'] = 'EXECUTING'
        return jsonify(success=True)

    @app.post('/api/nav/stop')
    def api_stop():
        with lock:
            update()
            if s['goal'] is not None:
                s['goal'] = None
                s['status'] = 'CANCELED'
        return jsonify(success=True)

    return app


def main():
    host = os.environ.get('HOST', '127.0.0.1')    # Docker 안에서는 0.0.0.0 으로 바꿉니다
    port = int(os.environ.get('PORT', '8080'))
    print('가짜 로봇 서버 시작: http://%s:%d  (Ctrl+C 로 종료)' % (host, port), flush=True)
    create_app().run(host=host, port=port)


if __name__ == '__main__':
    main()
