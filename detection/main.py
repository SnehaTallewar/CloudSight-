from io import BytesIO

import torch
from fastapi import FastAPI, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError
from torchvision.models.detection import (
    FasterRCNN_MobileNet_V3_Large_FPN_Weights,
    fasterrcnn_mobilenet_v3_large_fpn,
)
from torchvision.transforms import functional as F

MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5MB
SCORE_THRESHOLD = 0.8

app = FastAPI(title="detection-service")

# Loaded once at startup, not per request
weights = FasterRCNN_MobileNet_V3_Large_FPN_Weights.DEFAULT
model = fasterrcnn_mobilenet_v3_large_fpn(weights=weights)
model.eval()
CATEGORIES = weights.meta["categories"]


@app.get("/health")
def health():
    return {"status": "ok"}


# Plain `def` (not `async def`): FastAPI runs it in a threadpool, so the
# heavy, blocking model call doesn't freeze the whole event loop.
@app.post("/detect")
def detect(file: UploadFile):
    # Read at most limit+1 bytes so a huge upload can't fill memory first
    contents = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(contents) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Image too large (max 5MB)")

    try:
        image = Image.open(BytesIO(contents)).convert("RGB")
    except (UnidentifiedImageError, OSError):
        raise HTTPException(status_code=400, detail="Invalid image file")

    image.thumbnail((800, 800))
    tensor = F.to_tensor(image)

    with torch.inference_mode():
        output = model([tensor])[0]

    detected = []
    for label, score in zip(output["labels"], output["scores"]):
        if score > SCORE_THRESHOLD:
            name = CATEGORIES[label.item()]
            if name not in detected:
                detected.append(name)

    return {"detected_objects": detected}
