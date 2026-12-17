"""통합 테스트: 가짜 로봇 서버를 진짜로 켜고, 순찰 프로그램을 끝까지 돌려 봅니다."""
import csv
import os
import socket
import subprocess
import sys
import threading

from tb3_patrol.fake_robot import create_app
from werkzeug.serving import make_server

HERE = os.path.dirname(os.path.abspath(__file__))
STATIONS = os.path.join(HERE, '..', 'config', 'stations.json')


def free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def test_patrol_visits_every_station(tmp_path):
    port = free_port()
    server = make_server('127.0.0.1', port, create_app(speed=20.0))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    log = tmp_path / 'log.csv'
    env = dict(os.environ, ROBOT_URL='http://127.0.0.1:%d' % port, STATIONS_FILE=STATIONS,
               ROUNDS='1', STAY='0', LOG_FILE=str(log), TIMEOUT='10')
    try:
        out = subprocess.run([sys.executable, '-m', 'tb3_patrol.patrol'], env=env,
                             capture_output=True, text=True, timeout=60)
    finally:
        server.shutdown()
    assert out.returncode == 0, out.stdout + out.stderr
    rows = list(csv.reader(open(log, encoding='utf-8')))
    assert [r[2] for r in rows] == ['A', 'B', 'C']
    assert all(r[3] == '도착' for r in rows)
