"""CLI do ARA 531 — Pets."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from .core import VERSAO, analisar, carregar, demo, grafico_svg, racao_diaria
from .server import PORTA, servir

AJUDA = """ARA 531 · Pets — carteirinha de vacinação local e privada

Uso: ara531 <comando> [opções]
  demo                      carteirinha de exemplo (data fixa, offline)
  carteira [arquivo.json] [--data AAAA-MM-DD]
                            analisa seu JSON de pets (padrão: exemplo embutido)
  racao --peso KG --especie cachorro|gato --meses N [--castrado]
                            estimativa de ração seca e água por dia
  grafico [arquivo.svg]     gráfico SVG dos reforços (padrão assets/grafico.svg)
  serve [--porta N]         interface web em 127.0.0.1 (padrão 5310)
  --version | --help
"""


def _imprimir(r: dict) -> None:
    print(f"ARA 531 · Pets — carteirinha em {r['data']}")
    for p in r["pets"]:
        print(f"\n{p['nome']} ({p['especie']}, {p['raca']}) — {p['idade']}, "
              f"{p['peso_kg']} kg, carteira {p['completude_pct']}%")
        for v in p["vacinas"] + p["cuidados"]:
            print(f"  {v['nome']:<14} aplicada {v['aplicada']}  reforço {v['proxima']}  "
                  f"({v['dias']:+d} d, {v['estado']})")
        if p["faltando"]:
            print(f"  sem registro: {', '.join(p['faltando'])}")
        rc = p["racao"]
        print(f"  ração ≈ {rc['gramas_dia']} g/dia ({rc['refeicoes']}×{rc['por_refeicao_g']} g), "
              f"água ≈ {rc['agua_ml_dia']} ml/dia")
    if r["alertas"]:
        print("\nAlertas:")
        for a in r["alertas"]:
            print(f"  {a['pet']} · {a['item']}: {a['estado']} ({a['dias']:+d} d, {a['proxima']})")
    print("\nNão substitui o veterinário.")


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("--help", "-h", "help"):
        print(AJUDA)
        return 0
    if argv[0] in ("--version", "-V"):
        print(f"ara531 {VERSAO}")
        return 0
    comando, resto = argv[0], argv[1:]
    try:
        if comando == "demo":
            _imprimir(demo())
        elif comando == "carteira":
            parser = argparse.ArgumentParser(prog="ara531 carteira")
            parser.add_argument("arquivo", nargs="?")
            parser.add_argument("--data")
            args = parser.parse_args(resto)
            hoje = date.fromisoformat(args.data) if args.data else date.today()
            if args.arquivo:
                pets = carregar(Path(args.arquivo).read_text(encoding="utf-8"))
                _imprimir(analisar(pets, hoje))
            else:
                _imprimir(demo())
        elif comando == "racao":
            parser = argparse.ArgumentParser(prog="ara531 racao")
            parser.add_argument("--peso", type=float, required=True)
            parser.add_argument("--especie", required=True)
            parser.add_argument("--meses", type=int, required=True)
            parser.add_argument("--castrado", action="store_true")
            args = parser.parse_args(resto)
            r = racao_diaria(args.peso, args.especie, args.meses, args.castrado)
            print(f"Ração ≈ {r['gramas_dia']} g/dia em {r['refeicoes']} refeições "
                  f"de {r['por_refeicao_g']} g (fase {r['fase']}, "
                  f"{r['percentual_peso']}% do peso); água ≈ {r['agua_ml_dia']} ml/dia.")
            print("Estimativa: siga o rótulo da ração e o veterinário.")
        elif comando == "grafico":
            destino = Path(resto[0]) if resto else Path("assets/grafico.svg")
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(grafico_svg(), encoding="utf-8")
            print(f"gráfico gravado em {destino}")
        elif comando == "serve":
            parser = argparse.ArgumentParser(prog="ara531 serve")
            parser.add_argument("--porta", type=int, default=PORTA)
            servir(parser.parse_args(resto).porta)
        else:
            print(f"comando desconhecido: {comando}\n{AJUDA}", file=sys.stderr)
            return 2
    except (ValueError, KeyError, OSError) as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1
    return 0
