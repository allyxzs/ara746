"""Página: corrente de elos metálicos com etiquetas de evidência."""
import html
import json

from .core import relatorio_demo


def pagina_html() -> str:
    rel = relatorio_demo()
    elos = ""
    for e in rel["elos"]:
        classe = "elo ok" if e["integro"] else "elo quebrado"
        elos += f"""
        <div class="{classe}">
          <div class="argola"></div>
          <div class="etiqueta">
            <strong>{html.escape(e['etapa'])}</strong>
            <span>{html.escape(e['ator'])}</span>
            <span>{html.escape(e['em'])}</span>
            <p>{html.escape(e['detalhe'])}</p>
            <code>hash {html.escape(str(e['hash'])[:16])}…</code>
            <code>anterior {html.escape(str(e['anterior'])[:16])}…</code>
          </div>
        </div>"""
    dados = json.dumps([{"etapa": e["etapa"], "ator": e["ator"], "em": e["em"],
                         "artefato": e["artefato"], "detalhe": e["detalhe"]}
                        for e in rel["elos"]], ensure_ascii=False, indent=1)
    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<title>ARA 746 — Proveniência de Build</title>
<style>
 body{{margin:0;background:#20242a;color:#e8e3d5;font-family:Georgia,serif}}
 header{{padding:28px 36px 6px}} h1{{margin:0;font-size:30px;letter-spacing:.5px}}
 .sub{{color:#9aa3ad;font-style:italic}}
 .selo{{display:inline-block;margin:14px 36px;padding:8px 16px;border:2px solid #c8a24a;
   border-radius:4px;color:#e9c979;font-family:monospace;font-size:13px;transform:rotate(-1deg)}}
 .corrente{{display:flex;gap:6px;padding:34px 36px;overflow-x:auto;align-items:flex-start}}
 .elo{{flex:0 0 196px;text-align:center}}
 .argola{{width:118px;height:72px;margin:0 auto;border:13px solid #8f97a3;border-radius:50%;
   box-shadow:inset 0 0 0 3px #565e68, 3px 5px 8px rgba(0,0,0,.55)}}
 .elo:nth-child(even) .argola{{transform:rotate(90deg) scale(.82);border-color:#c8a24a}}
 .elo.quebrado .argola{{border-color:#c0392b}}
 .etiqueta{{margin-top:26px;background:#efe6cf;color:#33302a;padding:12px 12px 14px;
   border-radius:3px;box-shadow:2px 4px 10px rgba(0,0,0,.5);text-align:left;position:relative}}
 .etiqueta::before{{content:"";position:absolute;top:-24px;left:50%;width:2px;height:24px;background:#c8a24a}}
 .etiqueta strong{{text-transform:uppercase;letter-spacing:1px;font-size:13px}}
 .etiqueta span{{display:block;font-size:12px;color:#6b6455}}
 .etiqueta p{{font-size:13px;margin:8px 0}}
 .etiqueta code{{display:block;font-size:11px;color:#7a5c14}}
 section{{padding:0 36px 40px;max-width:900px}}
 textarea{{width:100%;height:220px;background:#171a1f;color:#d8e6c8;border:1px solid #454c56;
   font-family:monospace;font-size:12px;padding:10px}}
 button{{background:#c8a24a;border:0;padding:10px 22px;font-family:Georgia,serif;font-size:15px;
   cursor:pointer;border-radius:3px;margin-top:10px}}
 pre{{background:#171a1f;padding:14px;overflow:auto;font-size:13px;white-space:pre-wrap}}
</style></head><body>
<header><h1>⛓ ARA 746 · Proveniência de Build</h1>
<p class="sub">Cadeia de custódia de evidências: de onde veio cada artefato, provado elo a elo.
Adultere um campo e a corrente quebra no ponto exato.</p></header>
<div class="selo">selo final {rel['selo_final'][:28]}… · {rel['integros']}/{rel['total']} elos íntegros</div>
<div class="corrente">{elos}</div>
<section>
<h2>Selar e verificar outra cadeia</h2>
<p>Edite os eventos (JSON) e sele: o servidor encadeia os hashes e verifica a corrente.
Experimente trocar um <em>detalhe</em> depois de selar, via <code>POST /api/verificar</code>.</p>
<textarea id="eventos">{html.escape(dados)}</textarea><br>
<button onclick="selar()">Selar cadeia</button>
<pre id="saida">aguardando…</pre>
</section>
<script>
async function selar(){{
  const r = await fetch('/api/selar', {{method:'POST', headers:{{'Content-Type':'application/json'}},
    body: JSON.stringify({{eventos: JSON.parse(document.getElementById('eventos').value)}})}});
  const d = await r.json();
  document.getElementById('saida').textContent =
    d.veredito + '\\nselo final: ' + d.selo_final + '\\n' +
    d.elos.map(e => '['+e.indice+'] '+e.etapa+'  '+e.hash.slice(0,16)+'…').join('\\n');
}}
</script></body></html>"""
