FROM python:3.12-slim
WORKDIR /app
COPY . .
ENV HOST=0.0.0.0 PORT=8000 DB_PATH=/data/sales.db
RUN mkdir -p /data
EXPOSE 8000
CMD ["python", "app.py"]
