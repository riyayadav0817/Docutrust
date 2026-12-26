from fastapi import FastAPI, Request, UploadFile, File
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import pymupdf
import docx
import os

app = FastAPI()

# Static Files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

# Upload Folder
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ---------------- Home Page ----------------

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"text": None}
    )


# ---------------- Upload ----------------

@app.post("/upload", response_class=HTMLResponse)
async def upload_file(request: Request, file: UploadFile = File(...)):

    filepath = os.path.join(UPLOAD_FOLDER, file.filename)

    # Save uploaded file
    with open(filepath, "wb") as f:
        f.write(await file.read())

    text = ""

    # ---------- PDF ----------
    if file.filename.lower().endswith(".pdf"):

        try:
            pdf = pymupdf.open(filepath)

            for page in pdf:
                text += page.get_text()

            pdf.close()

        except Exception as e:
            text = f"Error reading PDF: {e}"

    # ---------- DOCX ----------
    elif file.filename.lower().endswith(".docx"):

        try:
            document = docx.Document(filepath)

            for para in document.paragraphs:
                text += para.text + "\n"

        except Exception as e:
            text = f"Error reading DOCX: {e}"

    # ---------- TXT ----------
    elif file.filename.lower().endswith(".txt"):

        try:
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()

        except Exception as e:
            text = f"Error reading TXT: {e}"

    # ---------- Unsupported ----------
    else:

        text = "Unsupported File Type!"

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "text": text
        }
    )