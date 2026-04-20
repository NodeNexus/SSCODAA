FROM python:3.13-slim
WORKDIR /app
COPY backend backend
COPY frontend frontend
RUN useradd --system app
USER app
# Render and similar hosts pass the port in PORT
ENV HOST=0.0.0.0 PORT=5000 PYTHONUNBUFFERED=1
EXPOSE 5000
CMD ["python", "backend/server.py"]
