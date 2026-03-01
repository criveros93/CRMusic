# Ejemplos de uso de la API

## Python

```python
import requests

BASE_URL = "http://localhost:8000"

# 1. Buscar videos
response = requests.post(f"{BASE_URL}/api/buscar", 
    json={"texto": "Cazzu con otra", "max_resultados": 5})
videos = response.json()["resultados"]

# 2. Iniciar descarga
response = requests.post(f"{BASE_URL}/api/descargar",
    json={"url": videos[0]["url"]})
descarga_id = response.json()["id"]

# 3. Esperar y verificar estado
import time
while True:
    estado = requests.get(f"{BASE_URL}/api/estado/{descarga_id}").json()
    if estado["estado"] == "completado":
        break
    time.sleep(2)

# 4. Descargar MP3
response = requests.get(f"{BASE_URL}/api/audio/{descarga_id}")
with open("audio.mp3", "wb") as f:
    f.write(response.content)
```

## JavaScript (Node.js)

```javascript
const axios = require('axios');
const fs = require('fs');

const BASE_URL = 'http://localhost:8000';

// 1. Buscar videos
async function buscar() {
    const response = await axios.post(`${BASE_URL}/api/buscar`, {
        texto: 'Cazzu con otra',
        max_resultados: 5
    });
    return response.data.resultados;
}

// 2. Iniciar descarga
async function descargar(url) {
    const response = await axios.post(`${BASE_URL}/api/descargar`, {
        url: url
    });
    return response.data.id;
}

// 3. Obtener estado
async function obtenerEstado(id) {
    const response = await axios.get(`${BASE_URL}/api/estado/${id}`);
    return response.data;
}

// 4. Descargar MP3
async function descargarMP3(id, nombreArchivo) {
    const response = await axios.get(`${BASE_URL}/api/audio/${id}`, {
        responseType: 'arraybuffer'
    });
    fs.writeFileSync(nombreArchivo, response.data);
}

// Uso completo
(async () => {
    const videos = await buscar();
    const id = await descargar(videos[0].url);
    
    // Esperar hasta que complete
    let estado;
    do {
        await new Promise(r => setTimeout(r, 2000));
        estado = await obtenerEstado(id);
    } while (estado.estado !== 'completado');
    
    await descargarMP3(id, 'audio.mp3');
    console.log('¡Descarga completa!');
})();
```

## JavaScript (Fetch API - Browser)

```javascript
const BASE_URL = 'http://localhost:8000';

// 1. Buscar videos
async function buscarVideos(texto) {
    const response = await fetch(`${BASE_URL}/api/buscar`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({texto: texto, max_resultados: 5})
    });
    const data = await response.json();
    return data.resultados;
}

// 2. Iniciar descarga
async function iniciarDescarga(url) {
    const response = await fetch(`${BASE_URL}/api/descargar`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({url: url})
    });
    const data = await response.json();
    return data.id;
}

// 3. Verificar estado
async function verificarEstado(id) {
    const response = await fetch(`${BASE_URL}/api/estado/${id}`);
    return await response.json();
}

// 4. Descargar archivo
async function descargarArchivo(id) {
    const response = await fetch(`${BASE_URL}/api/audio/${id}`);
    const blob = await response.blob();
    
    // Crear link de descarga
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'audio.mp3';
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
}
```

## cURL

```bash
# 1. Buscar videos
curl -X POST http://localhost:8000/api/buscar \
  -H "Content-Type: application/json" \
  -d '{"texto": "Cazzu con otra", "max_resultados": 5}'

# 2. Iniciar descarga (guarda el ID de la respuesta)
curl -X POST http://localhost:8000/api/descargar \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.youtube.com/watch?v=VIDEO_ID"}'

# 3. Verificar estado (reemplaza ID_AQUI con el ID recibido)
curl http://localhost:8000/api/estado/ID_AQUI

# 4. Descargar MP3
curl http://localhost:8000/api/audio/ID_AQUI --output audio.mp3
```

## PowerShell

```powershell
$BASE_URL = "http://localhost:8000"

# 1. Buscar videos
$body = @{
    texto = "Cazzu con otra"
    max_resultados = 5
} | ConvertTo-Json

$response = Invoke-RestMethod -Uri "$BASE_URL/api/buscar" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body

$videos = $response.resultados

# 2. Iniciar descarga
$body = @{url = $videos[0].url} | ConvertTo-Json

$response = Invoke-RestMethod -Uri "$BASE_URL/api/descargar" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body

$descargaId = $response.id

# 3. Esperar a que complete
do {
    Start-Sleep -Seconds 2
    $estado = Invoke-RestMethod -Uri "$BASE_URL/api/estado/$descargaId"
    Write-Host "Estado: $($estado.estado)"
} while ($estado.estado -ne "completado")

# 4. Descargar MP3
Invoke-RestMethod -Uri "$BASE_URL/api/audio/$descargaId" `
    -OutFile "audio.mp3"

Write-Host "¡Descarga completa!"
```

## C# (.NET)

```csharp
using System;
using System.Net.Http;
using System.Net.Http.Json;
using System.Threading.Tasks;
using System.IO;

class YouTubeAudioClient
{
    private static readonly HttpClient client = new HttpClient();
    private const string BASE_URL = "http://localhost:8000";

    // 1. Buscar videos
    static async Task<dynamic> BuscarVideos(string texto)
    {
        var response = await client.PostAsJsonAsync($"{BASE_URL}/api/buscar",
            new { texto = texto, max_resultados = 5 });
        return await response.Content.ReadFromJsonAsync<dynamic>();
    }

    // 2. Iniciar descarga
    static async Task<string> IniciarDescarga(string url)
    {
        var response = await client.PostAsJsonAsync($"{BASE_URL}/api/descargar",
            new { url = url });
        var data = await response.Content.ReadFromJsonAsync<dynamic>();
        return data.id;
    }

    // 3. Obtener estado
    static async Task<dynamic> ObtenerEstado(string id)
    {
        return await client.GetFromJsonAsync<dynamic>($"{BASE_URL}/api/estado/{id}");
    }

    // 4. Descargar MP3
    static async Task DescargarMP3(string id, string nombreArchivo)
    {
        var response = await client.GetAsync($"{BASE_URL}/api/audio/{id}");
        var bytes = await response.Content.ReadAsByteArrayAsync();
        await File.WriteAllBytesAsync(nombreArchivo, bytes);
    }

    static async Task Main()
    {
        var videos = await BuscarVideos("Cazzu con otra");
        var id = await IniciarDescarga(videos.resultados[0].url);
        
        // Esperar descarga
        dynamic estado;
        do {
            await Task.Delay(2000);
            estado = await ObtenerEstado(id);
            Console.WriteLine($"Estado: {estado.estado}");
        } while (estado.estado != "completado");
        
        await DescargarMP3(id, "audio.mp3");
        Console.WriteLine("¡Descarga completa!");
    }
}
```
