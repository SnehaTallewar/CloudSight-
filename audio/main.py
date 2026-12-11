from io import BytesIO

from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from gtts import gTTS
from pydantic import BaseModel

app = FastAPI(title="audio-service")


class SpeakRequest(BaseModel):
    text: str
    lang: str = "en"


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/speak")
def speak(req: SpeakRequest):
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="text is empty")
    try:
        buf = BytesIO()
        gTTS(text=req.text, lang=req.lang).write_to_fp(buf)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"TTS failed: {e}")
    return Response(content=buf.getvalue(), media_type="audio/mpeg")
