# 🐳 Guía Docker - API Clasificador de Imágenes

## Prerrequisitos

1. **Docker Desktop** instalado y ejecutándose
   - Windows/Mac: [Docker Desktop](https://www.docker.com/products/docker-desktop)
   - Linux: [Docker Engine](https://docs.docker.com/engine/install/)

2. **Git** (opcional, para clonar el repositorio)

## 🚀 Inicio Rápido

### Opción 1: Scripts Automatizados (Recomendado)

#### Windows:
```bash
# Construir y probar la imagen
test-docker.bat

# O ejecutar paso a paso:
build-docker.bat  # Construir imagen
run-docker.bat    # Ejecutar contenedor
```

#### Linux/Mac:
```bash
# Dar permisos de ejecución
chmod +x *.sh

# Construir y probar la imagen
./test-docker.sh

# O ejecutar paso a paso:
./build-docker.sh  # Construir imagen
./run-docker.sh    # Ejecutar contenedor
```

### Opción 2: Comandos Docker Manuales

#### 1. Construir la imagen
```bash
docker build -t api-clasificador-imagenes:latest .
```

#### 2. Ejecutar el contenedor
```bash
docker run -d -p 8000:8000 --name api-clasificador api-clasificador-imagenes:latest
```

#### 3. Verificar que esté funcionando
```bash
# Comprobar que el contenedor está corriendo
docker ps

# Probar la API
curl http://localhost:8000/health
```

### Opción 3: Docker Compose (Avanzado)

```bash
# Iniciar todos los servicios
docker-compose up -d

# Ver logs
docker-compose logs -f

# Detener servicios
docker-compose down
```

## 📋 Comandos Útiles

### Gestión de Contenedores
```bash
# Ver contenedores ejecutándose
docker ps

# Ver todos los contenedores
docker ps -a

# Detener contenedor
docker stop api-clasificador

# Eliminar contenedor
docker rm api-clasificador

# Ver logs del contenedor
docker logs api-clasificador

# Acceder al contenedor (shell)
docker exec -it api-clasificador bash
```

### Gestión de Imágenes
```bash
# Ver imágenes disponibles
docker images

# Eliminar imagen
docker rmi api-clasificador-imagenes:latest

# Limpiar imágenes no utilizadas
docker image prune
```

### Gestión de Volúmenes (Para modelos persistentes)
```bash
# Crear volumen para modelos
docker volume create models_data

# Ejecutar con volumen persistente
docker run -d -p 8000:8000 \
  -v models_data:/app/models \
  --name api-clasificador \
  api-clasificador-imagenes:latest
```

## 🔧 Configuración Avanzada

### Variables de Entorno
```bash
# Ejecutar con configuraciones personalizadas
docker run -d -p 8000:8000 \
  -e PYTHONUNBUFFERED=1 \
  -e LOG_LEVEL=debug \
  --name api-clasificador \
  api-clasificador-imagenes:latest
```

### Montar Carpetas Locales
```bash
# Montar carpeta local para modelos
docker run -d -p 8000:8000 \
  -v $(pwd)/models:/app/models \
  -v $(pwd)/data:/app/data \
  --name api-clasificador \
  api-clasificador-imagenes:latest
```

### Usar Puerto Diferente
```bash
# Ejecutar en puerto 9000
docker run -d -p 9000:8000 --name api-clasificador api-clasificador-imagenes:latest
# Acceder en: http://localhost:9000
```

## 🧪 Pruebas y Debugging

### Verificar Estado de la API
```bash
# Health check
curl http://localhost:8000/health

# Información del endpoint principal
curl http://localhost:8000/

# Estado del modelo
curl http://localhost:8000/model/info
```

### Debugging
```bash
# Ver logs en tiempo real
docker logs -f api-clasificador

# Acceder al contenedor para debugging
docker exec -it api-clasificador bash

# Verificar archivos dentro del contenedor
docker exec api-clasificador ls -la /app/

# Verificar procesos dentro del contenedor
docker exec api-clasificador ps aux
```

## 📊 Uso de la API en Docker

### 1. Acceder a la Documentación
Una vez que el contenedor esté ejecutándose:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 2. Entrenar un Modelo
```bash
# Usando curl para subir un ZIP con imágenes
curl -X POST "http://localhost:8000/train/zip" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@imagenes_entrenamiento.zip"
```

### 3. Clasificar Imágenes
```bash
# Clasificar una imagen individual
curl -X POST "http://localhost:8000/classify/image" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@imagen_prueba.jpg"
```

### 4. Guardar Modelo Entrenado
```bash
# Guardar modelo para uso posterior
curl -X POST "http://localhost:8000/model/save?filename=mi_modelo.pkl"
```

## 🔄 Flujo de Trabajo Completo

1. **Preparar imágenes**: Crear ZIP con imágenes nombradas apropiadamente
2. **Iniciar container**: `docker run -p 8000:8000 api-clasificador-imagenes:latest`
3. **Entrenar modelo**: Subir ZIP via `/train/zip` endpoint
4. **Clasificar imágenes**: Usar `/classify/image` para nuevas imágenes
5. **Guardar modelo**: Usar `/model/save` para persistir el modelo

## ⚠️ Solución de Problemas

### Error: "Puerto ya en uso"
```bash
# Encontrar qué está usando el puerto
netstat -ano | findstr :8000  # Windows
lsof -i :8000                # Linux/Mac

# Usar puerto diferente
docker run -p 8001:8000 api-clasificador-imagenes:latest
```

### Error: "No se puede conectar a Docker"
```bash
# Verificar que Docker esté ejecutándose
docker version

# En Windows, asegurar que Docker Desktop esté iniciado
# En Linux, verificar el servicio
sudo systemctl status docker
```

### Error: "Imagen no encontrada"
```bash
# Verificar que la imagen esté construida
docker images | grep api-clasificador

# Si no existe, construir nuevamente
docker build -t api-clasificador-imagenes:latest .
```

### Contenedor se detiene inmediatamente
```bash
# Ver logs para diagnosticar
docker logs api-clasificador

# Ejecutar en modo interactivo para debugging
docker run -it api-clasificador-imagenes:latest bash
```

## 🏭 Despliegue en Producción

### Con Docker Compose
```yaml
# Crear stack completo con nginx
version: '3.8'
services:
  api:
    build: .
    restart: always
    environment:
      - WORKERS=4
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
```

### Variables de Entorno para Producción
```bash
# Configuración optimizada para producción
docker run -d \
  -p 8000:8000 \
  -e WORKERS=4 \
  -e LOG_LEVEL=info \
  -e MAX_REQUESTS=1000 \
  --restart=unless-stopped \
  --name api-prod \
  api-clasificador-imagenes:latest
```

## 📱 Herramientas Recomendadas

- **Portainer**: Interfaz gráfica para gestionar Docker
- **Docker Desktop**: Herramienta oficial con GUI
- **Postman**: Para probar los endpoints de la API
- **curl**: Herramienta de línea de comandos para HTTP

---

¡Tu API está ahora completamente dockerizada y lista para usar! 🎉