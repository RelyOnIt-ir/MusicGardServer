FROM docker.arvancloud.ir/library/python:3.13-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY musicgard/ musicgard/
USER 65534:65534
CMD ["uvicorn", "musicgard.main:app", "--host", "0.0.0.0", "--port", "8000"]
