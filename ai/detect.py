"""사진 한 장에서 물체를 찾아 개수를 세고, 상자를 그린 그림을 저장합니다.

    python detect.py                 (사진을 안 주면 ultralytics에 들어 있는 bus.jpg 사용)
    python detect.py 내사진.jpg

환경변수
    OUT_DIR  결과 그림을 저장할 폴더 (기본 ./out)
    MODEL    모델 파일 (기본 yolov8n.pt, 없으면 자동으로 내려받음)
    REPEAT   시간을 잴 때 반복할 횟수 (기본 5, 첫 1회 준비 실행은 빼고 평균)
"""
import collections
import os
import sys
import time

import torch
from ultralytics import YOLO
from ultralytics.utils import ASSETS

src = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / 'bus.jpg')
out_dir = os.environ.get('OUT_DIR', 'out')
device = 'cuda:0' if torch.cuda.is_available() else 'cpu'

print('torch', torch.__version__, '| 장치:', device,
      '| GPU:', torch.cuda.get_device_name(0) if device != 'cpu' else '없음')

model = YOLO(os.environ.get('MODEL', 'yolov8n.pt'))
repeat = int(os.environ.get('REPEAT', '5'))
r = model(src, device=device, verbose=False)[0]          # 준비 실행 (첫 실행은 느려서 빼고 잼)
t0 = time.time()
for _ in range(repeat):
    r = model(src, device=device, verbose=False)[0]
ms = (time.time() - t0) / repeat * 1000

names = [r.names[int(c)] for c in r.boxes.cls]
print('사진:', src)
print('찾은 물체 수: %d개  (한 장에 평균 %.0f ms)' % (len(names), ms))
for name, n in collections.Counter(names).most_common():
    print('  %-10s %d' % (name, n))

os.makedirs(out_dir, exist_ok=True)
path = os.path.join(out_dir, 'result.jpg')
r.save(filename=path)
if not os.access(path, os.W_OK) or os.path.getmtime(path) < time.time() - 60:
    raise SystemExit('저장 실패: %s 에 쓸 수 없습니다 (파일 주인 확인: ls -l)' % path)
print('저장:', path)
