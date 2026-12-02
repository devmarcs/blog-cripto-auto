"""
Gera texto com o Claude pela CLI do Claude Code (claude -p), usando a assinatura
Claude Pro/Max em vez de uma chave de API paga.

Autenticação: CLAUDE_CODE_OAUTH_TOKEN (gerado com `claude setup-token`, vale 1 ano).
Localmente, sem a variável, a CLI usa o login que já estiver feito na máquina.
"""
import json
import re
import subprocess

MODELO = "sonnet"


def gerar_json(sistema: str, prompt: str) -> dict:
    """Envia o prompt ao Claude e devolve a resposta interpretada como JSON."""
    comando = [
        "claude", "-p",
        "--model", MODELO,
        "--system-prompt", sistema,
        "--output-format", "json",
        "--tools", "",
        "--strict-mcp-config",
        "--no-session-persistence",
    ]
    proc = subprocess.run(comando, input=prompt, capture_output=True, text=True, timeout=600)
    try:
        saida = json.loads(proc.stdout)
    except json.JSONDecodeError:
        raise RuntimeError(f"claude -p falhou ({proc.returncode}): {proc.stderr or proc.stdout}")

    if proc.returncode != 0 or saida.get("is_error"):
        raise RuntimeError(f"claude -p retornou erro: {saida.get('result')}")

    return extrair_json(saida["result"])


def extrair_json(texto: str) -> dict:
    """Aceita o JSON puro ou dentro de um bloco ```json ... ```."""
    bloco = re.search(r"```(?:json)?\s*(\{.*\})\s*```", texto, re.DOTALL)
    if bloco:
        texto = bloco.group(1)
    else:
        inicio, fim = texto.find("{"), texto.rfind("}")
        texto = texto[inicio:fim + 1]
    return json.loads(texto)
