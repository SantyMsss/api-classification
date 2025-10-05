#!/bin/bash

echo "=========================================="
echo "   Probando API en Docker"
echo "=========================================="
echo

echo "🔍 Verificando que Docker esté ejecutándose..."
if ! command -v docker &> /dev/null; then
    echo "❌ Docker no está instalado o no está en el PATH"
    echo "   Instale Docker desde: https://www.docker.com/get-started"
    exit 1
fi

if ! docker info &> /dev/null; then
    echo "❌ Docker no está ejecutándose"
    echo "   Inicie Docker Desktop o el servicio Docker"
    exit 1
fi

echo "✅ Docker está disponible"
echo

echo "🔨 Construyendo imagen de la API..."
docker build -t api-clasificador-imagenes:latest .
if [ $? -ne 0 ]; then
    echo "❌ Error construyendo la imagen"
    exit 1
fi

echo "✅ Imagen construida exitosamente!"
echo

echo "🚀 Iniciando contenedor en segundo plano..."
docker run -d -p 8000:8000 --name api-clasificador-test api-clasificador-imagenes:latest
if [ $? -ne 0 ]; then
    echo "❌ Error iniciando el contenedor"
    exit 1
fi

echo "✅ Contenedor iniciado!"
echo

echo "⏳ Esperando que la API esté lista... (10 segundos)"
sleep 10

echo "🧪 Probando endpoints de la API..."
echo

echo "📋 1. Probando endpoint principal:"
curl -s http://localhost:8000/ | grep -o '"message":"[^"]*"'
echo

echo "📋 2. Probando health check:"
curl -s http://localhost:8000/health | grep -o '"status":"[^"]*"'
echo

echo "📋 3. Probando información del modelo:"
curl -s http://localhost:8000/model/info | grep -o '"model_trained":[^,]*'
echo

echo "🧹 Deteniendo y limpiando contenedor de prueba..."
docker stop api-clasificador-test > /dev/null 2>&1
docker rm api-clasificador-test > /dev/null 2>&1

echo "✅ Pruebas completadas!"
echo
echo "📖 Para usar la API:"
echo "   1. Ejecutar: ./run-docker.sh"
echo "   2. Abrir: http://localhost:8000/docs"
echo "   3. Subir ZIP con imágenes para entrenar modelo"
echo