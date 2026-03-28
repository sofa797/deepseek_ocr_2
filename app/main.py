from fastapi import FastAPI, UploadFile, File
from pathlib import Path
import shutil
from app.ocr_service import process_pdf
from app.config import OUTPUT_PATH
from fastapi.responses import FileResponse
from fastapi import HTTPException
from fastapi.responses import JSONResponse

app = FastAPI(title="DeepSeek OCR2 API")

UPLOAD_DIR = Path("/app/uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@app.post("/upload/")
async def upload_pdf(file: UploadFile = File(...)):
    try:
        file_path = UPLOAD_DIR / file.filename

        with open(file_path, "wb") as f:
            shutil.copyfileobj(file.file, f)

        result = process_pdf(str(file_path))

        return JSONResponse(content=result)

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "message": str(e)
            }
        )


@app.get("/download/{job_id}/{filename}")
def download_file(job_id: str, filename: str):
    file_path = Path(OUTPUT_PATH) / job_id / filename

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(
        path=file_path,
        filename=filename,
        media_type="application/octet-stream"
    )


import zipfile

@app.get("/download_all/{job_id}")
def download_all(job_id: str):
    output_dir = Path(OUTPUT_PATH) / job_id
    zip_path = output_dir / "result.zip"

    with zipfile.ZipFile(zip_path, 'w') as zipf:
        for file in output_dir.glob("*"):
            if file.name != "result.zip":
                zipf.write(file, arcname=file.name)

    return FileResponse(
        zip_path,
        filename="result.zip",
        media_type="application/zip"
    )