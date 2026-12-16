# ARA 746 — Proveniência de Build

![demo](assets/demo.gif)

<img src="assets/logo.svg" width="120" alt="logo ARA 746">

**De onde veio cada artefato, provado elo a elo — a corrente de custódia do seu build.**

O ARA 746 sela a história de um artefato numa **cadeia de atestações** (commit → build → teste → artefato → publicação) em que cada elo carrega o **hash SHA-256 do elo anterior**, calculado sobre o JSON canônico dos seus campos (ator, data, artefato, detalhe). Adulterar um detalhe, trocar o ator, reordenar ou remover um elo quebra a verificação **no ponto exato** — e o relatório diz qual elo e por quê. Também aponta etapas obrigatórias ausentes, hashes duplicados e ordem temporal quebrada. Só stdlib do Python, 100% local.

![print da corrente de custódia](assets/print.png)

## Exemplo real (demo)

`./bin/ara746 demo` sela e verifica a cadeia fictícia do `loja-api-1.4.2.tar.gz` (data de referência fixa: 2026-12-16):

```text
Artefato: loja-api-1.4.2.tar.gz · 5/5 elos íntegros
Veredito: cadeia íntegra: proveniência provada elo a elo
  ⛓ [0] commit      marina.dev       2026-12-16T08:12:00-03:00  hash 2b1545e754ae…
  ⛓ [1] build       ci-runner-03     2026-12-16T08:14:31-03:00  hash d10eebcfc2c9…
  ⛓ [2] teste       ci-runner-03     2026-12-16T08:19:02-03:00  hash b82e18147af7…
  ⛓ [3] artefato    assinador-local  2026-12-16T08:20:10-03:00  hash ee25988fc80c…
  ⛓ [4] publicacao  marina.dev       2026-12-16T08:22:47-03:00  hash 7b5050759b61…
Selo final: 7b5050759b61eb81bc1b1047…
Simulação: adulterar o detalhe do elo 1 (build) → elo 1 (build): hash não bate com o conteúdo (elo adulterado)
```

![gráfico da corrente](assets/grafico.svg)

## Como rodar (CLI)

Requer Python 3.10+ (só biblioteca padrão).

```bash
./bin/ara746 demo                          # cadeia determinística de exemplo
./bin/ara746 selar exemplo/eventos.json    # eventos → cadeia selada (JSON)
./bin/ara746 verificar exemplo/cadeia.json # verifica integridade (sai 2 se quebrada)
./bin/ara746 verificar --json cadeia.json  # relatório em JSON (CI/scripts)
cat cadeia.json | ./bin/ara746 verificar   # ou pelo stdin
./bin/ara746 grafico assets/grafico.svg    # regenera o SVG (determinístico)
./bin/ara746 serve                         # interface web local
./bin/ara746 --version
```

Formato dos eventos: `{"eventos":[{"etapa":"commit","ator":"…","em":"2026-12-16T08:12:00-03:00","artefato":"…","detalhe":"…"}, …]}`. Etapas obrigatórias: `commit`, `build`, `teste`, `artefato`, `publicacao` (etapas extras são bem-vindas e entram na corrente).

## Interface web

`./bin/ara746 serve` abre a **corrente de custódia** em <http://127.0.0.1:7460>: elos metálicos alternados com etiquetas de evidência penduradas (etapa, ator, data, hash e hash anterior), selo final carimbado e um editor para selar outra cadeia na hora.

API JSON (só localhost):

- `GET /api/health` → `{"ok":true,"agente":"ara746","versao":"1.0.0","porta":7460}`
- `GET /api/demo` → relatório da demo (inclui a simulação de adulteração)
- `POST /api/verificar` com `{"cadeia":[…]}` → verificação elo a elo
- `POST /api/selar` com `{"eventos":[…]}` → cadeia selada e verificada

## Testes

```bash
make test    # python3 -m unittest discover -s tests -v
make check   # testes + gráfico byte a byte + demo + verificação do exemplo
```

## Privacidade

Tudo roda localmente: sem rede externa, sem CDN, sem telemetria e sem dependências. O servidor escuta só em `127.0.0.1:7460` e a proveniência dos seus artefatos nunca sai da máquina. Ressalva honesta: hash encadeado prova **integridade e ordem** do registro; ele não prova, sozinho, que o ator é quem diz ser — para identidade, combine com assinatura do selo final pela sua chave.

## Licença

MIT © 2026 allyxzs. Família ARA 7xx — Engenharia & Qualidade.
