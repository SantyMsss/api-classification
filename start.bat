@echo off
echo ========================================
echo  API Clasificador de Imagenes - Inicio
echo ========================================
echo.

echo 1. Verificando Python...
python --version
if errorlevel 1 (
    echo ERROR: Python no esta instalado o no esta en el PATH
    pause
    exit /b 1
)

echo.
echo 2. Instalando dependencias...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: No se pudieron instalar las dependencias
    pause
    exit /b 1
)

echo.
echo 3. Iniciando la API...
echo La API se ejecutara en: http://localhost:8000
echo Documentacion interactiva: http://localhost:8000/docs
echo.
echo Presione Ctrl+C para detener la API
echo.

python app.py