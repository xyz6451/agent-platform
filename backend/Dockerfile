FROM python:3.12-slim

WORKDIR /app

# Install system deps for sentence-transformers / chromadb
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc g++ && \
    rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source
COPY app/ ./app/

# Pre-cache ONNX embedding model (avoids slow runtime download)
COPY onnx_model.tar.gz /tmp/
RUN mkdir -p /root/.cache/chroma/onnx_models/all-MiniLM-L6-v2 && \
    cp /tmp/onnx_model.tar.gz /root/.cache/chroma/onnx_models/all-MiniLM-L6-v2/ && \
    rm /tmp/onnx_model.tar.gz

# Create data directories
RUN mkdir -p /app/workspace /app/chroma_data /app/data

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
