FROM pytorch/pytorch:2.2.0-cuda12.1-cudnn8-devel

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV HF_HOME=/root/.cache/huggingface
ENV TRANSFORMERS_CACHE=/root/.cache/huggingface
ENV OUTPUT_PATH=/app/outputs
ENV INPUT_PATH=/app/uploads

RUN apt-get update && apt-get install -y \
    git curl poppler-utils libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN git clone https://github.com/deepseek-ai/DeepSeek-OCR-2.git

COPY app/config.py /app/DeepSeek-OCR-2/DeepSeek-OCR2-master/DeepSeek-OCR2-vllm/config.py

COPY app /app/app

RUN pip install --upgrade pip setuptools wheel

RUN pip install https://github.com/vllm-project/vllm/releases/download/v0.8.5/vllm-0.8.5+cu121-cp38-abi3-manylinux1_x86_64.whl
RUN pip install --no-cache-dir -r DeepSeek-OCR-2/requirements.txt
RUN pip install flash-attn==2.7.3 --no-build-isolation
RUN pip install fastapi uvicorn python-multipart

RUN mkdir -p /app/uploads /app/outputs

WORKDIR /app/DeepSeek-OCR-2/DeepSeek-OCR2-master/DeepSeek-OCR2-vllm

WORKDIR /app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]