FROM python:3.11-slim

# Evitar preguntas interactivas de apt
ENV DEBIAN_FRONTEND=noninteractive

# Instalar Chromium, Chromedriver y dependencias
RUN apt-get update && apt-get install -y \
    chromium \
    chromium-driver \
    fonts-liberation \
    libglib2.0-0 \
    libnss3 \
    libgconf-2-4 \
    libxi6 \
    libxcursor1 \
    libxss1 \
    libxcomposite1 \
    libasound2 \
    libatk1.0-0 \
    libxrandr2 \
    libgtk-3-0 \
    libxdamage1 \
    libgbm1 \
 && rm -rf /var/lib/apt/lists/*

# Carpeta de trabajo
WORKDIR /app

# Copiar el script al contenedor
COPY get_tokens.py /app/get_tokens.py

# Instalar librerías de Python
RUN pip install --no-cache-dir selenium google-cloud-storage

# Variables de entorno por defecto (puedes sobreescribirlas al ejecutar)
ENV EXPORTCOMMENTS_EMAIL="contact@deepfeel-labs.com"
ENV EXPORTCOMMENTS_PASSWORD="734323dasdgdfgas##432"
# Si no quieres subir a GCS, deja esto vacío
ENV CREDENTIALS_BUCKET_NAME=""

# Comando por defecto: ejecutar el script
CMD ["python", "get_tokens.py"]
