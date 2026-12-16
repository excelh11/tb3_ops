"""TurtleBot3 순찰: 웹 관제 서버를 통해 정류장을 차례로 방문합니다.

08번 patrol.py와 같은 흐름이지만, 설정을 코드 대신 '환경변수'와 'JSON 파일'에서 읽습니다.
그래야 같은 프로그램을 내 PC, Docker, CI, 로봇에서 코드 수정 없이 돌릴 수 있습니다.

    ROBOT_URL      웹 서버 주소            (기본 http://localhost:8080)
    STATIONS_FILE  정류장 JSON 파일        (기본 패키지의 config/stations.json)
    ROUNDS         몇 바퀴 돌지            (기본 1)
    STAY           정류장에서 머무는 초     (기본 1)
    LOG_FILE       기록 CSV 경로           (기본 ./patrol_log.csv)
"""
import csv
import datetime
import math
import os
import sys
import time

import requests

from tb3_patrol.patrol_core import distance, load_stations, result_name, validate_stations

HERE = os.path.dirname(os.path.abspath(__file__))


def default_stations_file():
    """설치된 패키지(share/tb3_patrol/config)나 소스 폴더(config/)에서 stations.json을 찾습니다."""
    try:
        from ament_index_python.packages import get_package_share_directory
        path = os.path.join(get_package_share_directory('tb3_patrol'), 'config', 'stations.json')
        if os.path.exists(path):
            return path
    except Exception:                          # ROS 2 없이 실행할 때
        pass
    return os.path.join(HERE, '..', 'config', 'stations.json')


ROBOT = os.environ.get('ROBOT_URL', 'http://localhost:8080')
STATIONS_FILE = os.environ.get('STATIONS_FILE') or default_stations_file()
ROUNDS = int(os.environ.get('ROUNDS', '1'))
STAY = float(os.environ.get('STAY', '1'))
LOG_FILE = os.environ.get('LOG_FILE', 'patrol_log.csv')
TIMEOUT = float(os.environ.get('TIMEOUT', '90'))
POLL = 0.2
START_WAIT = 5


def get_status():
    return requests.get(ROBOT + '/api/nav/status', timeout=3).json()


def send_goal(st):
    r = requests.post(ROBOT + '/api/goal', timeout=3,
                      json={'x': st['x'], 'y': st['y'], 'yaw': math.radians(st['yaw_deg'])})
    return r.json().get('success', False)


def robot_position():
    return requests.get(ROBOT + '/api/state', timeout=3).json()['robot']


def stop():
    try:
        requests.post(ROBOT + '/api/nav/stop', timeout=3)
    except requests.RequestException:
        pass


def wait_until_started():
    t0 = time.time()
    while time.time() - t0 < START_WAIT:
        if get_status()['navigating']:
            return True
        time.sleep(POLL)
    return False


def wait_until_done(started_at):
    while time.time() - started_at < TIMEOUT:
        s = get_status()
        if not s['navigating']:
            return result_name(s['status'])
        time.sleep(POLL)
    stop()
    return '시간초과'


def visit(st, t0):
    if not send_goal(st):
        return '보내기 실패'
    if not wait_until_started():
        d = distance(robot_position(), st)
        return '도착' if d is not None and d < 0.25 else '출발 안 함'
    return wait_until_done(t0)


def run():
    """순찰을 한 번 실행하고 결과 목록을 돌려줍니다(테스트에서 직접 부를 수 있게 분리)."""
    stations = load_stations(STATIONS_FILE)
    errors = validate_stations(stations)
    if errors:
        for e in errors:
            print('설정 오류:', e)
        sys.exit(1)
    results = []
    with open(LOG_FILE, 'a', newline='', encoding='utf-8') as f:
        log = csv.writer(f)
        for n in range(ROUNDS):
            for st in stations:
                t0 = time.time()
                print('[%d바퀴] %s 으로 출발' % (n + 1, st['name']), flush=True)
                result = visit(st, t0)
                sec = round(time.time() - t0, 1)
                print('   %s (%s초)' % (result, sec), flush=True)
                log.writerow([datetime.datetime.now().isoformat(timespec='seconds'),
                              n + 1, st['name'], result, sec])
                f.flush()
                results.append(result)
                time.sleep(STAY)
    print('순찰 종료 - 기록은 %s' % LOG_FILE, flush=True)
    return results


def main():
    try:
        run()
    except KeyboardInterrupt:
        stop()
        print('\n중단 - 로봇에 정지(Stop)를 보냈습니다')
    except requests.ConnectionError:
        print('웹서버에 연결할 수 없습니다: %s' % ROBOT)
        sys.exit(1)


if __name__ == '__main__':
    main()
