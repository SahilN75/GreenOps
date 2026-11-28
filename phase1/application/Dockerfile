FROM python:3.12-slim

WORKDIR /app

COPY phase1/application/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir --disable-pip-version-check -r requirements.txt

COPY phase1/application/app ./app
COPY phase2 ./phase2

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
