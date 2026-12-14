"""Dataset de espécies fictícias: schema, validação e gerador sintético.

O dataset do desafio é fornecido pela Rocketseat. Como ele depende de download
autenticado, este módulo também gera um substituto sintético com a mesma estrutura
e, por construção, 12 ordens latentes — quatro acima do mínimo de 10 pedido no
enunciado.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Final

import numpy as np
import pandas as pd

COLUNAS_NUMERICAS: Final = (
    "body_mass_kg",
    "num_legs",
    "tail_length_cm",
    "eye_count",
    "avg_lifespan_years",
)
COLUNAS_BOOLEANAS: Final = ("has_wings", "nocturnal", "has_venom")
COLUNAS_CATEGORICAS: Final = ("diet_type", "skin_type", "social_behavior")

COLUNAS: Final = (
    "species_id",
    *COLUNAS_NUMERICAS,
    *COLUNAS_BOOLEANAS,
    *COLUNAS_CATEGORICAS,
)

DIETAS: Final = ("herbivore", "carnivore", "omnivore")
PELES: Final = ("fur", "scales", "feathers", "skin")
SOCIABILIDADE: Final = ("solitary", "pair-living", "group-living")

DOMINIOS: Final = {
    "diet_type": DIETAS,
    "skin_type": PELES,
    "social_behavior": SOCIABILIDADE,
}


class SchemaError(ValueError):
    """O arquivo não corresponde ao schema do desafio."""


def _validar_colunas(df: pd.DataFrame) -> None:
    faltando = [coluna for coluna in COLUNAS if coluna not in df.columns]
    if faltando:
        raise SchemaError(f"Colunas ausentes: {', '.join(faltando)}.")
    extras = [coluna for coluna in df.columns if coluna not in COLUNAS]
    if extras:
        raise SchemaError(f"Colunas inesperadas: {', '.join(extras)}.")


def _converter(df: pd.DataFrame) -> pd.DataFrame:
    convertido = df[list(COLUNAS)].copy()
    for coluna in COLUNAS_NUMERICAS:
        convertido[coluna] = pd.to_numeric(convertido[coluna], errors="raise")
    for coluna in ("num_legs", "eye_count"):
        convertido[coluna] = convertido[coluna].astype(int)
    for coluna in COLUNAS_BOOLEANAS:
        convertido[coluna] = convertido[coluna].astype(bool)
    for coluna in COLUNAS_CATEGORICAS:
        convertido[coluna] = convertido[coluna].astype(str).str.strip().str.casefold()
        invalidos = sorted(set(convertido[coluna]) - set(DOMINIOS[coluna]))
        if invalidos:
            raise SchemaError(
                f"Valores inválidos em {coluna}: {', '.join(invalidos)}. "
                f"Aceitos: {', '.join(DOMINIOS[coluna])}."
            )
    convertido["species_id"] = convertido["species_id"].astype(str).str.strip()
    return convertido


def _validar_valores(df: pd.DataFrame) -> None:
    if df.isna().any().any():
        colunas = ", ".join(df.columns[df.isna().any()].tolist())
        raise SchemaError(f"Valores ausentes em: {colunas}.")
    if df["species_id"].duplicated().any():
        repetidos = df["species_id"][df["species_id"].duplicated()].head(5).tolist()
        raise SchemaError(f"species_id duplicado: {', '.join(repetidos)}.")
    regras = {
        "body_mass_kg": (0, None),
        "tail_length_cm": (0, None),
        "avg_lifespan_years": (0, None),
        "num_legs": (0, None),
        "eye_count": (0, None),
    }
    for coluna, (minimo, maximo) in regras.items():
        if minimo is not None and (df[coluna] < minimo).any():
            raise SchemaError(f"{coluna} tem valor abaixo de {minimo}.")
        if maximo is not None and (df[coluna] > maximo).any():
            raise SchemaError(f"{coluna} tem valor acima de {maximo}.")


def validar(df: pd.DataFrame) -> pd.DataFrame:
    """Valida schema, tipos e domínios; devolve o ``DataFrame`` convertido."""
    _validar_colunas(df)
    convertido = _converter(df)
    _validar_valores(convertido)
    return convertido


def carregar(caminho: str | Path) -> pd.DataFrame:
    """Lê o CSV do desafio e valida o schema."""
    arquivo = Path(caminho)
    if not arquivo.exists():
        raise FileNotFoundError(f"Dataset não encontrado: {arquivo}")
    return validar(pd.read_csv(arquivo))


def salvar(df: pd.DataFrame, caminho: str | Path) -> Path:
    destino = Path(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(destino, index=False)
    return destino


@dataclass(frozen=True, slots=True)
class OrdemLatente:
    """Parâmetros de uma ordem fictícia usada para gerar o substituto sintético."""

    nome: str
    quantidade: int
    massa: tuple[float, float]
    pernas: tuple[int, ...]
    asas: float
    cauda: tuple[float, float]
    olhos: tuple[int, ...]
    noturno: float
    vida: tuple[float, float]
    veneno: float
    dieta: tuple[float, float, float]
    pele: tuple[float, float, float, float]
    social: tuple[float, float, float]


ORDENS: Final = (
    OrdemLatente(
        "Volantia minima",
        70,
        (0.02, 0.4),
        (2,),
        0.98,
        (2, 8),
        (2,),
        0.15,
        (2, 6),
        0.0,
        (0.1, 0.6, 0.3),
        (0.35, 0.0, 0.65, 0.0),
        (0.3, 0.3, 0.4),
    ),
    OrdemLatente(
        "Volantia magna",
        55,
        (0.5, 3.0),
        (2,),
        0.97,
        (0, 5),
        (2,),
        0.1,
        (8, 20),
        0.0,
        (0.2, 0.5, 0.3),
        (0.3, 0.0, 0.7, 0.0),
        (0.5, 0.3, 0.2),
    ),
    OrdemLatente(
        "Serpentia",
        65,
        (0.5, 8.0),
        (0,),
        0.0,
        (30, 120),
        (2,),
        0.45,
        (5, 15),
        0.4,
        (0.0, 0.95, 0.05),
        (0.0, 0.95, 0.0, 0.05),
        (0.8, 0.15, 0.05),
    ),
    OrdemLatente(
        "Megaherbivora",
        45,
        (200.0, 2000.0),
        (4,),
        0.0,
        (20, 80),
        (2,),
        0.05,
        (30, 60),
        0.0,
        (0.95, 0.02, 0.03),
        (0.6, 0.05, 0.0, 0.35),
        (0.2, 0.2, 0.6),
    ),
    OrdemLatente(
        "Microherbivora",
        60,
        (0.3, 3.0),
        (4,),
        0.0,
        (3, 12),
        (2,),
        0.2,
        (2, 8),
        0.0,
        (0.9, 0.03, 0.07),
        (0.9, 0.0, 0.0, 0.1),
        (0.25, 0.2, 0.55),
    ),
    OrdemLatente(
        "Raptoria",
        50,
        (0.5, 6.0),
        (2,),
        0.6,
        (8, 30),
        (2,),
        0.15,
        (8, 25),
        0.05,
        (0.02, 0.9, 0.08),
        (0.25, 0.0, 0.7, 0.05),
        (0.55, 0.35, 0.1),
    ),
    OrdemLatente(
        "Nocturna",
        40,
        (0.05, 0.5),
        (2,),
        0.95,
        (3, 10),
        (2,),
        0.92,
        (10, 30),
        0.0,
        (0.15, 0.45, 0.4),
        (0.85, 0.0, 0.1, 0.05),
        (0.6, 0.25, 0.15),
    ),
    OrdemLatente(
        "Hexapoda gigas",
        55,
        (0.1, 2.0),
        (6,),
        0.1,
        (0, 6),
        (4,),
        0.5,
        (3, 12),
        0.3,
        (0.15, 0.55, 0.3),
        (0.15, 0.75, 0.0, 0.1),
        (0.5, 0.2, 0.3),
    ),
    OrdemLatente(
        "Hexapoda nana",
        60,
        (0.001, 0.05),
        (6,),
        0.05,
        (0, 2),
        (4,),
        0.4,
        (1, 3),
        0.2,
        (0.2, 0.5, 0.3),
        (0.1, 0.8, 0.0, 0.1),
        (0.45, 0.25, 0.3),
    ),
    OrdemLatente(
        "Aquatilia",
        50,
        (1.0, 50.0),
        (0,),
        0.0,
        (10, 40),
        (2,),
        0.3,
        (5, 20),
        0.1,
        (0.15, 0.55, 0.3),
        (0.05, 0.65, 0.0, 0.3),
        (0.3, 0.25, 0.45),
    ),
    OrdemLatente(
        "Fossoria",
        50,
        (0.05, 0.6),
        (4,),
        0.0,
        (1, 4),
        (0,),
        0.6,
        (3, 10),
        0.05,
        (0.1, 0.6, 0.3),
        (0.9, 0.0, 0.0, 0.1),
        (0.75, 0.2, 0.05),
    ),
    OrdemLatente(
        "Omnivora socialis",
        60,
        (20.0, 70.0),
        (2,),
        0.0,
        (5, 20),
        (2,),
        0.1,
        (20, 40),
        0.02,
        (0.2, 0.2, 0.6),
        (0.95, 0.0, 0.0, 0.05),
        (0.05, 0.25, 0.7),
    ),
)


def _amostra_log_normal(rng: np.random.Generator, faixa: tuple[float, float], n: int) -> np.ndarray:
    """Amostra valores positivos concentrados dentro da faixa do grupo."""
    minimo, maximo = faixa
    # Faixas que começam em zero (ex.: cauda de 0 a 5 cm) não podem ir para o log.
    piso = max(minimo, 0.01)
    centro = max(np.sqrt(piso * max(maximo, piso)), 0.01)
    sigma = 0.22
    valores = rng.lognormal(mean=np.log(centro), sigma=sigma, size=n)
    return np.clip(valores, minimo, maximo)


def _escolher(rng: np.random.Generator, pesos: tuple[float, ...], n: int) -> np.ndarray:
    probabilidades = np.asarray(pesos, dtype=float)
    return rng.choice(len(pesos), size=n, p=probabilidades / probabilidades.sum())


def gerar_dataset(
    quantidade: int = 600, semente: int = 42, ruido: float = 0.05
) -> tuple[pd.DataFrame, pd.Series]:
    """Gera um dataset sintético com 12 ordens latentes.

    ``ruido`` é a probabilidade de um traço categórico "escapar" do padrão da
    ordem, o que cria sobreposição realista entre os grupos.
    """
    if quantidade < len(ORDENS):
        raise ValueError(f"quantidade precisa ser >= {len(ORDENS)}.")
    rng = np.random.default_rng(semente)

    total_previsto = sum(ordem.quantidade for ordem in ORDENS)
    registros: list[dict[str, object]] = []
    rotulos: list[str] = []

    for ordem in ORDENS:
        n = max(1, round(quantidade * ordem.quantidade / total_previsto))
        massa = _amostra_log_normal(rng, ordem.massa, n)
        cauda = _amostra_log_normal(rng, ordem.cauda, n) if ordem.cauda[1] > 0 else np.zeros(n)
        vida = _amostra_log_normal(rng, ordem.vida, n)
        pernas = rng.choice(ordem.pernas, size=n)
        olhos = rng.choice(ordem.olhos, size=n)
        asas = rng.random(n) < ordem.asas
        noturno = rng.random(n) < ordem.noturno
        veneno = rng.random(n) < ordem.veneno
        dieta = _escolher(rng, ordem.dieta, n)
        pele = _escolher(rng, ordem.pele, n)
        social = _escolher(rng, ordem.social, n)

        for i in range(n):
            registros.append(
                {
                    "species_id": None,
                    "body_mass_kg": round(float(massa[i]), 4),
                    "num_legs": int(pernas[i]),
                    "has_wings": bool(asas[i]),
                    "tail_length_cm": round(float(cauda[i]), 2),
                    "eye_count": int(olhos[i]),
                    "nocturnal": bool(noturno[i]),
                    "avg_lifespan_years": round(float(vida[i]), 2),
                    "has_venom": bool(veneno[i]),
                    "diet_type": DIETAS[dieta[i]],
                    "skin_type": PELES[pele[i]],
                    "social_behavior": SOCIABILIDADE[social[i]],
                }
            )
            rotulos.append(ordem.nome)

    df = pd.DataFrame(registros)

    # Ruído: alguns traços categóricos escapam do padrão da ordem.
    for coluna, dominio in DOMINIOS.items():
        mascarar = rng.random(len(df)) < ruido
        df.loc[mascarar, coluna] = rng.choice(dominio, size=int(mascarar.sum()))
    for coluna in ("nocturnal", "has_venom", "has_wings"):
        mascarar = rng.random(len(df)) < ruido / 2
        df.loc[mascarar, coluna] = ~df.loc[mascarar, coluna].astype(bool)
    mascarar = rng.random(len(df)) < ruido / 2
    df.loc[mascarar, "num_legs"] = rng.choice([0, 2, 4, 6], size=int(mascarar.sum()))

    # Embaralha para o id não vazar a ordem latente.
    ordem_final = rng.permutation(len(df))
    df = df.iloc[ordem_final].reset_index(drop=True)
    rotulos_serie = pd.Series(rotulos, name="ordem_latente")
    rotulos_serie = rotulos_serie.iloc[ordem_final].reset_index(drop=True)
    df["species_id"] = [f"SP{numero:03d}" for numero in range(1, len(df) + 1)]

    return validar(df), rotulos_serie
