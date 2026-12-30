"""Integração direta com a API do OpenRouter usando function calling (sem framework)."""
import json
import os

import requests

from metricchat.ferramentas import executar, schemas

URL = "https://openrouter.ai/api/v1/chat/completions"
SISTEMA = (
    "Você é o MetricChat, analista de vendas. Responda em português, curto e direto. "
    "Todo número precisa vir de uma ferramenta: não calcule nem invente. "
    "Os dados vão de 2025-01-01 a 2025-12-31. Se nenhuma ferramenta responder, diga isso."
)


def pedir(mensagens):
    """Envia o histórico e os schemas das ferramentas ao OpenRouter e retorna a mensagem."""
    r = requests.post(
        URL,
        headers={"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"},
        json={"model": os.getenv("OPENROUTER_MODEL", "openrouter/free"),
              "messages": mensagens, "tools": schemas()},
        timeout=60,
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]


def responder(df, historico, pedir=pedir, max_rodadas=5):
    """Executa o loop de chamadas de ferramenta e devolve (texto_final, ferramentas_usadas)."""
    mensagens = [{"role": "system", "content": SISTEMA}, *historico]
    usadas = []
    for _ in range(max_rodadas):
        resposta = pedir(mensagens)
        chamadas = resposta.get("tool_calls")
        # Sem novas chamadas de ferramenta, a resposta final já está pronta
        if not chamadas:
            return resposta.get("content") or "O modelo não respondeu. Tente de novo.", usadas
        mensagens.append(resposta)
        for c in chamadas:
            nome = c["function"]["name"]
            try:
                args = json.loads(c["function"].get("arguments") or "{}")
                saida = executar(df, nome, args)
            except json.JSONDecodeError:
                # Devolve o erro ao modelo para que ele possa corrigir os argumentos
                saida = {"erro": "argumentos em JSON inválido"}
            usadas.append(nome)
            mensagens.append({"role": "tool", "tool_call_id": c["id"],
                              "content": json.dumps(saida, ensure_ascii=False)})
    return "Não consegui fechar a resposta. Reformule a pergunta.", usadas
