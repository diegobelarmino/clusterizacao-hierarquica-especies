"""Nomeação taxonômica dos clusters a partir dos traços dominantes.

Os nomes são rótulos didáticos ("ordens" fictícias), não taxonomia real: o
objetivo é tornar o dendrograma legível, como se cada ramo recebesse um nome.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import pandas as pd


@dataclass(frozen=True, slots=True)
class Regra:
    nome: str
    descricao: str
    condicao: Callable[[dict[str, Any]], bool]


def _traços(linha: pd.Series) -> dict[str, Any]:
    return {
        "asas": float(linha["pct_has_wings"]),
        "noturno": float(linha["pct_nocturnal"]),
        "veneno": float(linha["pct_has_venom"]),
        "pernas": int(round(float(linha["num_legs"]))),
        "olhos": int(round(float(linha["eye_count"]))),
        "massa": float(linha["body_mass_kg"]),
        "dieta": str(linha["diet_type"]),
        "pele": str(linha["skin_type"]),
        "social": str(linha["social_behavior"]),
    }


REGRAS: tuple[Regra, ...] = (
    Regra(
        "Noctivolantia",
        "maioria com asas e hábito noturno",
        lambda t: t["asas"] >= 60 and t["noturno"] >= 60,
    ),
    Regra("Volantia", "maioria com asas", lambda t: t["asas"] >= 60),
    Regra(
        "Serpentia",
        "sem membros e cobertura de escamas",
        lambda t: t["pernas"] == 0 and t["pele"] == "scales",
    ),
    Regra(
        "Aquatilia",
        "sem membros e pele lisa",
        lambda t: t["pernas"] == 0 and t["pele"] == "skin",
    ),
    Regra("Vermiformia", "sem membros", lambda t: t["pernas"] == 0),
    Regra(
        "Hexapoda nana",
        "seis membros e massa corporal mínima",
        lambda t: t["pernas"] >= 5 and t["massa"] < 0.1,
    ),
    Regra("Hexapoda", "seis membros", lambda t: t["pernas"] >= 5),
    Regra("Fossoria", "ausência de olhos", lambda t: t["olhos"] == 0),
    Regra(
        "Megaherbivora",
        "massa corporal alta e dieta herbívora",
        lambda t: t["massa"] >= 100 and t["dieta"] == "herbivore",
    ),
    Regra("Titania", "massa corporal alta", lambda t: t["massa"] >= 100),
    Regra("Venefica", "presença de veneno", lambda t: t["veneno"] >= 30),
    Regra(
        "Socialis",
        "vida em grupo com dieta onívora",
        lambda t: t["social"] == "group-living" and t["dieta"] == "omnivore",
    ),
    Regra("Carnivora", "dieta carnívora", lambda t: t["dieta"] == "carnivore"),
    Regra("Gregaria", "vida em grupo", lambda t: t["social"] == "group-living"),
    Regra("Herbivora", "dieta herbívora", lambda t: t["dieta"] == "herbivore"),
    Regra("Omnivora", "dieta onívora", lambda t: True),
)


def _justificativa(t: dict[str, Any], linha: pd.Series) -> str:
    purezas = {
        coluna: float(linha[f"pureza_{coluna}"])
        for coluna in ("diet_type", "skin_type", "social_behavior")
    }
    return (
        f"{t['pernas']} membros; {t['asas']:.0f}% com asas; "
        f"massa mediana de {t['massa']:.2f} kg; "
        f"dieta {t['dieta']} ({purezas['diet_type']:.0f}% do grupo); "
        f"pele {t['pele']} ({purezas['skin_type']:.0f}%); "
        f"{t['social']} ({purezas['social_behavior']:.0f}%); "
        f"{t['noturno']:.0f}% noturno; {t['veneno']:.0f}% venenoso"
    )


def nomear(perfis: pd.DataFrame) -> pd.DataFrame:
    """Atribui um nome de ordem a cada cluster, garantindo unicidade."""
    usados: dict[str, int] = {}
    linhas = []
    for _, linha in perfis.iterrows():
        traços = _traços(linha)
        regra = next(regra for regra in REGRAS if regra.condicao(traços))
        nome = regra.nome
        if nome in usados:
            usados[nome] += 1
            nome = f"{nome} {usados[nome]}"
        else:
            usados[nome] = 1
        linhas.append(
            {
                "cluster": int(linha["cluster"]),
                "nome": nome,
                "regra": regra.descricao,
                "justificativa": _justificativa(traços, linha),
            }
        )
    return pd.DataFrame(linhas)


def renomear_rotulos(rotulos: Any, nomes: pd.DataFrame) -> pd.Series:
    """Troca o número do cluster pelo nome da ordem."""
    mapa = dict(zip(nomes["cluster"], nomes["nome"], strict=True))
    return pd.Series(rotulos).map(mapa).rename("ordem_sugerida")
