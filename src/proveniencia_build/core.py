"""Núcleo do ARA 746 — cadeia de atestações com hashes encadeados.

Cada elo registra uma etapa (commit → build → teste → artefato →
publicação) e carrega o hash do elo anterior. O hash do elo é o
SHA-256 do JSON canônico dos seus campos (chaves ordenadas, sem
espaços), então adulterar qualquer campo — ou trocar a ordem —
quebra a verificação de forma detectável e localizada.
Só biblioteca padrão; nenhum dado sai da máquina.
"""
import hashlib
import json

ETAPAS_OBRIGATORIAS = ["commit", "build", "teste", "artefato", "publicacao"]
GENESIS = "0" * 64
DATA_REFERENCIA = "2026-12-16"


def _canonico(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def hash_elo(elo: dict) -> str:
    """SHA-256 do elo sem o próprio campo `hash`."""
    corpo = {k: v for k, v in elo.items() if k != "hash"}
    return hashlib.sha256(_canonico(corpo).encode("utf-8")).hexdigest()


def selar(eventos: list) -> list:
    """Constrói a cadeia a partir de eventos crus, encadeando os hashes."""
    cadeia, anterior = [], GENESIS
    for i, ev in enumerate(eventos):
        elo = {
            "indice": i,
            "etapa": str(ev.get("etapa", "")),
            "ator": str(ev.get("ator", "")),
            "em": str(ev.get("em", "")),
            "artefato": str(ev.get("artefato", "")),
            "detalhe": str(ev.get("detalhe", "")),
            "anterior": anterior,
        }
        elo["hash"] = hash_elo(elo)
        cadeia.append(elo)
        anterior = elo["hash"]
    return cadeia


def verificar(cadeia: list) -> dict:
    """Verifica integridade, encadeamento, ordem e cobertura de etapas."""
    problemas, elos = [], []
    anterior, ultima_data, vistos = GENESIS, "", set()
    for pos, elo in enumerate(cadeia):
        falhas = []
        if elo.get("indice") != pos:
            falhas.append(f"índice {elo.get('indice')} fora de posição (esperado {pos})")
        if elo.get("anterior") != anterior:
            falhas.append("elo anterior não confere (cadeia cortada ou reordenada)")
        recalculado = hash_elo(elo)
        if elo.get("hash") != recalculado:
            falhas.append("hash não bate com o conteúdo (elo adulterado)")
        if elo.get("hash") in vistos:
            falhas.append("hash duplicado")
        vistos.add(elo.get("hash"))
        if elo.get("em", "") < ultima_data:
            falhas.append("data anterior à do elo precedente (ordem temporal quebrada)")
        ultima_data = max(ultima_data, elo.get("em", ""))
        if not elo.get("ator"):
            falhas.append("ator vazio: ninguém assina esta etapa")
        ok = not falhas
        elos.append({**elo, "integro": ok, "falhas": falhas})
        problemas += [f"elo {pos} ({elo.get('etapa', '?')}): {f}" for f in falhas]
        anterior = elo.get("hash", "")
    etapas = [e.get("etapa") for e in cadeia]
    faltando = [e for e in ETAPAS_OBRIGATORIAS if e not in etapas]
    if faltando:
        problemas.append("etapas obrigatórias ausentes: " + ", ".join(faltando))
    integros = sum(1 for e in elos if e["integro"])
    return {
        "integra": not problemas,
        "elos": elos,
        "total": len(cadeia),
        "integros": integros,
        "problemas": problemas,
        "etapas_faltando": faltando,
        "selo_final": cadeia[-1].get("hash", "") if cadeia else "",
        "artefato": cadeia[-1].get("artefato", "") if cadeia else "",
        "veredito": ("cadeia íntegra: proveniência provada elo a elo"
                     if not problemas else
                     "cadeia quebrada: não confie neste artefato"),
    }


EVENTOS_DEMO = [
    {"etapa": "commit", "ator": "marina.dev", "em": "2026-12-16T08:12:00-03:00",
     "artefato": "loja-api", "detalhe": "commit a1b2c3d na branch main (42 arquivos)"},
    {"etapa": "build", "ator": "ci-runner-03", "em": "2026-12-16T08:14:31-03:00",
     "artefato": "loja-api-1.4.2.tar.gz", "detalhe": "build hermético, lockfile congelado"},
    {"etapa": "teste", "ator": "ci-runner-03", "em": "2026-12-16T08:19:02-03:00",
     "artefato": "loja-api-1.4.2.tar.gz", "detalhe": "318 testes, 0 falhas, cobertura 87%"},
    {"etapa": "artefato", "ator": "assinador-local", "em": "2026-12-16T08:20:10-03:00",
     "artefato": "loja-api-1.4.2.tar.gz", "detalhe": "sha256 do pacote registrado e assinado"},
    {"etapa": "publicacao", "ator": "marina.dev", "em": "2026-12-16T08:22:47-03:00",
     "artefato": "loja-api-1.4.2.tar.gz", "detalhe": "publicado no registro interno v1.4.2"},
]


def relatorio_demo() -> dict:
    """Demo determinística: cadeia íntegra + simulação de adulteração."""
    cadeia = selar(EVENTOS_DEMO)
    rel = verificar(cadeia)
    adulterada = [dict(e) for e in cadeia]
    adulterada[1]["detalhe"] = "build com dependência trocada às escondidas"
    rel["simulacao_adulteracao"] = verificar(adulterada)
    rel["referencia"] = DATA_REFERENCIA
    return rel


def resumo_texto(rel: dict) -> str:
    linhas = [
        f"Artefato: {rel['artefato']} · {rel['integros']}/{rel['total']} elos íntegros",
        f"Veredito: {rel['veredito']}",
    ]
    for e in rel["elos"]:
        marca = "⛓" if e["integro"] else "✂"
        linhas.append(
            f"  {marca} [{e['indice']}] {e['etapa']:<11} {e['ator']:<16} "
            f"{e['em']}  hash {str(e.get('hash', ''))[:12]}…")
        for f in e["falhas"]:
            linhas.append(f"      ✗ {f}")
    for p in rel["problemas"]:
        if not p.startswith("elo "):
            linhas.append(f"  ✗ {p}")
    linhas.append(f"Selo final: {rel['selo_final'][:24]}…")
    sim = rel.get("simulacao_adulteracao")
    if sim:
        linhas.append("Simulação: adulterar o detalhe do elo 1 (build) → "
                      + sim["problemas"][0])
    return "\n".join(linhas) + "\n"


def grafico_svg(rel=None) -> str:
    """Corrente de elos em SVG, determinística byte a byte."""
    rel = rel or relatorio_demo()
    elos = rel["elos"]
    larg = 180 + len(elos) * 150
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{larg}" height="300" '
        f'viewBox="0 0 {larg} 300" font-family="monospace">',
        '<rect width="100%" height="100%" fill="#20242a"/>',
        '<text x="30" y="44" font-size="22" fill="#e8e3d5">ARA 746 · Proveniência de Build</text>',
        '<text x="30" y="70" font-size="13" fill="#9aa3ad">cadeia de custódia: cada elo carrega o hash do anterior</text>',
    ]
    for i, e in enumerate(elos):
        x = 60 + i * 150
        cor = "#c8a24a" if e["integro"] else "#c0392b"
        rot = 18 if i % 2 == 0 else -18
        partes.append(
            f'<g transform="rotate({rot} {x + 45} 150)">'
            f'<rect x="{x}" y="112" width="92" height="76" rx="38" fill="none" '
            f'stroke="{cor}" stroke-width="13"/></g>')
        partes.append(f'<text x="{x + 46}" y="228" font-size="14" fill="#e8e3d5" '
                      f'text-anchor="middle">{e["etapa"]}</text>')
        partes.append(f'<text x="{x + 46}" y="250" font-size="11" fill="#9aa3ad" '
                      f'text-anchor="middle">{str(e.get("hash", ""))[:10]}…</text>')
    partes.append(f'<text x="30" y="288" font-size="12" fill="#9aa3ad">'
                  f'selo final {rel["selo_final"][:32]}… · {rel["veredito"]}</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
