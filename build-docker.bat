@echo off
echo ==========================================
echo   Construyendo imagen Docker de la API
echo ==========================================
echo.

echo 🔨 Construyendo imagen...
docker build -t api-clasificador-imagenes:latest .

if errorlevel 1 (
    echo ❌ Error construyendo la imagen
    pause
    exit /b 1
)

echo ✅ Imagen construida exitosamente!
echo.
echo 📋 Imagen disponible como: api-clasificador-imagenes:latest
echo.
echo Para ejecutar la imagen:
echo   docker run -p 8000:8000 api-clasificador-imagenes:latest
echo.
echo Para ver todas las imágenes:
echo   docker images
echo.
pause