import os
import subprocess
from pathlib import Path
import shutil
from app.config import OUTPUT_PATH
import time
import uuid

OCR_SCRIPT = "/app/DeepSeek-OCR-2/DeepSeek-OCR2-master/DeepSeek-OCR2-vllm/run_dpsk_ocr2_pdf.py"

def process_pdf(input_file: str, output_dir: str = OUTPUT_PATH) -> dict:
    timings = {}
    t_total_start = time.time()
    job_id = str(uuid.uuid4())

    temp_input_dir = Path("/app/temp_input")
    temp_input_dir.mkdir(exist_ok=True)
    temp_file = temp_input_dir / "input.pdf"
    if temp_file.exists():
        temp_file.unlink()
    shutil.copy(input_file, temp_file)
    timings["prepare_input_sec"] = time.time() - t_total_start

    base_output_dir = Path(OUTPUT_PATH)
    base_output_dir.mkdir(exist_ok=True)
    for f in base_output_dir.glob("*"):
        if f.is_file():
            f.unlink()
        elif f.is_dir():
            shutil.rmtree(f)

    job_output_dir = base_output_dir / job_id
    job_output_dir.mkdir(parents=True, exist_ok=True)

    t1 = time.time()
    result = subprocess.run(
        ["python3", OCR_SCRIPT],
        capture_output=True,
        text=True,
        cwd="/app/DeepSeek-OCR-2/DeepSeek-OCR2-master/DeepSeek-OCR2-vllm"
    )
    timings["ocr_exec_sec"] = time.time() - t1

    if result.returncode != 0:
        raise RuntimeError(f"OCR завершился с ошибкой: {result.stderr}")

    for f in base_output_dir.glob("*"):
        if f == job_output_dir:
            continue
        if f.is_file() or f.is_dir():
            shutil.move(str(f), job_output_dir / f.name)
            
    with open(job_output_dir / "ocr_log.txt", "w", encoding="utf-8") as f:
        f.write(result.stdout)
        f.write("\n\n--- stderr ---\n\n")
        f.write(result.stderr)

    files = [f.name for f in job_output_dir.glob("*")]
    timings["total_sec"] = time.time() - t_total_start

    return {
        "job_id": job_id,
        "output_dir": str(job_output_dir),
        "files": files,
        "timings": timings
    }