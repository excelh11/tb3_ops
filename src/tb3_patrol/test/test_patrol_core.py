"""계산 부분 테스트: 네트워크도 로봇도 필요 없습니다."""
from tb3_patrol.patrol_core import distance, result_name, validate_stations


def test_result_name_korean():
    assert result_name('SUCCEEDED') == '도착'
    assert result_name('ABORTED') == '실패'


def test_result_name_unknown_word_stays():
    assert result_name('EXECUTING') == 'EXECUTING'


def test_distance_3_4_5():
    assert distance({'x': 0, 'y': 0}, {'x': 3, 'y': 4}) == 5


def test_distance_unknown_robot():
    assert distance(None, {'x': 1, 'y': 1}) is None


def test_good_stations_have_no_error():
    assert validate_stations([{'name': 'A', 'x': 1, 'y': 2, 'yaw_deg': 0}]) == []


def test_empty_coordinate_is_error():
    errors = validate_stations([{'name': 'A', 'x': None, 'y': 2, 'yaw_deg': 0}])
    assert errors == ['A의 x 좌표가 비어 있습니다']


def test_text_instead_of_number_is_error():
    errors = validate_stations([{'name': 'B', 'x': '1.0', 'y': 2, 'yaw_deg': 0}])
    assert len(errors) == 1 and '숫자' in errors[0]


def test_no_station_is_error():
    assert validate_stations([]) == ['정류장이 하나도 없습니다']
