from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
import pytesseract
import io

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/ocr")
async def ocr(file: UploadFile = File(...)):
    contents = await file.read()
    image = Image.open(io.BytesIO(contents))

    width, height = image.size

    data = pytesseract.image_to_data(
        image,
        output_type=pytesseract.Output.DICT
    )

    words = []
    n_boxes = len(data["text"])

    for i in range(n_boxes):

        # 🔥 SOLO nivel palabra
        if int(data["level"][i]) != 5:
            continue

        text = data["text"][i]
        if not text:
            continue

        text = text.strip()
        if text == "":
            continue

        try:
            conf = float(data["conf"][i])
        except:
            continue

        # 🔥 Filtro de calidad
        if conf < 60:
            continue

        words.append({
            "text": text,
            "left": int(data["left"][i]),
            "top": int(data["top"][i]),
            "width": int(data["width"][i]),
            "height": int(data["height"][i])
        })

    return {
        "width": width,
        "height": height,
        "words": words
    }