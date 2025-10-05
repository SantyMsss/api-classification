from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.responses import JSONResponse
import os
import zipfile
import cv2
import numpy as np
import tempfile
import shutil
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import joblib
import warnings
import base64
import io
from PIL import Image
from typing import List, Optional, Dict, Any
from datetime import datetime
warnings.filterwarnings('ignore')

app = FastAPI(
    title="API Clasificador de Imágenes", 
    description="API para entrenar y clasificar imágenes usando Machine Learning"
)

class ImageClassifier:
    """Clasificador de imágenes adaptado para API"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.classes = None
        self.image_size = (100, 100)  # Tamaño estándar para las imágenes
        self.label_mapping = {}  # Mapeo de etiquetas
        self.reverse_label_mapping = {}  # Mapeo inverso para predicciones
        self.training_info = {}  # Información del entrenamiento
        
    def extract_zip_to_temp(self, zip_file_content: bytes) -> str:
        """Extrae imágenes desde contenido de archivo zip a carpeta temporal"""
        temp_dir = tempfile.mkdtemp(prefix="img_classifier_")
        
        try:
            # Crear archivo temporal para el ZIP
            with tempfile.NamedTemporaryFile(delete=False, suffix='.zip') as temp_zip:
                temp_zip.write(zip_file_content)
                temp_zip_path = temp_zip.name
            
            # Extraer el ZIP
            with zipfile.ZipFile(temp_zip_path, 'r') as zip_ref:
                for file_info in zip_ref.infolist():
                    if not file_info.is_dir() and file_info.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.tiff')):
                        filename = os.path.basename(file_info.filename)
                        if filename:
                            source = zip_ref.open(file_info)
                            target_path = os.path.join(temp_dir, filename)
                            with open(target_path, 'wb') as target_file:
                                target_file.write(source.read())
                            source.close()
            
            # Limpiar archivo ZIP temporal
            os.unlink(temp_zip_path)
            return temp_dir
            
        except Exception as e:
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
            raise Exception(f"Error al extraer ZIP: {str(e)}")
    
    def detect_categories_from_filenames(self, folder_path: str) -> Dict[str, str]:
        """Detecta automáticamente categorías basándose en los nombres de archivo"""
        category_keywords = {
            'gato': ['cat', 'gato', 'feline', 'kitty'],
            'perro': ['dog', 'perro', 'canine', 'puppy'],
            'bosque': ['forest', 'bosque', 'tree', 'wood'],
            'desierto': ['desert', 'desierto', 'sand', 'arid'],
            'mango': ['mango', 'fruit', 'tropical'],
            'auto': ['car', 'auto', 'vehicle', 'coche'],
            'casa': ['house', 'casa', 'home', 'building'],
            'persona': ['person', 'people', 'human', 'man', 'woman'],
            'naturaleza': ['nature', 'natural', 'landscape', 'scenery'],
            'animal': ['animal', 'wildlife', 'beast'],
        }
        
        detected_categories = {}
        
        for filename in os.listdir(folder_path):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.tiff')):
                name_lower = filename.lower()
                name_without_ext = os.path.splitext(name_lower)[0]
                
                # Buscar palabras clave
                found_category = None
                for category, keywords in category_keywords.items():
                    for keyword in keywords:
                        if keyword in name_lower:
                            found_category = category
                            break
                    if found_category:
                        break
                
                # Si no se encuentra categoría por palabra clave, usar patrones
                if not found_category:
                    for separator in ['_', '-', ' ']:
                        if separator in name_without_ext:
                            potential_category = name_without_ext.split(separator)[0]
                            if len(potential_category) > 1 and not potential_category.isdigit():
                                found_category = potential_category
                                break
                
                # Si aún no hay categoría, usar el nombre sin números
                if not found_category:
                    import re
                    found_category = re.sub(r'\d+$', '', name_without_ext).strip()
                    if not found_category or len(found_category) < 2:
                        found_category = 'categoria_desconocida'
                
                detected_categories[filename] = found_category
        
        return detected_categories
    
    def load_images_with_labels(self, folder_path: str) -> tuple:
        """Carga imágenes y asigna etiquetas automáticamente"""
        images = []
        labels = []
        
        detected_categories = self.detect_categories_from_filenames(folder_path)
        
        # Verificar que tenemos al menos 2 categorías
        unique_categories = set(detected_categories.values())
        if len(unique_categories) < 2:
            raise ValueError("Se necesitan al menos 2 categorías para entrenar. Solo se detectó 1 categoría.")
        
        # Cargar imágenes
        loaded_count = 0
        for filename, category in detected_categories.items():
            img_path = os.path.join(folder_path, filename)
            try:
                img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
                if img is not None:
                    img_resized = cv2.resize(img, self.image_size)
                    images.append(img_resized)
                    labels.append(category)
                    loaded_count += 1
            except Exception as e:
                print(f"Error al cargar {img_path}: {e}")
        
        return images, labels, detected_categories
    
    def preprocess_images(self, images):
        """Preprocesa las imágenes para el modelo"""
        images_array = np.array(images)
        images_flat = images_array.reshape(images_array.shape[0], -1)
        return images_flat
    
    def train_from_zip(self, zip_content: bytes, test_size: float = 0.2) -> Dict[str, Any]:
        """Entrena el modelo desde contenido ZIP"""
        temp_folder = None
        try:
            # Extraer imágenes
            temp_folder = self.extract_zip_to_temp(zip_content)
            
            # Cargar imágenes y etiquetas
            images, labels, detected_categories = self.load_images_with_labels(temp_folder)
            
            if len(images) == 0:
                raise ValueError("No se encontraron imágenes válidas en el ZIP")
            
            # Información del entrenamiento
            training_info = {
                "total_images": len(images),
                "categories": list(set(labels)),
                "category_counts": {cat: labels.count(cat) for cat in set(labels)},
                "detected_files": detected_categories,
                "training_date": datetime.now().isoformat()
            }
            
            # Preprocesar imágenes
            X = self.preprocess_images(images)
            y = np.array(labels)
            
            # Guardar las clases y crear mapeo
            self.classes = np.unique(y)
            self.label_mapping = {cls: idx for idx, cls in enumerate(self.classes)}
            self.reverse_label_mapping = {idx: cls for idx, cls in enumerate(self.classes)}
            
            # Dividir datos
            unique_classes = len(set(labels))
            min_samples_per_class = min([list(labels).count(cls) for cls in set(labels)])
            
            if len(images) < 20 or min_samples_per_class < 3:
                # Dataset pequeño
                X_train_scaled = self.scaler.fit_transform(X)
                X_test_scaled = X_train_scaled
                y_train = y
                y_test = y
                training_info["split_type"] = "no_split_small_dataset"
            else:
                # Dataset normal
                max_test_size = min(test_size, (len(images) - unique_classes) / len(images))
                actual_test_size = max(0.1, max_test_size)
                
                X_train, X_test, y_train, y_test = train_test_split(
                    X, y, test_size=actual_test_size, random_state=42,
                    stratify=y if min_samples_per_class >= 2 else None
                )
                
                X_train_scaled = self.scaler.fit_transform(X_train)
                X_test_scaled = self.scaler.transform(X_test)
                training_info["split_type"] = "train_test_split"
                training_info["test_size"] = actual_test_size
            
            # Entrenar modelo
            self.model = LogisticRegression(
                max_iter=1000,
                random_state=42,
                multi_class='multinomial',
                solver='lbfgs'
            )
            
            self.model.fit(X_train_scaled, y_train)
            
            # Evaluar modelo
            y_pred = self.model.predict(X_test_scaled)
            accuracy = accuracy_score(y_test, y_pred)
            
            training_info.update({
                "accuracy": float(accuracy),
                "classification_report": classification_report(y_test, y_pred, output_dict=True),
                "confusion_matrix": confusion_matrix(y_test, y_pred).tolist()
            })
            
            self.training_info = training_info
            return training_info
            
        finally:
            # Limpiar carpeta temporal
            if temp_folder and os.path.exists(temp_folder):
                shutil.rmtree(temp_folder)
    
    def predict_single_image(self, image_content: bytes) -> Dict[str, Any]:
        """Predice la clase de una imagen desde bytes"""
        if self.model is None:
            raise ValueError("El modelo no ha sido entrenado")
        
        try:
            # Cargar imagen desde bytes
            image = Image.open(io.BytesIO(image_content))
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Convertir a numpy array y luego a escala de grises
            img_array = np.array(image)
            img_gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            img_resized = cv2.resize(img_gray, self.image_size)
            img_flat = img_resized.reshape(1, -1)
            img_scaled = self.scaler.transform(img_flat)
            
            # Predecir
            prediction = self.model.predict(img_scaled)[0]
            probabilities = self.model.predict_proba(img_scaled)[0]
            
            # Crear resultado
            result = {
                "prediction": prediction,
                "confidence": float(max(probabilities)),
                "probabilities": {
                    class_name: float(prob) 
                    for class_name, prob in zip(self.classes, probabilities)
                }
            }
            
            return result
            
        except Exception as e:
            raise Exception(f"Error al predecir imagen: {str(e)}")
    
    def save_model(self, model_path: str) -> bool:
        """Guarda el modelo entrenado"""
        if self.model is None:
            return False
        
        try:
            joblib.dump({
                'model': self.model,
                'scaler': self.scaler,
                'classes': self.classes,
                'image_size': self.image_size,
                'label_mapping': self.label_mapping,
                'reverse_label_mapping': self.reverse_label_mapping,
                'training_info': self.training_info
            }, model_path)
            return True
        except Exception:
            return False
    
    def load_model(self, model_path: str) -> bool:
        """Carga un modelo previamente guardado"""
        try:
            loaded_data = joblib.load(model_path)
            self.model = loaded_data['model']
            self.scaler = loaded_data['scaler']
            self.classes = loaded_data['classes']
            self.image_size = loaded_data['image_size']
            self.label_mapping = loaded_data.get('label_mapping', {})
            self.reverse_label_mapping = loaded_data.get('reverse_label_mapping', {})
            self.training_info = loaded_data.get('training_info', {})
            return True
        except Exception:
            return False

# Instancia global del clasificador
classifier = ImageClassifier()

# Endpoints de la API

@app.get("/")
async def root():
    """Endpoint principal con información de la API"""
    return {
        "message": "API Clasificador de Imágenes con Machine Learning",
        "version": "2.0",
        "model_trained": classifier.model is not None,
        "endpoints": [
            "POST /train/zip - Entrenar modelo desde archivo ZIP",
            "POST /classify/image - Clasificar imagen individual",
            "POST /classify/zip - Clasificar múltiples imágenes desde ZIP",
            "GET /model/info - Información del modelo actual",
            "POST /model/save - Guardar modelo entrenado",
            "POST /model/load - Cargar modelo guardado",
            "GET /model/categories - Obtener categorías del modelo"
        ]
    }

@app.post("/train/zip")
async def train_model_from_zip(
    file: UploadFile = File(...),
    test_size: float = 0.2
):
    """
    Entrena un modelo de clasificación desde un archivo ZIP con imágenes.
    
    El ZIP debe contener imágenes con nombres que permitan detectar categorías:
    - gato1.jpg, perro2.png, auto3.jpg, etc.
    - O usar palabras clave: cat, dog, forest, desert, etc.
    """
    try:
        # Validar archivo ZIP
        if not file.filename.lower().endswith('.zip'):
            raise HTTPException(status_code=400, detail="El archivo debe ser un ZIP")
        
        # Validar test_size
        if not 0.1 <= test_size <= 0.5:
            raise HTTPException(status_code=400, detail="test_size debe estar entre 0.1 y 0.5")
        
        # Leer contenido del ZIP
        zip_content = await file.read()
        
        # Entrenar modelo
        training_info = classifier.train_from_zip(zip_content, test_size)
        
        return {
            "message": "Modelo entrenado exitosamente",
            "training_info": training_info,
            "model_ready": True
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error durante entrenamiento: {str(e)}")

@app.post("/classify/image")
async def classify_single_image(file: UploadFile = File(...)):
    """
    Clasifica una imagen individual usando el modelo entrenado.
    """
    try:
        # Verificar que el modelo esté entrenado
        if classifier.model is None:
            raise HTTPException(
                status_code=400, 
                detail="Modelo no entrenado. Use /train/zip primero para entrenar un modelo."
            )
        
        # Validar que sea una imagen
        if not file.content_type or not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="El archivo debe ser una imagen")
        
        # Leer imagen
        image_content = await file.read()
        
        # Clasificar
        result = classifier.predict_single_image(image_content)
        
        return {
            "filename": file.filename,
            "classification": result,
            "model_categories": list(classifier.classes)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clasificando imagen: {str(e)}")

@app.post("/classify/zip")
async def classify_images_from_zip(file: UploadFile = File(...)):
    """
    Clasifica múltiples imágenes desde un archivo ZIP.
    """
    try:
        # Verificar modelo
        if classifier.model is None:
            raise HTTPException(
                status_code=400,
                detail="Modelo no entrenado. Use /train/zip primero."
            )
        
        # Validar ZIP
        if not file.filename.lower().endswith('.zip'):
            raise HTTPException(status_code=400, detail="El archivo debe ser un ZIP")
        
        # Leer ZIP
        zip_content = await file.read()
        
        # Extraer y clasificar imágenes
        temp_folder = None
        try:
            temp_folder = classifier.extract_zip_to_temp(zip_content)
            results = {}
            
            for filename in os.listdir(temp_folder):
                if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.tiff')):
                    image_path = os.path.join(temp_folder, filename)
                    with open(image_path, 'rb') as img_file:
                        image_content = img_file.read()
                    
                    try:
                        prediction = classifier.predict_single_image(image_content)
                        results[filename] = prediction
                    except Exception as e:
                        results[filename] = {"error": str(e)}
            
            return {
                "total_images": len(results),
                "classifications": results,
                "model_categories": list(classifier.classes)
            }
            
        finally:
            if temp_folder and os.path.exists(temp_folder):
                shutil.rmtree(temp_folder)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clasificando ZIP: {str(e)}")

@app.get("/model/info")
async def get_model_info():
    """
    Obtiene información detallada del modelo actual.
    """
    if classifier.model is None:
        return {
            "model_trained": False,
            "message": "No hay modelo entrenado"
        }
    
    return {
        "model_trained": True,
        "categories": list(classifier.classes) if classifier.classes is not None else [],
        "num_categories": len(classifier.classes) if classifier.classes is not None else 0,
        "image_size": classifier.image_size,
        "training_info": classifier.training_info,
        "model_type": "LogisticRegression"
    }

@app.get("/model/categories")
async def get_model_categories():
    """
    Obtiene las categorías que puede clasificar el modelo.
    """
    if classifier.model is None:
        raise HTTPException(
            status_code=400,
            detail="No hay modelo entrenado"
        )
    
    return {
        "categories": list(classifier.classes),
        "num_categories": len(classifier.classes),
        "label_mapping": classifier.label_mapping
    }

@app.post("/model/save")
async def save_current_model(filename: str = "trained_model.pkl"):
    """
    Guarda el modelo actualmente entrenado en un archivo.
    """
    if classifier.model is None:
        raise HTTPException(
            status_code=400,
            detail="No hay modelo para guardar"
        )
    
    try:
        # Asegurar que el filename tenga extensión .pkl
        if not filename.endswith('.pkl'):
            filename += '.pkl'
        
        success = classifier.save_model(filename)
        
        if success:
            return {
                "message": "Modelo guardado exitosamente",
                "filename": filename,
                "file_exists": os.path.exists(filename)
            }
        else:
            raise HTTPException(status_code=500, detail="Error guardando modelo")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error guardando modelo: {str(e)}")

@app.post("/model/load")
async def load_saved_model(filename: str = "trained_model.pkl"):
    """
    Carga un modelo previamente guardado.
    """
    try:
        if not os.path.exists(filename):
            raise HTTPException(
                status_code=404,
                detail=f"Archivo {filename} no encontrado"
            )
        
        success = classifier.load_model(filename)
        
        if success:
            return {
                "message": "Modelo cargado exitosamente",
                "filename": filename,
                "categories": list(classifier.classes) if classifier.classes is not None else [],
                "training_info": classifier.training_info
            }
        else:
            raise HTTPException(status_code=500, detail="Error cargando modelo")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error cargando modelo: {str(e)}")

@app.post("/classify/base64")
async def classify_base64_image(data: dict):
    """
    Clasifica una imagen enviada en formato base64.
    
    Formato esperado: {"image": "base64_string", "filename": "opcional"}
    """
    try:
        if classifier.model is None:
            raise HTTPException(
                status_code=400,
                detail="Modelo no entrenado. Use /train/zip primero."
            )
        
        if "image" not in data:
            raise HTTPException(
                status_code=400,
                detail="Campo 'image' requerido con datos base64"
            )
        
        # Decodificar base64
        try:
            image_content = base64.b64decode(data["image"])
        except Exception:
            raise HTTPException(
                status_code=400,
                detail="Datos base64 inválidos"
            )
        
        # Clasificar
        result = classifier.predict_single_image(image_content)
        
        return {
            "filename": data.get("filename", "base64_image"),
            "classification": result,
            "model_categories": list(classifier.classes)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clasificando imagen base64: {str(e)}")

@app.get("/health")
async def health_check():
    """
    Endpoint de salud de la API.
    """
    return {
        "status": "healthy",
        "api_version": "2.0",
        "model_status": "trained" if classifier.model is not None else "not_trained",
        "available_endpoints": 9
    }

# Endpoint de compatibilidad con la versión anterior
@app.get("/hello/{name}")
async def say_hello(name: str):
    """Endpoint de saludo (compatibilidad)"""
    return {"message": f"Hello {name} from Image Classifier API v2.0"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
