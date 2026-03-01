"""
Script simple para buscar videos en YouTube y obtener sus URLs.
Útil para búsquedas rápidas sin descargar.
"""

import yt_dlp


def buscar_youtube(texto_busqueda, max_resultados=10):
    """
    Busca videos en YouTube y muestra URLs.
    
    Args:
        texto_busqueda (str): Texto a buscar
        max_resultados (int): Cantidad de resultados
    
    Returns:
        list: Lista de URLs encontradas
    """
    opciones = {
        'quiet': True,
        'no_warnings': True,
        'extract_flat': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(opciones) as ydl:
            print(f"\n🔍 Buscando: '{texto_busqueda}'\n")
            resultados = ydl.extract_info(f"ytsearch{max_resultados}:{texto_busqueda}", download=False)
            
            if not resultados or 'entries' not in resultados:
                print("❌ No se encontraron resultados.")
                return []
            
            urls = []
            print("📺 Resultados:\n")
            
            for i, video in enumerate(resultados['entries'], 1):
                if video:
                    url = f"https://www.youtube.com/watch?v={video['id']}"
                    titulo = video.get('title', 'Sin título')
                    canal = video.get('channel', 'Desconocido')
                    
                    urls.append(url)
                    
                    print(f"{i}. {titulo}")
                    print(f"   Canal: {canal}")
                    print(f"   {url}\n")
            
            return urls
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return []


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        # Usar argumentos de línea de comandos
        texto = ' '.join(sys.argv[1:])
        buscar_youtube(texto)
    else:
        # Modo interactivo
        print("=" * 60)
        print("🔍 BUSCADOR DE VIDEOS DE YOUTUBE")
        print("=" * 60)
        
        while True:
            texto = input("\n📝 Ingresa el texto a buscar (o 'salir' para terminar): ").strip()
            
            if texto.lower() in ['salir', 'exit', 'quit', 'q']:
                print("\n👋 ¡Hasta luego!")
                break
            
            if not texto:
                print("⚠️  Por favor ingresa un texto válido.")
                continue
            
            buscar_youtube(texto)
