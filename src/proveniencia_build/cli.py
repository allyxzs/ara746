import json
import sys

from .core import grafico_svg, relatorio_demo, resumo_texto, selar, verificar
from .server import PORTA, servir

VERSAO = "1.0.0"
USO = f"""ARA 746 — Proveniência de Build (cadeia de custódia)
De onde veio cada artefato, provado criptograficamente. Nada sai da máquina.

Uso:
  ara746 demo                     cadeia determinística de exemplo
  ara746 verificar [arquivo]      verifica uma cadeia JSON (sem arquivo: stdin)
  ara746 verificar --json arq     relatório em JSON
  ara746 selar [arquivo]          sela eventos JSON numa cadeia encadeada
  ara746 grafico [arquivo]        gera o SVG da corrente (ou stdout)
  ara746 serve                    interface web em http://127.0.0.1:{PORTA}
  ara746 --version | --help

`verificar` sai com código 2 se a cadeia estiver quebrada (útil em CI).
"""


def _ler(resto):
    texto = open(resto[0], encoding="utf-8").read() if resto and resto[0] != "-" else sys.stdin.read()
    dados = json.loads(texto)
    return dados


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("--help", "-h", "ajuda"):
        print(USO)
        return 0
    comando, resto = args[0], args[1:]
    if comando in ("--version", "-v"):
        print("ara746", VERSAO)
    elif comando == "demo":
        print(resumo_texto(relatorio_demo()), end="")
    elif comando == "grafico":
        if resto:
            with open(resto[0], "w", encoding="utf-8") as f:
                f.write(grafico_svg())
        else:
            print(grafico_svg(), end="")
    elif comando == "serve":
        servir()
    elif comando == "selar":
        dados = _ler([a for a in resto if a != "--json"])
        eventos = dados.get("eventos", dados) if isinstance(dados, dict) else dados
        print(json.dumps({"cadeia": selar(eventos)}, ensure_ascii=False, indent=2))
    elif comando == "verificar":
        json_out = "--json" in resto
        dados = _ler([a for a in resto if a != "--json"])
        cadeia = dados.get("cadeia", dados) if isinstance(dados, dict) else dados
        rel = verificar(cadeia)
        if json_out:
            print(json.dumps(rel, ensure_ascii=False, indent=2))
        else:
            print(resumo_texto(rel), end="")
        return 0 if rel["integra"] else 2
    else:
        print("comando desconhecido:", comando, file=sys.stderr)
        print(USO)
        return 1
    return 0
