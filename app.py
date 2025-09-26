import json
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

import flow_engine

# --- MODELO DE DADOS ---
class ChatRequest(BaseModel):
    session_id: str
    flow_name: str
    message: str | None = None

# --- CONFIGURAÇÃO INICIAL DO APP ---
app = FastAPI(
    title="Meu Smart Flow",
    description="Uma API para construir e executar fluxos de chatbot dinâmicos.",
    version="0.1.0",
)

templates = Jinja2Templates(directory="templates")

# --- "BANCO DE DADOS" EM MEMÓRIA ---
conversas = {}

# --- ENDPOINTS DA APLICAÇÃO ---

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    html_content = """
    <html>
        <head><title>Meu Smart Flow</title></head>
        <body>
            <h1>Servidor do 'Meu Smart Flow' está no ar!</h1>
            <p>Acesse <a href="/chat">/chat</a> para conversar com o bot.</p>
            <p>Acesse <a href="/admin">/admin</a> para gerenciar os fluxos.</p>
        </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.get("/chat", response_class=HTMLResponse)
async def get_chat_page(request: Request):
    flows_path = Path("flows")
    lista_fluxos = [f.stem for f in flows_path.glob("*.json")]
    return templates.TemplateResponse("chat.html", {"request": request, "fluxos": lista_fluxos})

# Os endpoints de /admin, /admin/editor, save_flow e delete_flow continuam iguais...
@app.get("/admin", response_class=HTMLResponse)
async def get_admin_page(request: Request):
    flows_path = Path("flows")
    lista_fluxos = [f.stem for f in flows_path.glob("*.json")]
    return templates.TemplateResponse("admin.html", {"request": request, "fluxos": lista_fluxos})

@app.get("/admin/editor/{nome_fluxo}", response_class=HTMLResponse)
async def get_editor_page(request: Request, nome_fluxo: str):
    caminho_arquivo = Path("flows") / f"{nome_fluxo}.json"
    if caminho_arquivo.exists():
        dados_fluxo = flow_engine.carregar_fluxo(nome_fluxo)
    else:
        dados_fluxo = {"nome": nome_fluxo, "passo_inicial": "step_1", "passos": {}}
    return templates.TemplateResponse("editor.html", {"request": request, "nome_fluxo": nome_fluxo, "fluxo": dados_fluxo})

@app.post("/admin/api/save_flow/{nome_fluxo}")
async def save_flow(request: Request, nome_fluxo: str):
    try:
        dados_recebidos = await request.json()
        caminho_arquivo = Path("flows") / f"{nome_fluxo}.json"
        with open(caminho_arquivo, "w", encoding="utf-8") as f:
            json.dump(dados_recebidos, f, indent=2, ensure_ascii=False)
        return JSONResponse(content={"status": "sucesso", "message": "Fluxo salvo com sucesso!"})
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "erro", "message": str(e)})

@app.delete("/admin/api/delete_flow/{nome_fluxo}")
async def delete_flow(nome_fluxo: str):
    try:
        caminho_arquivo = Path("flows") / f"{nome_fluxo}.json"
        if caminho_arquivo.exists():
            caminho_arquivo.unlink()
            return JSONResponse(content={"status": "sucesso", "message": "Fluxo excluído com sucesso!"})
        else:
            return JSONResponse(status_code=404, content={"status": "erro", "message": "Fluxo não encontrado."})
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "erro", "message": str(e)})


@app.post("/chat/converse")
async def converse(chat_request: ChatRequest):
    session_id = chat_request.session_id
    nome_fluxo = chat_request.flow_name
    estado_conversa = conversas.get(session_id, {})

    if not estado_conversa or estado_conversa.get("flow_name") != nome_fluxo:
        resposta = flow_engine.iniciar_conversa(nome_fluxo, estado_conversa)
        estado_conversa["flow_name"] = nome_fluxo
    else:
        resposta = flow_engine.processar_resposta(nome_fluxo, chat_request.message, estado_conversa)

    conversas[session_id] = estado_conversa

    # CONSTRÓI A RESPOSTA FINAL PARA O FRONTEND
    resposta_json = {
        "bot_message": resposta.get("texto"),
        "fim_conversa": resposta.get("fim_conversa", False)
    }
    return JSONResponse(content=resposta_json)