"""Perfis dos clusters: médias, frequências e traços marcantes."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .dados import COLUNAS_BOOLEANAS, COLUNAS_CATEGORICAS, COLUNAS_NUMERICAS


def perfis(df: pd.DataFrame, rotulos: np.ndarray) -> pd.DataFrame:
    """Uma linha por cluster: tamanho, médias, % de traços e moda das categorias."""
    trabalho = df.copy()
    trabalho["cluster"] = rotulos
    linhas = []
    for cluster, grupo in trabalho.groupby("cluster", sort=True):
        linha: dict[str, object] = {"cluster": int(cluster), "n": int(len(grupo))}
        for coluna in COLUNAS_NUMERICAS:
            linha[coluna] = float(grupo[coluna].mean())
        for coluna in COLUNAS_BOOLEANAS:
            linha[f"pct_{coluna}"] = float(grupo[coluna].mean() * 100)
        for coluna in COLUNAS_CATEGORICAS:
            moda = str(grupo[coluna].mode().iloc[0])
            linha[coluna] = moda
            linha[f"pureza_{coluna}"] = float((grupo[coluna] == moda).mean() * 100)
        linhas.append(linha)
    return pd.DataFrame(linhas).sort_values("cluster").reset_index(drop=True)


def z_scores(tabela: pd.DataFrame) -> pd.DataFrame:
    """Padroniza as colunas numéricas e de frequência para o heatmap."""
    colunas = [*COLUNAS_NUMERICAS, *[f"pct_{coluna}" for coluna in COLUNAS_BOOLEANAS]]
    valores = tabela[colunas].to_numpy(dtype=float)
    desvio = valores.std(axis=0)
    desvio[desvio == 0] = 1.0
    padronizado = (valores - valores.mean(axis=0)) / desvio
    return pd.DataFrame(padronizado, columns=colunas, index=tabela["cluster"])


def tracos_marcantes(tabela: pd.DataFrame, limite: int = 4) -> dict[int, list[str]]:
    """Os traços que mais afastam cada cluster da média geral."""
    z = z_scores(tabela)
    resultado: dict[int, list[str]] = {}
    for cluster in z.index:
        linha = z.loc[cluster].sort_values(key=np.abs, ascending=False)
        resultado[int(cluster)] = [str(coluna) for coluna in linha.index[:limite]]
    return resultado
