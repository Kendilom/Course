FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc libpq-dev \
    && rm -rf /var/lib/apt/lists/*
RUN pip install -r requirements.txt

COPY db.py main.py test_db.py ./

CMD ["python", "main.py"]
