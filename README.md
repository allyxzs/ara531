<p align="center"><img src="assets/demo.gif" alt="ARA 531 Pets — carteirinha de vacinação com carimbo" width="820"></p>

<p align="center"><img src="assets/logo.svg" alt="Logo ARA 531" width="96"></p>

# ARA 531 · Pets

**A carteirinha de vacinação do seu pet, carimbada na sua própria máquina.**

Agente de domínio da família ARA (5xx) para cuidados, vacinas e rotina de
cachorros e gatos: registra aplicações, calcula a data do reforço, carimba
o que está em dia, vencendo ou vencido, estima ração e água do dia e lista
o que falta na carteira. Local e privado: só Python (biblioteca padrão),
sem nuvem, sem conta, sem dependência externa.

> ⚕ **Ressalva:** esta ferramenta organiza datas e estimativas. Ela **não
> substitui o veterinário**, que define vacinas, intervalos, doses e dieta
> do seu pet. Os reforços padrão (12 meses; vermífugo 3; antipulgas 1) são
> editáveis no seu JSON.

## O que faz

- **Carteirinha por pet** — idade exata, peso, castração e completude da
  carteira (vacinas esperadas da espécie que estão em dia).
- **Carimbos de reforço** — cada vacina/cuidado ganha data do próximo
  reforço e situação: `em dia`, `vence em breve` (≤ 30 dias) ou `vencida`,
  com dias restantes/atrasados.
- **Alertas ordenados** — o mais urgente primeiro, juntando todos os pets.
- **Ração e água estimadas** — gramas/dia por % do peso corporal, fase
  (filhote/adulto/sênior), castração, refeições e ml de água/dia.
- **Interface-objeto** — uma carteirinha veterinária dobrada, com foto 3×4,
  linhas pautadas e carimbos tortos; abas trocam de pet e a calculadora de
  ração chama a API local.

## Exemplo real (demo determinística, 2026-12-15)

```console
$ ./bin/ara531 demo
ARA 531 · Pets — carteirinha em 2026-12-15

Bento (cachorro, Vira-lata caramelo) — 2 anos e 9 meses, 12.4 kg, carteira 75%
  Giárdia        aplicada 2025-11-02  reforço 2026-11-02  (-43 d, vencida)
  Gripe canina   aplicada 2025-12-28  reforço 2026-12-28  (+13 d, vence em breve)
  V10            aplicada 2026-01-20  reforço 2027-01-20  (+36 d, em dia)
  ...
  ração ≈ 246 g/dia (2×123 g), água ≈ 682 ml/dia

Luna (gato, SRD tigrada) — 1 ano e 6 meses, 3.8 kg, carteira 33%
  Antirrábica    aplicada 2025-09-15  reforço 2026-09-15  (-91 d, vencida)
  sem registro: FeLV
  ração ≈ 68 g/dia (2×34 g), água ≈ 209 ml/dia
```

São 7 alertas no total; o mais urgente é a antirrábica da Luna, vencida
há 91 dias. Os dados de exemplo vivem em [`exemplo/pets.json`](exemplo/pets.json)
— copie, edite com os seus pets e rode `./bin/ara531 carteira meu.json`.

<p align="center"><img src="assets/print.png" alt="Print da carteirinha do Bento" width="820"></p>

## Gráfico

Gerado pelo próprio código (`./bin/ara531 grafico`), dias até cada reforço:

<p align="center"><img src="assets/grafico.svg" alt="Gráfico de reforços" width="820"></p>

## Como rodar

Requer Python 3.10+. Nada para instalar.

```console
./bin/ara531 demo                                   # exemplo offline, data fixa
./bin/ara531 carteira exemplo/pets.json             # sua carteirinha (hoje)
./bin/ara531 carteira exemplo/pets.json --data 2027-01-20
./bin/ara531 racao --peso 12.4 --especie cachorro --meses 33 --castrado
./bin/ara531 grafico assets/grafico.svg
./bin/ara531 serve                                  # http://127.0.0.1:5310
./bin/ara531 --version
```

Formato do JSON: lista em `pets` com `nome`, `especie` (`cachorro`/`gato`),
`raca`, `nascimento`, `peso_kg`, `castrado`, `vacinas`
(`nome`, `aplicada`, `reforco_meses` opcional), `vermifugo` e `antipulgas`.

## Interface web e API JSON

`serve` sobe só em `127.0.0.1:5310`:

| Rota | O que devolve |
|---|---|
| `GET /` | a carteirinha (abas por pet + calculadora de ração) |
| `GET /api/health` | `{"ok": true, "agente": "ara531", ...}` |
| `GET /api/demo` | análise completa do exemplo |
| `POST /api/racao` | `{peso_kg, especie, meses, castrado}` → estimativa |
| `POST /api/carteira` | `{pets: [...], data}` → análise da sua carteira |

## Testes

```console
make test     # unittest: datas, carteira, ração, gráfico, CLI e servidor
make demo
make grafico  # regenera assets/grafico.svg (byte a byte no CI)
make assets   # regenera print.png e demo.gif com PIL
make check    # testes + demo + diff do gráfico
```

## Privacidade

Tudo roda na sua máquina: nenhum dado de pet sai dela, nenhuma chamada de
rede externa, nenhuma dependência além da biblioteca padrão do Python.
O servidor escuta apenas em `127.0.0.1`.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [LICENSE](LICENSE).
