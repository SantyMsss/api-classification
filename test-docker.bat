@echo off
echo ==========================================
echo    Probando API en Docker
echo ==========================================
echo.

echo 🔍 Verificando que Docker esté ejecutándose...
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker no está instalado o no está ejecutándose
    echo    Instale Docker Desktop desde: https://www.docker.com/products/docker-desktop
    pause
    exit /b 1
)

echo ✅ Docker está disponible
echo.

echo 🔨 Construyendo imagen de la API...
docker build -t api-clasificador-imagenes:latest .
if errorlevel 1 (
    echo ❌ Error construyendo la imagen
    pause
    exit /b 1
)

echo ✅ Imagen construida exitosamente!
echo.

echo 🚀 Iniciando contenedor en segundo plano...
docker run -d -p 8000:8000 --name api-clasificador-test api-clasificador-imagenes:latest
if errorlevel 1 (
    echo ❌ Error iniciando el contenedor
    pause
    exit /b 1
)

echo ✅ Contenedor iniciado!
echo.

echo ⏳ Esperando que la API esté lista... (10 segundos)
timeout /t 10 /nobreak >nul

echo 🧪 Probando endpoints de la API...
echo.

echo 📋 1. Probando endpoint principal:
curl -s http://localhost:8000/ | findstr "message"
echo.

echo 📋 2. Probando health check:
curl -s http://localhost:8000/health | findstr "status"
echo.

echo 📋 3. Probando información del modelo:
curl -s http://localhost:8000/model/info | findstr "model_trained"
echo.

echo 🧹 Deteniendo y limpiando contenedor de prueba...
docker stop api-clasificador-test >nul 2>&1
docker rm api-clasificador-test >nul 2>&1

echo ✅ Pruebas completadas!
echo.
echo 📖 Para usar la API:
echo    1. Ejecutar: run-docker.bat
echo    2. Abrir: http://localhost:8000/docs
echo    3. Subir ZIP con imágenes para entrenar modelo
echo.
pause