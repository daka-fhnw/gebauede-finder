r"""
Einfacher POST-Proxy mit FastAPI um CORS-Probleme zu umgehen.

Abhängigkeiten mit PIP:
    pip install fastapi uvicorn httpx
Abhängigkeiten mit Conda:
    conda install -c conda-forge fastapi uvicorn httpx
Start (aus Projektverzeichnis):
    uvicorn api_proxy:app --host 0.0.0.0 --port 8000
Aufruf Proxy:
    curl -X POST http://localhost:8000/proxy \
         -H "X-Target-URL: https://api.example.com/v1/endpoint" \
         -H "Authorization: Bearer geheim" \
         -H "Content-Type: application/json" \
         -d '{"hello": "world"}'

Der Header Authorization ist optional und wird unverändert weitergegeben.
Ohne ihn wird kein Authorization-Header an das Ziel gesendet."""

import httpx
from fastapi import FastAPI, Header, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="POST Proxy")

# CORS: Aufruf von beliebigen Origins/Referern erlauben
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Header, die beim Zurückgeben der Upstream-Antwort nicht übernommen werden,
# da httpx den Body bereits dekodiert und FastAPI die Länge selbst setzt.
SKIP_RESPONSE_HEADERS = {
    "content-length",
    "content-encoding",
    "transfer-encoding",
    "connection",
}

@app.post("/proxy")
async def proxy(
    request: Request,
    x_target_url: str | None = Header(default=None),
    authorization: str | None = Header(default=None),
):
    if not x_target_url:
        raise HTTPException(400, "Header 'X-Target-URL' fehlt")
    if not x_target_url.startswith(("http://", "https://")):
        raise HTTPException(400, "'X-Target-URL' muss mit http:// oder https:// beginnen")

    # Body unverändert (als Bytes) durchreichen
    body = await request.body()

    headers = {
        "Content-Type": request.headers.get("content-type", "application/json"),
    }
    # Authorization ist optional und wird unverändert weitergereicht
    if authorization:
        headers["Authorization"] = authorization

    try:
        async with httpx.AsyncClient(timeout=300.0) as client:
            upstream = await client.post(x_target_url, content=body, headers=headers)
    except httpx.TimeoutException:
        raise HTTPException(504, "Zeitüberschreitung beim Zielserver")
    except httpx.RequestError as exc:
        raise HTTPException(502, f"Zielserver nicht erreichbar: {exc}")

    response_headers = {
        k: v for k, v in upstream.headers.items() if k.lower() not in SKIP_RESPONSE_HEADERS
    }

    return Response(
        content=upstream.content,
        status_code=upstream.status_code,
        headers=response_headers,
    )
