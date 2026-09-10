from PIL import Image, ImageOps
from io import BytesIO
from PIL import Image
from io import BytesIO
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from bria_enhance import enhance_image
from pathlib import Path
import os
import uuid

app = FastAPI()

UPLOAD_FOLDER = Path("uploads")
UPLOAD_FOLDER.mkdir(exist_ok=True)

app.mount("/images", StaticFiles(directory=str(UPLOAD_FOLDER)), name="images")

ALLOWED_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp"
}

MAX_FILE_SIZE = 10 * 1024 * 1024

@app.get("/")
def home():
    return {"message": "NOOL AI Image Studio is running"}

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "NOOL AI Image Studio"
    }

@app.post("/enhance")
async def enhance(file: UploadFile = File(...)):

    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, PNG and WEBP images are allowed."
        )

    contents = await file.read()

    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image size must be less than 10 MB."
        )

    try:
        image = Image.open(BytesIO(contents))
        image = ImageOps.exif_transpose(image)
        image.load()
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is not a valid image."
        )

    image_id = uuid.uuid4().hex

    extension = Path(file.filename).suffix.lower()

    input_file = UPLOAD_FOLDER / f"{image_id}_original{extension}"
    output_file = UPLOAD_FOLDER / f"{image_id}_enhanced.png"

    image.save(input_file)

    try:
        enhance_image(str(input_file), str(output_file))
    except Exception:
        raise HTTPException(
            status_code=502,
            detail="AI image enhancement service failed."
        )
    finally:
        if input_file.exists():
            os.remove(input_file)

    return {
        "success": True,
        "message": "Image enhanced successfully",
        "image_url": f"/images/{output_file.name}"
    }