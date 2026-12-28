FROM python:3.15-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 DATA_DIR=/data

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN useradd --system loja && install -d -o loja /data
USER loja
VOLUME /data

EXPOSE 8000
CMD ["sh", "-c", "python manage.py preparar_demonstracao && exec python manage.py runserver --noreload 0.0.0.0:8000"]
