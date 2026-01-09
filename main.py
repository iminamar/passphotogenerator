from fastapi import FastAPI, UploadFile, Form
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

from photo_processor import process_photo

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

import tempfile

# -----------------------
# Create FastAPI app
# -----------------------
app = FastAPI()

# -----------------------
# Enable CORS (IMPORTANT)
# -----------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------
# Generate Passport PDF
# -----------------------
@app.post("/generate")
async def generate(
    image: UploadFile,
    width: float = Form(...),
    height: float = Form(...),
    copies: int = Form(...)
):
    # Process image (face detect + background remove + resize)
    photo = process_photo(image.file, width, height)

    # Save processed photo temporarily
    photo_path = tempfile.NamedTemporaryFile(delete=False, suffix=".jpg").name
    photo.save(photo_path, quality=95)

    # Create PDF
    pdf_path = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf").name
    c = canvas.Canvas(pdf_path, pagesize=A4)

    page_w, page_h = A4
    img_w, img_h = photo.size

    scale = 0.25
    pw = img_w * scale
    ph = img_h * scale

    margin_x = 20
    margin_y = page_h - ph - 20

    x = margin_x
    y = margin_y

    for _ in range(copies):
        c.drawImage(photo_path, x, y, pw, ph)

        x += pw + 10
        if x + pw > page_w:
            x = margin_x
            y -= ph + 10

        if y < 20:
            c.showPage()
            x = margin_x
            y = margin_y

    c.save()

    return FileResponse(
        pdf_path,
        filename="passport_photos.pdf",
        media_type="application/pdf"
    )
