FROM python:3.12-alpine

WORKDIR /app

RUN pip install --no-cache-dir requests

COPY monitor.py .

CMD ["python", "monitor.py"]