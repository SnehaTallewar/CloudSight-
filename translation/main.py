
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from googletrans import Translator

app = FastAPI(title="translation-service")

LANGUAGES = {"en", "hi", "te", "ta", "kn"}


class TranslateRequest(BaseModel):
    texts: list[str]
    target: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/translate")
async def translate(req: TranslateRequest):
    target = req.target.strip().lower()

    if target not in LANGUAGES:
        raise HTTPException(
            status_code=400,
            detail="Use en, hi, te, ta, or kn.",
        )

    if not req.texts:
        return {"translations": []}

    try:
        # Use Google's direct translation endpoint.
        async with Translator(
            service_urls=["translate.googleapis.com"]
        ) as translator:
            results = await translator.translate(
                req.texts,
                src="en",
                dest=target,
            )

        return {
            "translations": [item.text for item in results]
        }

    except Exception as e:
        print("Googletrans error:", repr(e))
        raise HTTPException(
            status_code=502,
            detail="Translation failed. Check the translation service terminal.",
        )
