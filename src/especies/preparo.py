"""Pré-processamento: matriz de atributos para a clusterização hierárquica."""

from __future__ import annotations

from typing import Final

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

from .dados import (
    COLUNAS_BOOLEANAS,
    COLUNAS_CATEGORICAS,
    COLUNAS_NUMERICAS,
    DOMINIOS,
)

DUMMIES: Final = tuple(
    f"{coluna}={valor}" for coluna in COLUNAS_CATEGORICAS for valor in DOMINIOS[coluna]
)


def dummies(df: pd.DataFrame) -> pd.DataFrame:
    """One-hot estável: sempre as mesmas colunas, mesmo que uma categoria falte."""
    codificado = pd.get_dummies(df[list(COLUNAS_CATEGORICAS)], prefix_sep="=", dtype=float)
    return codificado.reindex(columns=list(DUMMIES), fill_value=0.0)


def matriz(df: pd.DataFrame) -> tuple[np.ndarray, list[str]]:
    """Devolve a matriz usada na clusterização e os nomes das colunas.

    Numéricas são padronizadas (z-score); booleanas e one-hot entram como 0/1.
    A padronização evita que ``body_mass_kg`` (centenas) domine a distância
    euclidiana de ``eye_count`` (0 a 4).
    """
    numericas = df[list(COLUNAS_NUMERICAS)].to_numpy(dtype=float)
    padronizadas = StandardScaler().fit_transform(numericas)
    booleanas = df[list(COLUNAS_BOOLEANAS)].astype(float).to_numpy()
    categoricas = dummies(df).to_numpy(dtype=float)
    matriz_final = np.hstack([padronizadas, booleanas, categoricas])
    nomes = [*COLUNAS_NUMERICAS, *COLUNAS_BOOLEANAS, *DUMMIES]
    return matriz_final, nomes


def descrever(df: pd.DataFrame) -> pd.DataFrame:
    """Tabela de tipos, faltantes, mínimo, máximo e média por coluna."""
    linhas = []
    for coluna in df.columns:
        serie = df[coluna]
        linha = {
            "coluna": coluna,
            "tipo": str(serie.dtype),
            "faltantes": int(serie.isna().sum()),
            "unicos": int(serie.nunique()),
        }
        if coluna in COLUNAS_NUMERICAS:
            linha |= {
                "minimo": float(serie.min()),
                "media": float(serie.mean()),
                "maximo": float(serie.max()),
            }
        else:
            linha |= {"minimo": None, "media": None, "maximo": None}
        linhas.append(linha)
    return pd.DataFrame(linhas)
