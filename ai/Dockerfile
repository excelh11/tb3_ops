# AI 추론용 이미지 (CPU). GPU용은 Dockerfile.gpu 를 보세요.
FROM python:3.12-slim

# OpenCV가 화면 없이 돌 때도 필요한 시스템 라이브러리
RUN apt-get update && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 1) CPU 전용 PyTorch(용량이 작음) → 2) ultralytics
RUN pip install --no-cache-dir torch==2.7.1 torchvision==0.22.1 \
        --index-url https://download.pytorch.org/whl/cpu
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 모델을 이미지 안에 미리 받아 둠 → 실행할 때 인터넷이 없어도 됨
# (설정 폴더는 누구나 쓸 수 있게 → --user 로 실행해도 오류 없음)
ENV YOLO_CONFIG_DIR=/tmp
RUN python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')" \
    && chmod -R a+rwX /tmp/Ultralytics

COPY detect.py .
ENV OUT_DIR=/out
ENTRYPOINT ["python", "detect.py"]
