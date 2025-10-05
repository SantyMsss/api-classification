# API Clasificador de Imágenes con Machine Learning

Una API REST moderna desarrollada con FastAPI que permite entrenar modelos de Machine Learning para clasificar imágenes automáticamente.

## 🚀 Características Principales

- **Entrenamiento automático**: Sube un ZIP con imágenes y el sistema detecta automáticamente las categorías
- **Detección inteligente de categorías**: Reconoce categorías por nombres de archivo (gato, perro, auto, etc.)
- **Clasificación en tiempo real**: Clasifica nuevas imágenes usando el modelo entrenado
- **Múltiples formatos**: Soporta clasificación de imágenes individuales, múltiples o base64
- **Gestión de modelos**: Guarda y carga modelos entrenados

## 📦 Instalación

1. **Clonar/Descargar el proyecto**
2. **Instalar dependencias**:
```bash
pip install -r requirements.txt
```

3. **Ejecutar la API**:
```bash
python app.py
```
O usando uvicorn directamente:
```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

## 🔧 Endpoints Disponibles

### 1. **POST /train/zip** - Entrenar Modelo
Entrena un modelo desde un archivo ZIP con imágenes.

**Parámetros**:
- `file`: Archivo ZIP con imágenes
- `test_size`: Proporción de datos para prueba (opcional, default: 0.2)

**Ejemplo de estructura del ZIP**:
```
imagenes.zip
├── gato1.jpg
├── gato2.png
├── perro1.jpg
├── perro2.jpeg
├── auto1.png
├── auto2.jpg
```

**Respuesta**:
```json
{
  "message": "Modelo entrenado exitosamente",
  "training_info": {
    "total_images": 6,
    "categories": ["gato", "perro", "auto"],
    "accuracy": 0.95,
    "category_counts": {
      "gato": 2,
      "perro": 2,
      "auto": 2
    }
  },
  "model_ready": true
}
```

### 2. **POST /classify/image** - Clasificar Imagen Individual
Clasifica una imagen individual.

**Parámetros**:
- `file`: Archivo de imagen (JPG, PNG, etc.)

**Respuesta**:
```json
{
  "filename": "mi_imagen.jpg",
  "classification": {
    "prediction": "gato",
    "confidence": 0.89,
    "probabilities": {
      "gato": 0.89,
      "perro": 0.08,
      "auto": 0.03
    }
  },
  "model_categories": ["gato", "perro", "auto"]
}
```

### 3. **POST /classify/zip** - Clasificar Múltiples Imágenes
Clasifica todas las imágenes de un ZIP.

**Parámetros**:
- `file`: Archivo ZIP con imágenes

**Respuesta**:
```json
{
  "total_images": 3,
  "classifications": {
    "imagen1.jpg": {
      "prediction": "gato",
      "confidence": 0.92,
      "probabilities": {...}
    },
    "imagen2.png": {
      "prediction": "perro",
      "confidence": 0.87,
      "probabilities": {...}
    }
  },
  "model_categories": ["gato", "perro", "auto"]
}
```

### 4. **POST /classify/base64** - Clasificar Imagen Base64
Clasifica una imagen enviada en formato base64.

**Body**:
```json
{
  "image": "iVBORw0KGgoAAAANSUhEUgAA...",
  "filename": "mi_imagen.jpg"
}
```

### 5. **GET /model/info** - Información del Modelo
Obtiene información detallada del modelo actual.

**Respuesta**:
```json
{
  "model_trained": true,
  "categories": ["gato", "perro", "auto"],
  "num_categories": 3,
  "image_size": [100, 100],
  "training_info": {...},
  "model_type": "LogisticRegression"
}
```

### 6. **POST /model/save** - Guardar Modelo
Guarda el modelo entrenado en un archivo.

**Parámetros**:
- `filename`: Nombre del archivo (opcional, default: "trained_model.pkl")

### 7. **POST /model/load** - Cargar Modelo
Carga un modelo previamente guardado.

**Parámetros**:
- `filename`: Nombre del archivo a cargar

## 🏷️ Detección Automática de Categorías

El sistema puede detectar automáticamente categorías basándose en los nombres de archivo:

### Palabras Clave Reconocidas:
- **Animales**: gato, cat, perro, dog, animal
- **Vehículos**: auto, car, vehicle, coche
- **Naturaleza**: bosque, forest, desierto, desert, tree
- **Objetos**: casa, house, mango, fruit
- **Personas**: person, people, human, man, woman

### Patrones de Nombres:
- `categoria_numero.jpg` → detecta "categoria"
- `tipo-001.png` → detecta "tipo"
- `animal_1.jpeg` → detecta "animal"

## 📊 Ejemplo de Uso Completo

### 1. Preparar Imágenes
Crear un ZIP con imágenes nombradas apropiadamente:
```
mis_fotos.zip
├── gato_siames.jpg
├── gato_persa.png
├── perro_golden.jpg
├── perro_bulldog.jpeg
├── auto_toyota.png
├── auto_honda.jpg
```

### 2. Entrenar Modelo
```bash
curl -X POST "http://localhost:8000/train/zip" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@mis_fotos.zip"
```

### 3. Clasificar Nueva Imagen
```bash
curl -X POST "http://localhost:8000/classify/image" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@nueva_imagen.jpg"
```

### 4. Guardar Modelo para Reutilizar
```bash
curl -X POST "http://localhost:8000/model/save?filename=mi_modelo.pkl"
```

## 🔍 Interfaz Web

La API incluye documentación interactiva automática:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## ⚠️ Consideraciones Importantes

1. **Mínimo 2 categorías**: Necesitas al menos 2 categorías diferentes para entrenar
2. **Nombres descriptivos**: Usa nombres de archivo que describan el contenido
3. **Calidad de imágenes**: Mejores imágenes = mejor precisión
4. **Cantidad equilibrada**: Trata de tener similar cantidad de imágenes por categoría

## 🐛 Solución de Problemas

### Error: "Se necesitan al menos 2 categorías"
- Verifica que tus imágenes tengan nombres que permitan detectar diferentes categorías
- Renombra archivos usando palabras clave reconocidas

### Error: "Modelo no entrenado"
- Entrena un modelo primero usando `/train/zip`
- O carga un modelo existente con `/model/load`

### Baja precisión del modelo
- Aumenta la cantidad de imágenes por categoría
- Mejora la calidad de las imágenes
- Verifica que las categorías sean claramente diferentes

## 🚀 Despliegue

Para producción, considera usar:
- Gunicorn con múltiples workers
- Nginx como proxy reverso
- Variables de entorno para configuración
- Docker para containerización

## 📝 Licencia

Este proyecto está bajo la licencia MIT.