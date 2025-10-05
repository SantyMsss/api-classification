"""
Ejemplo de uso de la API Clasificador de Imágenes
Este script muestra cómo usar la API paso a paso
"""
import requests
import base64
import os

API_BASE_URL = "http://localhost:8000"

def create_sample_base64_images():
    """
    Crea ejemplos de imágenes en base64 para pruebas
    (En caso de no tener archivos reales)
    """
    # Imagen base64 de ejemplo muy pequeña (1x1 pixel)
    sample_images = {
        "gato_ejemplo.png": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChAGA6xs6gwAAAABJRU5ErkJggg==",
        "perro_ejemplo.png": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    }
    return sample_images

def test_training_with_base64():
    """
    Ejemplo de cómo simular entrenamiento con imágenes base64
    NOTA: En uso real, use archivos ZIP con imágenes reales
    """
    print("📚 EJEMPLO: Simulando entrenamiento con imágenes base64")
    print("(En uso real, use un ZIP con imágenes reales)")
    
    # En un caso real, cargarías un ZIP con imágenes
    # Aquí solo mostramos cómo sería el endpoint
    print(f"POST {API_BASE_URL}/train/zip")
    print("Body: archivo ZIP con imágenes nombradas como:")
    print("  - gato1.jpg, gato2.png")
    print("  - perro1.jpg, perro2.jpeg")
    print("  - auto1.png, auto2.jpg")
    print()

def test_classification_base64():
    """
    Ejemplo de clasificación usando base64
    """
    print("🔍 EJEMPLO: Clasificación con imagen base64")
    
    # Verificar si hay modelo entrenado
    try:
        response = requests.get(f"{API_BASE_URL}/model/info")
        if response.status_code == 200:
            model_info = response.json()
            if not model_info.get("model_trained"):
                print("⚠️ No hay modelo entrenado. Entrene uno primero con /train/zip")
                return
        else:
            print("❌ No se pudo verificar el estado del modelo")
            return
    except Exception as e:
        print(f"❌ Error conectando con la API: {e}")
        return
    
    # Obtener imagen de ejemplo
    sample_images = create_sample_base64_images()
    
    for filename, base64_data in sample_images.items():
        try:
            print(f"\n🖼️ Clasificando: {filename}")
            
            # Enviar imagen para clasificación
            payload = {
                "image": base64_data,
                "filename": filename
            }
            
            response = requests.post(
                f"{API_BASE_URL}/classify/base64",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                result = response.json()
                classification = result.get("classification", {})
                
                print(f"✅ Resultado:")
                print(f"   Predicción: {classification.get('prediction', 'N/A')}")
                print(f"   Confianza: {classification.get('confidence', 0):.2%}")
                print(f"   Probabilidades:")
                for cat, prob in classification.get('probabilities', {}).items():
                    print(f"     {cat}: {prob:.2%}")
                    
            else:
                print(f"❌ Error: {response.status_code}")
                print(f"   Detalle: {response.text}")
                
        except Exception as e:
            print(f"❌ Error clasificando {filename}: {e}")

def show_all_endpoints():
    """
    Muestra todos los endpoints disponibles
    """
    print("📋 ENDPOINTS DISPONIBLES:")
    print("-" * 40)
    
    try:
        response = requests.get(f"{API_BASE_URL}/")
        if response.status_code == 200:
            data = response.json()
            for endpoint in data.get('endpoints', []):
                print(f"  {endpoint}")
        else:
            print("❌ No se pudieron obtener los endpoints")
    except Exception as e:
        print(f"❌ Error: {e}")

def demonstrate_workflow():
    """
    Demuestra el flujo completo de trabajo
    """
    print("🚀 FLUJO DE TRABAJO COMPLETO")
    print("="*50)
    
    print("\n1️⃣ VERIFICAR ESTADO DE LA API")
    try:
        response = requests.get(f"{API_BASE_URL}/health")
        if response.status_code == 200:
            print("✅ API funcionando correctamente")
            health_data = response.json()
            print(f"   Estado del modelo: {health_data.get('model_status', 'desconocido')}")
        else:
            print("❌ API no responde correctamente")
            return
    except Exception as e:
        print(f"❌ No se pudo conectar a la API: {e}")
        print("   Asegúrese de que la API esté ejecutándose en http://localhost:8000")
        return
    
    print("\n2️⃣ INFORMACIÓN DEL MODELO ACTUAL")
    try:
        response = requests.get(f"{API_BASE_URL}/model/info")
        if response.status_code == 200:
            model_info = response.json()
            if model_info.get("model_trained"):
                print("✅ Modelo entrenado disponible")
                print(f"   Categorías: {model_info.get('categories', [])}")
                print(f"   Número de categorías: {model_info.get('num_categories', 0)}")
            else:
                print("ℹ️ No hay modelo entrenado")
        else:
            print("❌ Error obteniendo información del modelo")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n3️⃣ ENDPOINTS DISPONIBLES")
    show_all_endpoints()
    
    print("\n4️⃣ EJEMPLO DE CLASIFICACIÓN")
    test_classification_base64()
    
    print("\n" + "="*50)
    print("📖 DOCUMENTACIÓN INTERACTIVA:")
    print(f"   Swagger UI: {API_BASE_URL}/docs")
    print(f"   ReDoc: {API_BASE_URL}/redoc")
    print()
    print("💡 PARA ENTRENAR UN MODELO REAL:")
    print("   1. Prepare un ZIP con imágenes nombradas apropiadamente")
    print("   2. Use POST /train/zip con el archivo ZIP")
    print("   3. Use POST /classify/image para clasificar nuevas imágenes")

def main():
    print("🎯 DEMO DE LA API CLASIFICADOR DE IMÁGENES")
    print("="*60)
    print("Este script demuestra cómo usar la API paso a paso")
    print()
    
    demonstrate_workflow()
    
    print("\n🏁 Demo completada!")

if __name__ == "__main__":
    main()