#!/bin/bash

echo "========================================"
echo " API Clasificador de Imágenes - Inicio"
echo "========================================"
echo

echo "1. Verificando Python..."
python3 --version
if [ $? -ne 0 ]; then
    echo "ERROR: Python3 no está instalado o no está en el PATH"
    exit 1
fi

echo
echo "2. Instalando dependencias..."
pip3 install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: No se pudieron instalar las dependencias"
    exit 1
fi

echo
echo "3. Iniciando la API..."
echo "La API se ejecutará en: http://localhost:8000"
echo "Documentación interactiva: http://localhost:8000/docs"
echo
echo "Presione Ctrl+C para detener la API"
echo

python3 app.py