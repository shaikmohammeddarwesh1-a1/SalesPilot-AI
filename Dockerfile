FROM python:3.12-slim
WORKDIR /app
ENV HOST=0.0.0.0 PORT=8000 DB_PATH=/data/sales.db PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
RUN groupadd --system salespilot && useradd --system --gid salespilot salespilot && mkdir -p /data && chown salespilot:salespilot /data
COPY --chown=salespilot:salespilot . .
USER salespilot
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s CMD python -c "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:'+os.environ.get('PORT','8000')+'/health',timeout=3)"
CMD ["python", "app.py"]
