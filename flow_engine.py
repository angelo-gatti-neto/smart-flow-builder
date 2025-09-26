import json
from pathlib import Path

FLOWS_DIRECTORY = Path("flows")

def carregar_fluxo(nome_fluxo: str) -> dict:
    caminho_arquivo = Path("flows") / f"{nome_fluxo}.json"
    try:
        with open(caminho_arquivo, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"erro": f"Fluxo '{nome_fluxo}' não encontrado ou inválido."}

def _substituir_variaveis(texto: str, variaveis: dict) -> str:
    for var, valor in variaveis.items():
        if valor:
            texto = texto.replace(f"{{{var}}}", str(valor))
    return texto

def _avancar_fluxo(passo_atual_id: str, fluxo: dict, estado_conversa: dict):
    passos = fluxo.get("passos", {})
    mensagens_bot = []
    fim_conversa = False
    
    id_iteracao = passo_atual_id
    while id_iteracao:
        passo_atual = passos.get(id_iteracao)
        if not passo_atual:
            break

        tipo_passo = passo_atual.get("tipo")

        if tipo_passo in ["enviar_mensagem", "enviar_mensagem_final"]:
            texto = passo_atual.get("texto", "")
            mensagens_bot.append(_substituir_variaveis(texto, estado_conversa["variaveis"]))
            
            if tipo_passo == "enviar_mensagem_final":
                id_iteracao = None
                fim_conversa = True # SINALIZA O FIM!
            else:
                id_iteracao = passo_atual.get("proximo_passo")
        elif tipo_passo == "coletar_input":
            break
    
    estado_conversa["passo_atual_id"] = id_iteracao
    
    texto_final = "\n".join(mensagens_bot) if mensagens_bot else None
    return {"texto": texto_final, "fim_conversa": fim_conversa}

def iniciar_conversa(nome_fluxo: str, estado_conversa: dict):
    fluxo = carregar_fluxo(nome_fluxo)
    if "erro" in fluxo:
        return {"texto": fluxo["erro"], "fim_conversa": True}

    passo_inicial_id = fluxo.get("passo_inicial")
    if not passo_inicial_id:
        return {"texto": f"Erro: O fluxo '{nome_fluxo}' está vazio.", "fim_conversa": True}

    estado_conversa["variaveis"] = {}
    return _avancar_fluxo(passo_inicial_id, fluxo, estado_conversa)

def processar_resposta(nome_fluxo: str, resposta_usuario: str, estado_conversa: dict):
    fluxo = carregar_fluxo(nome_fluxo)
    if "erro" in fluxo:
        return {"texto": fluxo["erro"], "fim_conversa": True}

    passos = fluxo.get("passos", {})
    passo_atual_id = estado_conversa.get("passo_atual_id")
    passo_atual = passos.get(passo_atual_id)

    if not passo_atual:
        return {"texto": "Erro: Conversa fora de sincronia.", "fim_conversa": True}

    if passo_atual.get("tipo") == "coletar_input":
        variavel_nome = passo_atual.get("variavel")
        if variavel_nome:
            estado_conversa["variaveis"][variavel_nome] = resposta_usuario
    
    proximo_passo_id = passo_atual.get("proximo_passo")
    return _avancar_fluxo(proximo_passo_id, fluxo, estado_conversa)