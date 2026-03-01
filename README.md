# YouTube Audio Downloader

Aplicación y REST API para buscar y descargar audio de videos de YouTube en formato MP3.

## 📋 Requisitos

- Python 3.7 o superior
- FFmpeg instalado en el sistema

## 🚀 Instalación

1. **Instalar las dependencias de Python:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Instalar FFmpeg:**
   
   ### Windows:
   - Descargar desde: https://ffmpeg.org/download.html
   - Extraer y agregar la carpeta `bin` al PATH del sistema
   
   ### Linux:
   ```bash
   sudo apt update
   sudo apt install ffmpeg
   ```
   
   ### macOS:
   ```bash
   brew install ffmpeg
   ```

## 💻 Uso

### Opción 1: Aplicación de línea de comandos

Ejecuta el script principal:

```bash
python youtube_audio_downloader.py
```

### Opción 2: Solo búsqueda rápida

```bash
python buscar_youtube.py
```

### Opción 3: REST API

1. **Iniciar el servidor:**
   ```bash
   python api.py
   ```
   
   El servidor estará disponible en: `http://localhost:8000`

2. **Ver documentación interactiva:**
   
   Abre en tu navegador: `http://localhost:8000/docs`

## 🔌 Endpoints de la API

### 1. Buscar videos
```http
POST /api/buscar
Content-Type: application/json

{
  "texto": "Cazzu con otra",
  "max_resultados": 10
}
```

**Respuesta:**
```json
{
  "resultados": [
    {
      "numero": 1,
      "titulo": "...",
      "url": "https://www.youtube.com/watch?v=...",
      "duracion": 180,
      "canal": "..."
    }
  ],
  "total": 10
}
```

### 2. Iniciar descarga
```http
POST /api/descargar
Content-Type: application/json

{
  "url": "https://www.youtube.com/watch?v=..."
}
```

**Respuesta:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "url": "...",
  "estado": "iniciando",
  "mensaje": "Descarga iniciada. Use GET /api/audio/{id} para obtener el archivo."
}
```

### 3. Obtener estado de descarga
```http
GET /api/estado/{id}
```

**Respuesta:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "url": "...",
  "estado": "completado",
  "titulo": "Título del video",
  "archivo": "audios/550e8400-e29b-41d4-a716-446655440000.mp3",
  "fecha_creacion": "2026-02-28T10:30:00",
  "fecha_completado": "2026-02-28T10:31:30"
}
```

Estados posibles: `iniciando`, `descargando`, `completado`, `error`

### 4. Descargar archivo MP3
```http
GET /api/audio/{id}
```

Retorna el archivo MP3 directamente. Si aún no está listo, retorna código 202 (Accepted).

### 5. Listar todas las descargas
```http
GET /api/descargas
```

### 6. Eliminar descarga
```http
DELETE /api/audio/{id}
```

## 🧪 Probar la API

Usa el script de prueba incluido:

```bash
python test_api.py
```

O prueba con curl:

```bash
# Buscar videos
curl -X POST http://localhost:8000/api/buscar \
  -H "Content-Type: application/json" \
  -d '{"texto": "lofi hip hop", "max_resultados": 5}'

# Iniciar descarga
curl -X POST http://localhost:8000/api/descargar \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.youtube.com/watch?v=..."}'

# Obtener estado (reemplaza {id} con el ID recibido)
curl http://localhost:8000/api/estado/{id}

# Descargar MP3
curl http://localhost:8000/api/audio/{id} --output audio.mp3
```

## 📁 Estructura de archivos

```
yb-down/
├── api.py                       # Servidor REST API
├── youtube_audio_downloader.py  # Script de línea de comandos
├── buscar_youtube.py            # Script solo búsqueda
├── test_api.py                  # Cliente de prueba
├── requirements.txt             # Dependencias
├── audios/                      # Carpeta de audios descargados
└── README.md                    # Este archivo
```

## ✨ Características

### Scripts:
- Descarga audio en formato MP3 (192 kbps)
- Búsqueda de videos
- Interfaz de línea de comandos interactiva

### REST API:
- Búsqueda de videos por texto
- Descarga asíncrona en segundo plano
- Sistema de IDs únicos para rastrear descargas
- Documentación automática con Swagger UI
- Descarga directa de archivos MP3

## 🔧 Uso programático

### Importar funciones:

```python
from youtube_audio_downloader import descargar_audio_youtube, buscar_videos_youtube

# Buscar videos
videos = buscar_videos_youtube("lofi hip hop", max_resultados=5)

# Descargar audio
archivo = descargar_audio_youtube("https://www.youtube.com/watch?v=...")
```

### Consumir API desde Python:

```python
import requests

# Buscar
response = requests.post("http://localhost:8000/api/buscar", 
    json={"texto": "lofi hip hop"})
videos = response.json()

# Descargar
response = requests.post("http://localhost:8000/api/descargar",
    json={"url": "https://youtube.com/..."})
descarga_id = response.json()["id"]

# Obtener MP3
response = requests.get(f"http://localhost:8000/api/audio/{descarga_id}")
with open("audio.mp3", "wb") as f:
    f.write(response.content)
```
