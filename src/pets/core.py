"""Núcleo do ARA 531 — Pets.

Carteirinha local de vacinação, rotina e ração. Tudo determinístico,
só biblioteca padrão, sem rede. NÃO substitui veterinário: intervalos
são os reforços usuais cadastrados pelo tutor e podem ser editados.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date, timedelta

VERSAO = "1.0.0"
DATA_DEMO = date(2026, 12, 15)

# Reforço usual (meses) por vacina — editável no JSON de cada pet.
VACINAS = {
    "cachorro": {"V10": 12, "Antirrábica": 12, "Giárdia": 12, "Gripe canina": 12},
    "gato": {"V5": 12, "Antirrábica": 12, "FeLV": 12},
}
VERMIFUGO_MESES = 3
ANTIPULGAS_MESES = 1


def somar_meses(d: date, meses: int) -> date:
    total = (d.year * 12 + d.month - 1) + meses
    ano, mes = divmod(total, 12)
    mes += 1
    # último dia do mês destino
    if mes == 12:
        ultimo = date(ano, 12, 31)
    else:
        ultimo = date(ano, mes + 1, 1) - timedelta(days=1)
    return date(ano, mes, min(d.day, ultimo.day))


def idade_texto(nascimento: date, hoje: date) -> str:
    if hoje < nascimento:
        raise ValueError("nascimento no futuro")
    anos = hoje.year - nascimento.year
    meses = hoje.month - nascimento.month
    if hoje.day < nascimento.day:
        meses -= 1
    if meses < 0:
        anos -= 1
        meses += 12
    if anos == 0:
        return f"{meses} {'mês' if meses == 1 else 'meses'}"
    return f"{anos} {'ano' if anos == 1 else 'anos'} e {meses} {'mês' if meses == 1 else 'meses'}"


def idade_meses(nascimento: date, hoje: date) -> int:
    m = (hoje.year - nascimento.year) * 12 + hoje.month - nascimento.month
    if hoje.day < nascimento.day:
        m -= 1
    return max(0, m)


@dataclass
class Registro:
    nome: str
    aplicada: date
    reforco_meses: int

    def proxima(self) -> date:
        return somar_meses(self.aplicada, self.reforco_meses)

    def situacao(self, hoje: date) -> dict:
        prox = self.proxima()
        dias = (prox - hoje).days
        if dias < 0:
            estado = "vencida"
        elif dias <= 30:
            estado = "vence em breve"
        else:
            estado = "em dia"
        return {"nome": self.nome, "aplicada": self.aplicada.isoformat(),
                "proxima": prox.isoformat(), "dias": dias, "estado": estado}


@dataclass
class Pet:
    nome: str
    especie: str
    raca: str
    nascimento: date
    peso_kg: float
    castrado: bool = False
    vacinas: list = field(default_factory=list)
    vermifugo: date | None = None
    antipulgas: date | None = None

    def __post_init__(self):
        if self.especie not in VACINAS:
            raise ValueError(f"espécie desconhecida: {self.especie} (use cachorro ou gato)")
        if self.peso_kg <= 0:
            raise ValueError("peso deve ser positivo")


def pet_de_dict(d: dict) -> Pet:
    vacinas = []
    for v in d.get("vacinas", []):
        padrao = VACINAS[d["especie"]].get(v["nome"], 12)
        vacinas.append(Registro(v["nome"], date.fromisoformat(v["aplicada"]),
                                int(v.get("reforco_meses", padrao))))
    return Pet(
        nome=d["nome"], especie=d["especie"], raca=d.get("raca", "SRD"),
        nascimento=date.fromisoformat(d["nascimento"]), peso_kg=float(d["peso_kg"]),
        castrado=bool(d.get("castrado", False)), vacinas=vacinas,
        vermifugo=date.fromisoformat(d["vermifugo"]) if d.get("vermifugo") else None,
        antipulgas=date.fromisoformat(d["antipulgas"]) if d.get("antipulgas") else None,
    )


def carregar(texto: str) -> list[Pet]:
    dados = json.loads(texto)
    lista = dados["pets"] if isinstance(dados, dict) else dados
    return [pet_de_dict(d) for d in lista]


def racao_diaria(peso_kg: float, especie: str, meses: int, castrado: bool) -> dict:
    """Estimativa de ração seca (g/dia) por % do peso corporal.

    Faixas usuais de manutenção; o rótulo da ração e o veterinário mandam.
    """
    if peso_kg <= 0:
        raise ValueError("peso deve ser positivo")
    if especie not in VACINAS:
        raise ValueError(f"espécie desconhecida: {especie}")
    if meses < 12:
        pct = 4.0 if especie == "cachorro" else 3.5   # filhote em crescimento
        fase = "filhote"
    elif meses >= 96:
        pct = 1.8
        fase = "sênior"
    else:
        pct = 2.2 if especie == "cachorro" else 2.0
        fase = "adulto"
    if castrado and fase != "filhote":
        pct *= 0.9
    gramas = round(peso_kg * 1000 * pct / 100)
    refeicoes = 3 if meses < 6 else 2
    return {"gramas_dia": gramas, "por_refeicao_g": round(gramas / refeicoes),
            "refeicoes": refeicoes, "percentual_peso": round(pct, 2), "fase": fase,
            "agua_ml_dia": round(peso_kg * 55)}


def analisar_pet(pet: Pet, hoje: date) -> dict:
    vacinas = sorted((v.situacao(hoje) for v in pet.vacinas), key=lambda s: s["dias"])
    cuidados = []
    for rotulo, quando, meses in (("Vermífugo", pet.vermifugo, VERMIFUGO_MESES),
                                  ("Antipulgas", pet.antipulgas, ANTIPULGAS_MESES)):
        if quando:
            cuidados.append(Registro(rotulo, quando, meses).situacao(hoje))
    esperadas = set(VACINAS[pet.especie])
    registradas = {v.nome for v in pet.vacinas}
    faltando = sorted(esperadas - registradas)
    vencidas = [v["nome"] for v in vacinas if v["estado"] == "vencida"]
    em_dia = sum(1 for v in vacinas if v["estado"] != "vencida")
    completude = round(100 * em_dia / len(esperadas)) if esperadas else 0
    meses = idade_meses(pet.nascimento, hoje)
    return {
        "nome": pet.nome, "especie": pet.especie, "raca": pet.raca,
        "nascimento": pet.nascimento.isoformat(), "peso_kg": pet.peso_kg,
        "castrado": pet.castrado, "idade": idade_texto(pet.nascimento, hoje),
        "idade_meses": meses, "vacinas": vacinas, "cuidados": cuidados,
        "faltando": faltando, "vencidas": vencidas,
        "completude_pct": completude,
        "racao": racao_diaria(pet.peso_kg, pet.especie, meses, pet.castrado),
    }


def analisar(pets: list[Pet], hoje: date) -> dict:
    analises = [analisar_pet(p, hoje) for p in pets]
    alertas = []
    for a in analises:
        for v in a["vacinas"] + a["cuidados"]:
            if v["estado"] != "em dia":
                alertas.append({"pet": a["nome"], "item": v["nome"],
                                "estado": v["estado"], "dias": v["dias"],
                                "proxima": v["proxima"]})
    alertas.sort(key=lambda x: x["dias"])
    return {"data": hoje.isoformat(), "pets": analises, "alertas": alertas,
            "total_pets": len(analises),
            "peso_total_kg": round(sum(a["peso_kg"] for a in analises), 1)}


EXEMPLO_JSON = """{
  "pets": [
    {"nome": "Bento", "especie": "cachorro", "raca": "Vira-lata caramelo",
     "nascimento": "2024-03-10", "peso_kg": 12.4, "castrado": true,
     "vacinas": [
       {"nome": "V10", "aplicada": "2026-01-20"},
       {"nome": "Antirrábica", "aplicada": "2026-01-20"},
       {"nome": "Giárdia", "aplicada": "2025-11-02"},
       {"nome": "Gripe canina", "aplicada": "2025-12-28"}],
     "vermifugo": "2026-10-05", "antipulgas": "2026-11-18"},
    {"nome": "Luna", "especie": "gato", "raca": "SRD tigrada",
     "nascimento": "2025-06-01", "peso_kg": 3.8, "castrado": true,
     "vacinas": [
       {"nome": "V5", "aplicada": "2026-06-10"},
       {"nome": "Antirrábica", "aplicada": "2025-09-15"}],
     "vermifugo": "2026-09-20", "antipulgas": "2026-12-01"}
  ]
}
"""


def demo() -> dict:
    return analisar(carregar(EXEMPLO_JSON), DATA_DEMO)


def grafico_svg(resultado: dict | None = None) -> str:
    r = resultado or demo()
    itens = []
    for a in r["pets"]:
        for v in a["vacinas"]:
            itens.append((f"{a['nome']} · {v['nome']}", v["dias"]))
    itens.sort(key=lambda x: x[1])
    largura, altura = 820, 90 + 44 * len(itens)
    maximo = max([abs(d) for _, d in itens] + [30])
    linhas = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
        f'viewBox="0 0 {largura} {altura}" font-family="Georgia, serif">',
        f'<rect width="{largura}" height="{altura}" fill="#fdf6e3"/>',
        '<text x="30" y="42" font-size="24" fill="#5b3a1e">ARA 531 · Pets — dias até o reforço</text>',
        f'<text x="30" y="66" font-size="14" fill="#8a6d4b">carteirinha em {r["data"]} · barra para a esquerda = vencida</text>',
    ]
    zero = 430
    linhas.append(f'<line x1="{zero}" y1="80" x2="{zero}" y2="{altura - 16}" stroke="#5b3a1e" stroke-width="2"/>')
    for i, (rotulo, dias) in enumerate(itens):
        y = 96 + i * 44
        comp = round(330 * abs(dias) / maximo)
        cor = "#b3402e" if dias < 0 else ("#d9932c" if dias <= 30 else "#4d7c4d")
        x = zero - comp if dias < 0 else zero
        linhas.append(f'<text x="30" y="{y + 16}" font-size="15" fill="#3c2a18">{rotulo}</text>')
        linhas.append(f'<rect x="{x}" y="{y}" width="{max(comp, 3)}" height="20" rx="4" fill="{cor}"/>')
        tx = zero - comp - 8 if dias < 0 else zero + comp + 8
        ancora = "end" if dias < 0 else "start"
        linhas.append(f'<text x="{tx}" y="{y + 16}" font-size="14" text-anchor="{ancora}" fill="#3c2a18">{dias} d</text>')
    linhas.append("</svg>")
    return "\n".join(linhas) + "\n"
