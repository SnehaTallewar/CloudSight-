FROM python:3.10-slim
WORKDIR /app

ENV TORCH_HOME=/app/.torch

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download model weights at build time so every container restart
# doesn't re-download ~75MB from the internet
RUN python -c "from torchvision.models.detection import fasterrcnn_mobilenet_v3_large_fpn as m, FasterRCNN_MobileNet_V3_Large_FPN_Weights as W; m(weights=W.DEFAULT)"

COPY main.py .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
