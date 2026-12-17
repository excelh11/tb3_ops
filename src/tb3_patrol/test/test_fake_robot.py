"""가짜 로봇 서버 테스트: Flask가 주는 '가짜 브라우저(test_client)'로 주소를 불러 봅니다."""
import time

from tb3_patrol.fake_robot import create_app


def client(speed=100.0):
    return create_app(speed=speed).test_client()


def test_health():
    assert client().get('/health').get_json() == {'ok': True}


def test_goal_then_arrive():
    c = client(speed=100.0)                     # 아주 빠르게 움직이게 해서 바로 도착
    assert c.post('/api/goal', json={'x': 1.0, 'y': 1.0, 'yaw': 0.0}).get_json()['success']
    time.sleep(0.1)
    status = c.get('/api/nav/status').get_json()
    assert status == {'navigating': False, 'status': 'SUCCEEDED'}
    assert c.get('/api/state').get_json()['robot']['x'] == 1.0


def test_text_goal_is_rejected():
    r = client().post('/api/goal', json={'x': 'abc', 'y': 1.0})
    assert r.status_code == 400


def test_far_goal_is_rejected():
    r = client().post('/api/goal', json={'x': 999.0, 'y': 0.0})
    assert r.get_json()['success'] is False


def test_stop_cancels():
    c = client(speed=0.01)                      # 아주 느리게 -> 아직 가는 중
    c.post('/api/goal', json={'x': 5.0, 'y': 0.0, 'yaw': 0.0})
    assert c.get('/api/nav/status').get_json()['navigating'] is True
    c.post('/api/nav/stop')
    assert c.get('/api/nav/status').get_json() == {'navigating': False, 'status': 'CANCELED'}
