"""순찰의 '계산' 부분만 모은 파일.

네트워크도 로봇도 쓰지 않으므로 자동 테스트가 가장 쉬운 부분입니다.
"""
import json
import os
import math

RESULT_NAMES = {'SUCCEEDED': '도착', 'ABORTED': '실패', 'CANCELED': '취소'}


def result_name(status):
    """Nav2 상태 단어를 한국어 결과로 바꿉니다. 모르는 단어는 그대로 돌려줍니다."""
    return RESULT_NAMES.get(status, status)


def distance(robot, station):
    """로봇과 정류장 사이 거리(m). 로봇 위치를 모르면 None."""
    if robot is None:
        return None
    return math.hypot(robot['x'] - station['x'], robot['y'] - station['y'])


def _finite_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def validate_stations(stations):
    """정류장 목록의 문제를 찾아 문장 목록으로 돌려줍니다. 빈 목록이면 문제 없음."""
    errors = []
    if not stations:
        return ['정류장이 하나도 없습니다']
    for i, st in enumerate(stations):
        name = st.get('name', '%d번' % (i + 1))
        for key in ('x', 'y', 'yaw_deg'):
            v = st.get(key)
            if v is None:
                errors.append('%s의 %s 좌표가 비어 있습니다' % (name, key))
            elif not _finite_number(v):
                errors.append('%s의 %s 값은 숫자여야 합니다: %r' % (name, key, v))
    return errors


def load_stations(path):
    """JSON 파일에서 정류장 목록을 읽습니다."""
    with open(path, encoding='utf-8') as f:
        return json.load(f)['stations']
