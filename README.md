# Prueba Tecnica - Asistente de Soporte Unilink

Asistente de soporte basado en RAG para responder preguntas usando documentacion tecnica provista. La solucion combina Python para ingesta, chunking, embeddings y busqueda semantica; una API REST para exponer la recuperacion; y n8n para orquestar el flujo conversacional y generar la respuesta final con OpenAI.

## Stack

- Python 3.11+
- uv
- FastAPI + Uvicorn
- OpenAI API
- NumPy
- n8n

## Arquitectura

```text
docs/
  -> ingesta y normalizacion
  -> chunking estructural
  -> embeddings OpenAI
  -> data/embeddings.npy + data/chunks.json
  -> API Python /search
  -> n8n Webhook
  -> OpenAI Chat
  -> respuesta final
```

Python se encarga de la parte ML/RAG:

- lectura de `.txt`, `.md`, `.json` y `.pdf`;
- limpieza y normalizacion;
- chunking estructural;
- generacion de embeddings;
- busqueda semantica con NumPy;
- endpoint REST `/search`.

n8n se encarga de:

- recibir la pregunta por Webhook;
- llamar a la API Python;
- armar el prompt con los chunks recuperados;
- llamar a OpenAI Chat;
- devolver la respuesta al usuario.

## Estructura del proyecto

```text
docs/                         Documentacion base
data/                         Indice generado localmente (ignorado por git)
src/support_assistant/        Codigo principal
src/support_assistant/debugging/ Comandos de inspeccion
tests/                        Tests unitarios
workflows/                    Workflows n8n exportados
```

## Requisitos

- Python 3.11 o superior
- uv instalado
- n8n local o n8n Cloud
- API key de OpenAI con billing activo

Instalar `uv` si no esta disponible:

```powershell
pip install uv
```

## Configuracion inicial

Clonar el repositorio y entrar al proyecto:

```powershell
git clone <url-del-repo>
cd prueba-tecnica-unilink
```

Crear el archivo `.env`:

```powershell
Copy-Item .env.example .env
```

Editar `.env` y completar:

```text
OPENAI_API_KEY=sk-your-api-key
```

Variables principales:

```text
DOCS_DIR=docs
INDEX_DIR=data
CHUNK_MAX_CHARS=900
CHUNK_OVERLAP_CHARS=150
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
TOP_K=4
MIN_SCORE=0.50
```

Instalar dependencias:

```powershell
uv sync
```

## Ejecutar checks

```powershell
uv run pytest -q
```

## Inspeccionar ingesta y chunking

Ver documentos normalizados:

```powershell
uv run python -m support_assistant.debugging.inspect_docs
```

Ver chunks generados:

```powershell
uv run python -m support_assistant.debugging.inspect_chunks
```

## Generar indice de embeddings

Este paso llama a OpenAI Embeddings API y genera archivos locales en `data/`.

⚠️ Es importante generar el index de embeddings antes de probar el flujo, de otra manera, la API va a responder con un código 503, ya que espera encontrar el index al llamar al endpoint de '/search'.

```powershell
uv run python -m support_assistant.build_index
```

Resultado esperado:

```text
Documents: 4
Chunks: 22
Embedding dimensions: 1536
Index directory: data
```

Inspeccionar el indice:

```powershell
uv run python -m support_assistant.debugging.inspect_index
```

Archivos generados:

```text
data/embeddings.npy
data/chunks.json
```

Estos archivos estan ignorados por git porque se pueden regenerar.

## Probar busqueda semantica

```powershell
uv run python -m support_assistant.search "No puedo conectarme a la base de datos"
```

La salida muestra los chunks mas relevantes con su score.

## Levantar API REST

```powershell
uv run uvicorn support_assistant.api:app --host 127.0.0.1 --port 8000
```

Healthcheck:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

Buscar contexto:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/search" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"question":"No puedo conectarme a la base de datos"}'
```

Si el puerto 8000 esta ocupado, usar otro puerto:

```powershell
uv run uvicorn support_assistant.api:app --host 127.0.0.1 --port 8001
```

y actualizar la URL en n8n.

## Workflow n8n

Importar el workflow:

```text
workflow N8N/agente-de-documentacion-unilink.json
```

El webhook espera un POST con:

```json
{
  "question": "No puedo conectarme a la base de datos"
}
```

Configurar el nodo `HTTP - Buscar contexto` con:

```text
http://127.0.0.1:8000/search
```

Si n8n corre en n8n Cloud, la API local debe exponerse con una URL publica, por ejemplo usando ngrok o Cloudflare Tunnel.

Configurar tambien la credencial de OpenAI en el nodo `OpenAI - Generar respuesta`.

## Probar el workflow local

1. Levantar API Python:

```powershell
uv run uvicorn support_assistant.api:app --host 127.0.0.1 --port 8000
```

2. Levantar n8n local:

```powershell
npx n8n
```

3. Abrir:

```text
http://localhost:5678
```

4. Importar el workflow.

5. En el nodo Webhook, presionar `Listen for test event`.

6. Enviar una pregunta:

```powershell
Invoke-RestMethod -Uri "http://localhost:5678/webhook-test/minecatalog-support" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"question":"No puedo conectarme a la base de datos"}'
```
7. También se puede puede probar el webhook a través de la URL generada por n8n en Postman

8. Enviar este request por Postman:

```json
{
  "question": "No puedo conectarme a la base de datos"
}
```
