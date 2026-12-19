FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN apt-get update && apt-get install -y --no-install-recommends \
        gcc libpq-dev curl ca-certificates \
    && curl -fsSL https://deb.nodesource.com/setup_22.x | bash - \
    && apt-get install -y --no-install-recommends nodejs \
    && npm install -g allure \
    && rm -rf /var/lib/apt/lists/*
RUN pip install -r requirements.txt

COPY db.py main.py test_db.py pytest.ini allurerc.mjs ./

CMD ["python", "main.py"]
