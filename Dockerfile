FROM python:3.12-slim

WORKDIR /app

# Variables de entorno por dault
ENV ENVIRONMENT=development
ENV PORT=8080
ENV HOST=0.0.0.0

COPY requirements.txt .
# Instalamos las dependencias sin guardar la caché local para mantener la imagen liviana
RUN pip install --no-cache-dir -r requirements.txt

COPY ./app ./app
COPY alembic.ini .
COPY ./alembic ./alembic

EXPOSE $PORT

CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host $HOST --port $PORT"]