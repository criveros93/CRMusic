import os
import yt_dlp


def buscar_videos_youtube(texto_busqueda, max_resultados=10):
    """
    Busca videos en YouTube por texto.
    
    Args:
        texto_busqueda (str): Texto a buscar
        max_resultados (int): Número máximo de resultados a mostrar
    
    Returns:
        list: Lista de diccionarios con información de videos
    """
    opciones = {
        'quiet': True,
        'no_warnings': True,
        'extract_flat': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(opciones) as ydl:
            print(f"\n🔍 Buscando: '{texto_busqueda}'...")
            # Buscar en YouTube
            resultados = ydl.extract_info(f"ytsearch{max_resultados}:{texto_busqueda}", download=False)
            
            if not resultados or 'entries' not in resultados:
                print("❌ No se encontraron resultados.")
                return []
            
            videos = []
            print(f"\n📺 Resultados encontrados:\n")
            
            for i, video in enumerate(resultados['entries'], 1):
                if video:
                    video_info = {
                        'numero': i,
                        'titulo': video.get('title', 'Sin título'),
                        'url': f"https://www.youtube.com/watch?v={video['id']}",
                        'duracion': video.get('duration', 0),
                        'canal': video.get('channel', 'Desconocido')
                    }
                    videos.append(video_info)
                    
                    # Formatear duración
                    duracion = video_info['duracion']
                    if duracion:
                        minutos = duracion // 60
                        segundos = duracion % 60
                        duracion_str = f"{minutos}:{segundos:02d}"
                    else:
                        duracion_str = "N/A"
                    
                    print(f"{i}. {video_info['titulo']}")
                    print(f"   Canal: {video_info['canal']} | Duración: {duracion_str}")
                    print(f"   URL: {video_info['url']}\n")
            
            return videos
            
    except Exception as e:
        print(f"❌ Error al buscar: {str(e)}")
        return []


def descargar_audio_youtube(url, carpeta_salida="audios"):
    """
    Descarga el audio de un video de YouTube en formato MP3.
    
    Args:
        url (str): URL del video de YouTube
        carpeta_salida (str): Carpeta donde se guardará el audio
    
    Returns:
        str: Ruta del archivo descargado
    """
    # Crear carpeta de salida si no existe
    if not os.path.exists(carpeta_salida):
        os.makedirs(carpeta_salida)
    
    # Configuración para yt-dlp
    opciones = {
        'format': 'bestaudio/best',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'outtmpl': os.path.join(carpeta_salida, '%(title)s.%(ext)s'),
        'quiet': False,
        'no_warnings': False,
    }
    
    try:
        with yt_dlp.YoutubeDL(opciones) as ydl:
            print(f"\n📥 Descargando audio de: {url}")
            info = ydl.extract_info(url, download=True)
            nombre_archivo = ydl.prepare_filename(info)
            # Cambiar extensión a mp3
            nombre_archivo = os.path.splitext(nombre_archivo)[0] + '.mp3'
            print(f"✅ Audio descargado exitosamente: {nombre_archivo}")
            return nombre_archivo
    except Exception as e:
        print(f"❌ Error al descargar el audio: {str(e)}")
        return None


def main():
    """Función principal del programa."""
    print("=" * 60)
    print("🎵 DESCARGADOR DE AUDIO DE YOUTUBE")
    print("=" * 60)
    
    while True:
        print("\n--- MENÚ ---")
        print("1. Buscar videos por texto")
        print("2. Descargar audio directamente con URL")
        print("3. Salir")
        
        opcion = input("\n👉 Selecciona una opción (1-3): ").strip()
        
        if opcion == '3' or opcion.lower() in ['salir', 'exit', 'quit', 'q']:
            print("\n👋 ¡Hasta luego!")
            break
        
        elif opcion == '1':
            # Buscar videos por texto
            texto = input("\n🔍 Ingresa el texto a buscar: ").strip()
            if not texto:
                print("⚠️  Por favor ingresa un texto válido.")
                continue
            
            videos = buscar_videos_youtube(texto)
            
            if not videos:
                continue
            
            # Preguntar si desea descargar alguno
            seleccion = input("\n💾 ¿Deseas descargar alguno? Ingresa el número (o Enter para volver): ").strip()
            
            if seleccion.isdigit():
                num = int(seleccion)
                if 1 <= num <= len(videos):
                    video_seleccionado = videos[num - 1]
                    print(f"\n📥 Descargando: {video_seleccionado['titulo']}")
                    archivo_descargado = descargar_audio_youtube(video_seleccionado['url'])
                    
                    if archivo_descargado:
                        print(f"\n📁 Archivo guardado en: {os.path.abspath(archivo_descargado)}")
                else:
                    print("⚠️  Número inválido.")
        
        elif opcion == '2':
            # Descargar directamente con URL
            url = input("\n🔗 Ingresa el link del video de YouTube: ").strip()
            
            if not url:
                print("⚠️  Por favor ingresa un URL válido.")
                continue
            
            # Validación básica del URL
            if not ('youtube.com' in url or 'youtu.be' in url):
                print("⚠️  El URL no parece ser de YouTube. Intenta de nuevo.")
                continue
            
            archivo_descargado = descargar_audio_youtube(url)
            
            if archivo_descargado:
                print(f"\n📁 Archivo guardado en: {os.path.abspath(archivo_descargado)}")
        
        else:
            print("⚠️  Opción inválida. Por favor selecciona 1, 2 o 3.")


if __name__ == "__main__":
    main()
