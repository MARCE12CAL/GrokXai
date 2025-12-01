FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Crear SOLO las carpetas necesarias y eliminar cualquier archivo/directorio problemático
RUN mkdir -p uploads outputs temp && \
    rm -rf current_prompt.txt config.json 2>/dev/null || true

EXPOSE 5001

CMD ["python", "app.py"]