#!/bin/bash

echo "=========================================="
echo "   Ejecutando API en Docker"
echo "=========================================="
echo

echo "🚀 Iniciando contenedor de la API..."
echo "📍 La API estará disponible en: http://localhost:8000"
echo "📖 Documentación interactiva: http://localhost:8000/docs"
echo
echo "⚠️  Presione Ctrl+C para detener el contenedor"
echo

docker run --rm -p 8000:8000 --name api-clasificador-container api-clasificador-imagenes:latest