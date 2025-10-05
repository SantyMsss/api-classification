"""
Script de prueba para la API Clasificador de Imágenes
Prueba los endpoints principales de la API
"""
import requests
import json

# Configuración
API_BASE_URL = "http://localhost:8000"

def test_api_health():
    """Prueba el endpoint de salud"""
    print("🔍 Probando endpoint de salud...")
    try:
        response = requests.get(f"{API_BASE_URL}/health")
        if response.status_code == 200:
            print("✅ API está funcionando")
            print(f"   Respuesta: {response.json()}")
        else:
            print(f"❌ Error en API: {response.status_code}")
    except Exception as e:
        print(f"❌ No se pudo conectar a la API: {e}")
        print("   ¿Está ejecutándose la API en http://localhost:8000?")

def test_model_info():
    """Prueba información del modelo"""
    print("\n🔍 Probando información del modelo...")
    try:
        response = requests.get(f"{API_BASE_URL}/model/info")
        if response.status_code == 200:
            data = response.json()
            if data.get("model_trained"):
                print("✅ Modelo entrenado encontrado")
                print(f"   Categorías: {data.get('categories', [])}")
                print(f"   Información: {data.get('training_info', {})}")
            else:
                print("ℹ️ No hay modelo entrenado")
                print("   Use /train/zip para entrenar un modelo primero")
        else:
            print(f"❌ Error obteniendo info del modelo: {response.status_code}")
    except Exception as e:
        print(f"❌ Error: {e}")

def test_endpoints_documentation():
    """Prueba el endpoint principal"""
    print("\n🔍 Probando endpoint principal...")
    try:
        response = requests.get(f"{API_BASE_URL}/")
        if response.status_code == 200:
            data = response.json()
            print("✅ Endpoint principal funcionando")
            print(f"   Versión: {data.get('version', 'N/A')}")
            print(f"   Modelo entrenado: {data.get('model_trained', False)}")
            print("   Endpoints disponibles:")
            for endpoint in data.get('endpoints', []):
                print(f"     - {endpoint}")
        else:
            print(f"❌ Error en endpoint principal: {response.status_code}")
    except Exception as e:
        print(f"❌ Error: {e}")

def show_usage_instructions():
    """Muestra instrucciones de uso"""
    print("\n" + "="*60)
    print("📋 INSTRUCCIONES DE USO")
    print("="*60)
    print("Para usar completamente la API:")
    print()
    print("1. 📦 PREPARAR IMÁGENES:")
    print("   - Crear un ZIP con imágenes de diferentes categorías")
    print("   - Nombrar archivos con palabras descriptivas:")
    print("     * gato1.jpg, gato2.png")
    print("     * perro1.jpg, perro2.jpeg") 
    print("     * auto1.png, auto2.jpg")
    print()
    print("2. 🤖 ENTRENAR MODELO:")
    print("   curl -X POST \"http://localhost:8000/train/zip\" \\")
    print("        -H \"Content-Type: multipart/form-data\" \\")
    print("        -F \"file=@imagenes.zip\"")
    print()
    print("3. 🔍 CLASIFICAR IMAGEN:")
    print("   curl -X POST \"http://localhost:8000/classify/image\" \\")
    print("        -H \"Content-Type: multipart/form-data\" \\")
    print("        -F \"file=@nueva_imagen.jpg\"")
    print()
    print("4. 💾 GUARDAR MODELO:")
    print("   curl -X POST \"http://localhost:8000/model/save?filename=mi_modelo.pkl\"")
    print()
    print("5. 📖 VER DOCUMENTACIÓN INTERACTIVA:")
    print("   http://localhost:8000/docs")
    print()

def main():
    print("🚀 PROBANDO API CLASIFICADOR DE IMÁGENES")
    print("="*50)
    
    # Probar endpoints básicos
    test_api_health()
    test_endpoints_documentation()
    test_model_info()
    
    # Mostrar instrucciones
    show_usage_instructions()
    
    print("🏁 Pruebas completadas!")
    print("   Para más pruebas, visite: http://localhost:8000/docs")

if __name__ == "__main__":
    main()