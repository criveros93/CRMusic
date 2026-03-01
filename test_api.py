"""
Cliente de ejemplo para probar la API de YouTube Audio.
"""

import requests
import time
import json

# URL base de la API
BASE_URL = "http://localhost:8000"


def buscar_videos(texto, max_resultados=10):
    """Buscar videos en YouTube."""
    print(f"\n🔍 Buscando: '{texto}'...\n")
    
    response = requests.post(
        f"{BASE_URL}/api/buscar",
        json={"texto": texto, "max_resultados": max_resultados}
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"📺 Se encontraron {data['total']} resultados:\n")
        
        for video in data['resultados']:
            duracion = video['duracion']
            if duracion:
                minutos = duracion // 60
                segundos = duracion % 60
                duracion_str = f"{minutos}:{segundos:02d}"
            else:
                duracion_str = "N/A"
            
            print(f"{video['numero']}. {video['titulo']}")
            print(f"   Canal: {video['canal']} | Duración: {duracion_str}")
            print(f"   URL: {video['url']}\n")
        
        return data['resultados']
    else:
        print(f"❌ Error: {response.status_code} - {response.text}")
        return []


def iniciar_descarga(url):
    """Iniciar descarga de audio."""
    print(f"\n📥 Iniciando descarga de: {url}\n")
    
    response = requests.post(
        f"{BASE_URL}/api/descargar",
        json={"url": url}
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Descarga iniciada!")
        print(f"🆔 ID: {data['id']}")
        print(f"📝 Estado: {data['estado']}")
        print(f"💡 {data['mensaje']}\n")
        return data['id']
    else:
        print(f"❌ Error: {response.status_code} - {response.text}")
        return None


def obtener_estado(descarga_id):
    """Obtener estado de una descarga."""
    response = requests.get(f"{BASE_URL}/api/estado/{descarga_id}")
    
    if response.status_code == 200:
        return response.json()
    else:
        print(f"❌ Error: {response.status_code} - {response.text}")
        return None


def descargar_audio(descarga_id, nombre_archivo=None):
    """Descargar archivo MP3."""
    print(f"\n💾 Descargando audio con ID: {descarga_id}...\n")
    
    response = requests.get(f"{BASE_URL}/api/audio/{descarga_id}")
    
    if response.status_code == 200:
        # Obtener nombre del archivo desde headers o usar uno por defecto
        if not nombre_archivo:
            content_disposition = response.headers.get('content-disposition', '')
            if 'filename=' in content_disposition:
                nombre_archivo = content_disposition.split('filename=')[1].strip('"')
            else:
                nombre_archivo = f"{descarga_id}.mp3"
        
        # Guardar archivo
        with open(nombre_archivo, 'wb') as f:
            f.write(response.content)
        
        print(f"✅ Audio descargado: {nombre_archivo}")
        return nombre_archivo
    
    elif response.status_code == 202:
        print("⏳ La descarga aún está en proceso. Espera un momento...")
        return None
    
    else:
        print(f"❌ Error: {response.status_code} - {response.text}")
        return None


def ejemplo_completo():
    """Ejemplo completo: buscar, descargar y obtener audio."""
    print("=" * 60)
    print("🎵 CLIENTE DE PRUEBA - YOUTUBE AUDIO API")
    print("=" * 60)
    
    # 1. Buscar videos
    texto = input("\n📝 Ingresa texto a buscar: ").strip()
    if not texto:
        texto = "lofi hip hop"
    
    videos = buscar_videos(texto, max_resultados=5)
    
    if not videos:
        return
    
    # 2. Seleccionar video para descargar
    seleccion = input("\n💾 ¿Descargar alguno? Ingresa el número (o Enter para saltar): ").strip()
    
    if not seleccion.isdigit():
        print("\n👋 ¡Hasta luego!")
        return
    
    num = int(seleccion)
    if num < 1 or num > len(videos):
        print("❌ Número inválido.")
        return
    
    video_seleccionado = videos[num - 1]
    
    # 3. Iniciar descarga
    descarga_id = iniciar_descarga(video_seleccionado['url'])
    
    if not descarga_id:
        return
    
    # 4. Esperar a que complete la descarga
    print("⏳ Esperando que complete la descarga...\n")
    
    max_intentos = 30
    for i in range(max_intentos):
        estado = obtener_estado(descarga_id)
        
        if estado:
            print(f"   Estado: {estado['estado']}", end='\r')
            
            if estado['estado'] == 'completado':
                print(f"\n✅ Descarga completada: {estado['titulo']}")
                break
            
            elif estado['estado'] == 'error':
                print(f"\n❌ Error en descarga: {estado.get('error', 'Error desconocido')}")
                return
        
        time.sleep(2)
    else:
        print("\n⏱️ Tiempo de espera agotado.")
        return
    
    # 5. Descargar archivo MP3
    archivo = descargar_audio(descarga_id)
    
    if archivo:
        print(f"\n🎉 ¡Listo! Archivo guardado: {archivo}")


if __name__ == "__main__":
    try:
        ejemplo_completo()
    except KeyboardInterrupt:
        print("\n\n👋 Interrumpido por el usuario.")
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: No se puede conectar a la API.")
        print("💡 Asegúrate de que el servidor esté corriendo: python api.py")
