
import base64
from pathlib import Path

import httpx
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="CloudSight Gateway")

# Service URLs
DETECTION_URL = "http://127.0.0.1:8001"
TRANSLATION_URL = "http://127.0.0.1:8002"
AUDIO_URL = "http://127.0.0.1:8003"

# Frontend location
BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"

app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR)),
    name="static",
)


@app.get("/")
def home():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


def make_sentence(objects: list[str]) -> str:
    """Convert detected object labels into a natural English sentence."""

    # Remove empty labels and duplicate detections.
    clean_objects = list(
        dict.fromkeys(
            obj.strip().lower()
            for obj in objects
            if obj and obj.strip()
        )
    )

    if not clean_objects:
        return "I could not identify any objects in this picture."

    def add_article(word: str) -> str:
        # Basic article selection for common object labels.
        first_word = word.split()[0].lower()

        # Some words need special handling.
        if first_word in {"hour", "honest", "honor"}:
            article = "an"
        elif first_word in {"university", "uniform", "user", "european"}:
            article = "a"
        else:
            article = (
                "an"
                if first_word[0] in "aeiou"
                else "a"
            )

        return f"{article} {word}"

    described_objects = [add_article(obj) for obj in clean_objects]

    if len(described_objects) == 1:
        return f"There is {described_objects[0]} in the picture."

    if len(described_objects) == 2:
        joined = " and ".join(described_objects)
    else:
        joined = (
            ", ".join(described_objects[:-1])
            + ", and "
            + described_objects[-1]
        )

    return f"The picture contains {joined}."


@app.post("/detect")
async def detect(
    file: UploadFile = File(...),
    target_lang: str = Form("en"),
):
    image_bytes = await file.read()

    async with httpx.AsyncClient(timeout=60) as client:

        # 1. Detect objects in the image.
        try:
            response = await client.post(
                f"{DETECTION_URL}/detect",
                files={
                    "file": (
                        file.filename or "image.jpg",
                        image_bytes,
                        file.content_type or "application/octet-stream",
                    )
                },
            )
            response.raise_for_status()

        except httpx.RequestError:
            raise HTTPException(
                status_code=503,
                detail="Detection service is unavailable.",
            )

        except httpx.HTTPStatusError as exc:
            raise HTTPException(
                status_code=502,
                detail="Object detection failed.",
            ) from exc

        objects = response.json().get("detected_objects", [])

        # Keep the original English labels for the frontend tags.
        result = {
            "detected_objects": objects,
            "translated_text": None,
            "audio_base64": None,
            "warnings": [],
        }

        if not objects:
            result["translated_text"] = (
                "I could not identify any objects in this picture."
            )
            return result

        # 2. Turn object labels into a complete sentence.
        spoken_text = make_sentence(objects)

        # 3. Translate the complete sentence, not individual labels.
        lang = target_lang.strip().lower()

        supported_languages = {"en", "hi", "te", "ta", "kn"}

        if lang not in supported_languages:
            raise HTTPException(
                status_code=400,
                detail="Choose English, Hindi, Telugu, Tamil, or Kannada.",
            )

        if lang != "en":
            try:
                translation_response = await client.post(
                    f"{TRANSLATION_URL}/translate",
                    json={
                        "texts": [spoken_text],
                        "target": lang,
                    },
                    timeout=20,
                )
                translation_response.raise_for_status()

                translations = translation_response.json().get(
                    "translations", []
                )

                if not translations or not translations[0].strip():
                    raise ValueError("Translation was empty.")

                spoken_text = translations[0]

            except (httpx.HTTPError, ValueError, KeyError):
                result["warnings"].append(
                    "Translation unavailable. Using English instead."
                )
                lang = "en"

        result["translated_text"] = spoken_text

        # 4. Generate speech from the complete sentence.
        try:
            audio_response = await client.post(
                f"{AUDIO_URL}/speak",
                json={
                    "text": spoken_text,
                    "lang": lang,
                },
                timeout=30,
            )
            audio_response.raise_for_status()

            result["audio_base64"] = base64.b64encode(
                audio_response.content
            ).decode("utf-8")

        except httpx.HTTPError:
            result["warnings"].append(
                "Audio generation failed. You can still read the description."
            )

    return result
