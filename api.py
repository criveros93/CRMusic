"""
REST API para búsqueda y descarga de audio de YouTube.

Endpoints:
1. POST /api/buscar - Buscar videos por texto
2. POST /api/descargar - Iniciar descarga y obtener ID
3. GET /api/audio/{id} - Obtener archivo MP3
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from pydantic import BaseModel
import yt_dlp
import os
import uuid
from typing import Optional, List, Dict
from datetime import datetime


app = FastAPI(
    title="YouTube Audio API",
    description="API para buscar y descargar audio de YouTube",
    version="1.0.0"
)

# Almacenamiento en memoria de tareas de descarga
# En producción usarías una base de datos
descargas_db: Dict[str, dict] = {}

CARPETA_AUDIOS = "audios"


class BusquedaRequest(BaseModel):
    texto: str
    max_resultados: Optional[int] = 10


class DescargaRequest(BaseModel):
    url: str


class VideoInfo(BaseModel):
    numero: int
    titulo: str
    url: str
    duracion: Optional[int]
    canal: str


class BusquedaResponse(BaseModel):
    resultados: List[VideoInfo]
    total: int


class DescargaResponse(BaseModel):
    id: str
    url: str
    estado: str
    mensaje: str


class EstadoResponse(BaseModel):
    id: str
    url: str
    estado: str
    titulo: Optional[str]
    archivo: Optional[str]
    fecha_creacion: str
    fecha_completado: Optional[str]


def buscar_videos(texto: str, max_resultados: int = 10) -> List[dict]:
    """Busca videos en YouTube."""
    opciones = {
        'quiet': True,
        'no_warnings': True,
        'extract_flat': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(opciones) as ydl:
            resultados = ydl.extract_info(f"ytsearch{max_resultados}:{texto}", download=False)
            
            if not resultados or 'entries' not in resultados:
                return []
            
            videos = []
            for i, video in enumerate(resultados['entries'], 1):
                if video:
                    videos.append({
                        'numero': i,
                        'titulo': video.get('title', 'Sin título'),
                        'url': f"https://www.youtube.com/watch?v={video['id']}",
                        'duracion': video.get('duration', 0),
                        'canal': video.get('channel', 'Desconocido')
                    })
            
            return videos
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al buscar: {str(e)}")


def descargar_audio_bg(descarga_id: str, url: str):
    """Descarga audio en segundo plano."""
    # Actualizar estado
    descargas_db[descarga_id]['estado'] = 'descargando'
    
    # Crear carpeta si no existe
    if not os.path.exists(CARPETA_AUDIOS):
        os.makedirs(CARPETA_AUDIOS)
    
    # Configuración para yt-dlp
    nombre_archivo = f"{descarga_id}.mp3"
    ruta_salida = os.path.join(CARPETA_AUDIOS, nombre_archivo)
    
    opciones = {
        'format': 'bestaudio/best',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'outtmpl': os.path.join(CARPETA_AUDIOS, descarga_id),
        'quiet': True,
        'no_warnings': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(opciones) as ydl:
            info = ydl.extract_info(url, download=True)
            titulo = info.get('title', 'Sin título')
            
            # Actualizar información de descarga
            descargas_db[descarga_id]['estado'] = 'completado'
            descargas_db[descarga_id]['titulo'] = titulo
            descargas_db[descarga_id]['archivo'] = ruta_salida
            descargas_db[descarga_id]['fecha_completado'] = datetime.now().isoformat()
            
    except Exception as e:
        descargas_db[descarga_id]['estado'] = 'error'
        descargas_db[descarga_id]['error'] = str(e)


@app.get("/")
async def root():
    """Endpoint raíz con información de la API."""
    return {
        "mensaje": "YouTube Audio API",
        "version": "1.0.0",
        "endpoints": {
            "buscar": "POST /api/buscar",
            "descargar": "POST /api/descargar",
            "obtener_audio": "GET /api/audio/{id}",
            "estado": "GET /api/estado/{id}",
            "documentacion": "/docs"
        }
    }


@app.post("/api/buscar", response_model=BusquedaResponse)
async def buscar(request: BusquedaRequest):
    """
    Buscar videos en YouTube por texto.
    
    - **texto**: Texto a buscar
    - **max_resultados**: Número máximo de resultados (default: 10)
    """
    if not request.texto or not request.texto.strip():
        raise HTTPException(status_code=400, detail="El texto de búsqueda no puede estar vacío")
    
    videos = buscar_videos(request.texto, request.max_resultados)
    
    return {
        "resultados": videos,
        "total": len(videos)
    }


@app.post("/api/descargar", response_model=DescargaResponse)
async def iniciar_descarga(request: DescargaRequest, background_tasks: BackgroundTasks):
    """
    Iniciar descarga de audio de YouTube.
    
    - **url**: URL del video de YouTube
    
    Retorna un ID único para consultar el estado y descargar el archivo.
    """
    url = request.url.strip()
    
    # Validar URL
    if not url:
        raise HTTPException(status_code=400, detail="La URL no puede estar vacía")
    
    if not ('youtube.com' in url or 'youtu.be' in url):
        raise HTTPException(status_code=400, detail="La URL debe ser de YouTube")
    
    # Generar ID único
    descarga_id = str(uuid.uuid4())
    
    # Guardar información de la descarga
    descargas_db[descarga_id] = {
        'id': descarga_id,
        'url': url,
        'estado': 'iniciando',
        'titulo': None,
        'archivo': None,
        'fecha_creacion': datetime.now().isoformat(),
        'fecha_completado': None
    }
    
    # Iniciar descarga en segundo plano
    background_tasks.add_task(descargar_audio_bg, descarga_id, url)
    
    return {
        'id': descarga_id,
        'url': url,
        'estado': 'iniciando',
        'mensaje': f'Descarga iniciada. Use GET /api/audio/{descarga_id} para obtener el archivo o GET /api/estado/{descarga_id} para ver el estado.'
    }


@app.get("/api/estado/{descarga_id}", response_model=EstadoResponse)
async def obtener_estado(descarga_id: str):
    """
    Obtener estado de una descarga.
    
    - **descarga_id**: ID de la descarga
    """
    if descarga_id not in descargas_db:
        raise HTTPException(status_code=404, detail="Descarga no encontrada")
    
    return descargas_db[descarga_id]


@app.get("/api/audio/{descarga_id}")
async def obtener_audio(descarga_id: str):
    """
    Obtener archivo MP3 de una descarga completada.
    
    - **descarga_id**: ID de la descarga
    """
    # Verificar que existe la descarga
    if descarga_id not in descargas_db:
        raise HTTPException(status_code=404, detail="Descarga no encontrada")
    
    descarga = descargas_db[descarga_id]
    
    # Verificar estado
    if descarga['estado'] == 'iniciando' or descarga['estado'] == 'descargando':
        raise HTTPException(
            status_code=202, 
            detail="La descarga aún está en proceso. Intenta nuevamente en unos momentos."
        )
    
    if descarga['estado'] == 'error':
        raise HTTPException(
            status_code=500, 
            detail=f"Error en la descarga: {descarga.get('error', 'Error desconocido')}"
        )
    
    # Verificar que existe el archivo
    archivo = descarga.get('archivo')
    if not archivo or not os.path.exists(archivo):
        raise HTTPException(status_code=404, detail="Archivo no encontrado")
    
    # Retornar archivo
    titulo = descarga.get('titulo', 'audio')
    nombre_descarga = f"{titulo}.mp3".replace('/', '-').replace('\\', '-')
    
    return FileResponse(
        path=archivo,
        media_type='audio/mpeg',
        filename=nombre_descarga
    )


@app.get("/api/descargas")
async def listar_descargas():
    """Listar todas las descargas (útil para debugging)."""
    return {
        "total": len(descargas_db),
        "descargas": list(descargas_db.values())
    }


@app.delete("/api/audio/{descarga_id}")
async def eliminar_descarga(descarga_id: str):
    """
    Eliminar archivo y registro de descarga.
    
    - **descarga_id**: ID de la descarga
    """
    if descarga_id not in descargas_db:
        raise HTTPException(status_code=404, detail="Descarga no encontrada")
    
    descarga = descargas_db[descarga_id]
    
    # Eliminar archivo si existe
    archivo = descarga.get('archivo')
    if archivo and os.path.exists(archivo):
        try:
            os.remove(archivo)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error al eliminar archivo: {str(e)}")
    
    # Eliminar del registro
    del descargas_db[descarga_id]
    
    return {"mensaje": "Descarga eliminada exitosamente"}


if __name__ == "__main__":
    import uvicorn
    print("🚀 Iniciando servidor API...")
    print("📝 Documentación: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
