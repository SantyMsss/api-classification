# Usa Python 3.10 basado en Debian Bullseye (estable)
FROM python:3.10-slim-bullseye

# Información del mantenedor
LABEL maintainer="API Clasificador de Imágenes"
LABEL description="API REST para entrenar y clasificar imágenes con Machine Learning"

# Establecer directorio de trabajo
WORKDIR /app

# Variables de entorno
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV DEBIAN_FRONTEND=noninteractive

# Copiar requirements primero (aprovechar cache de Docker)
COPY requirements.txt ./

# Forzar uso de HTTPS en los repositorios de Debian y luego instalar dependencias del sistema
RUN sed -i 's|http://deb.debian.org|https://deb.debian.org|g' /etc/apt/sources.list \
    && sed -i 's|http://security.debian.org|https://security.debian.org|g' /etc/apt/sources.list \
    && apt-get update && apt-get install -y --no-install-recommends \
       # Dependencias para OpenCV
       libgl1-mesa-glx \
       libglib2.0-0 \
       libsm6 \
       libxext6 \
       libxrender-dev \
       libgomp1 \
       libgtk-3-0 \
       libavcodec-dev \
       libavformat-dev \
       libswscale-dev \
       libv4l-dev \
       libxvidcore-dev \
       libx264-dev \
       # Dependencias para procesamiento de imágenes
       libjpeg-dev \
       libpng-dev \
       libtiff-dev \
       # Dependencias para ciencia de datos
       libatlas-base-dev \
       liblapack-dev \
       libblas-dev \
       gfortran \
       # Herramientas del sistema
       python3-dev \
       gcc \
       g++ \
       # Dependencias para archivos ZIP
       unzip \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Instalar dependencias de Python
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Copiar el resto del código
COPY . .

# Crear directorio para modelos guardados
RUN mkdir -p /app/models

# Crear usuario no-root para seguridad
RUN useradd --create-home --shell /bin/bash appuser \
    && chown -R appuser:appuser /app
USER appuser

# Exponer puerto 8000 (estándar FastAPI)
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health', timeout=10)"

# Comando de inicio con configuración optimizada para producción
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1", "--log-level", "info"]