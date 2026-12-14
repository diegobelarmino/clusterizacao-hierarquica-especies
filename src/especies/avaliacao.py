"""Avaliação dos agrupamentos e comparação entre métodos de linkage."""

from __future__ import annotations

from typing import Final

import numpy as np
import pandas as pd
from sklearn.metrics import (
    adjusted_rand_score,
    calinski_harabasz_score,
    davies_bouldin_score,
    normalized_mutual_info_score,
    silhouette_score,
)

from .hierarquica import METODOS, altura_do_corte, calcular_linkage, cophenetica, cortar_em_k

K_PADRAO: Final = 10


def metricas(matriz: np.ndarray, rotulos: np.ndarray) -> dict[str, float]:
    """Silhueta, Calinski-Harabasz e Davies-Bouldin para um conjunto de rótulos."""
    clusters = int(len(set(np.asarray(rotulos).tolist())))
    if clusters < 2:
        raise ValueError("São necessários pelo menos dois clusters para avaliar.")
    return {
        "clusters": float(clusters),
        "silhueta": float(silhouette_score(matriz, rotulos)),
        "calinski_harabasz": float(calinski_harabasz_score(matriz, rotulos)),
        "davies_bouldin": float(davies_bouldin_score(matriz, rotulos)),
    }


def comparar_linkages(
    matriz: np.ndarray, k: int = K_PADRAO, metodos: tuple[str, ...] = METODOS
) -> pd.DataFrame:
    """Roda todos os linkages e devolve cophenética + métricas com o mesmo ``k``."""
    linhas = []
    for metodo in metodos:
        arvore = calcular_linkage(matriz, metodo)
        rotulos = cortar_em_k(arvore, k)
        linha = {"metodo": metodo, "cophenetica": cophenetica(arvore, matriz)}
        linha |= metricas(matriz, rotulos)
        linhas.append(linha)
    return pd.DataFrame(linhas).sort_values("cophenetica", ascending=False).reset_index(drop=True)


def varredura_k(
    matriz: np.ndarray,
    arvore: np.ndarray,
    ks: range | list[int],
    referencia: pd.Series | None = None,
) -> pd.DataFrame:
    """Avalia vários cortes (k) na mesma árvore.

    Quando a referência (ordem latente) existe, inclui ARI e NMI por k — só é
    possível com o dataset sintético.
    """
    linhas = []
    for k in ks:
        rotulos = cortar_em_k(arvore, k)
        linha = {"k": int(k)}
        linha |= metricas(matriz, rotulos)
        linha["altura_corte"] = altura_do_corte(arvore, k)
        if referencia is not None:
            linha |= concordancia(rotulos, referencia)
        linhas.append(linha)
    return pd.DataFrame(linhas)


def concordancia(rotulos: np.ndarray, referencia: pd.Series) -> dict[str, float]:
    """ARI e NMI contra a ordem latente — só existe quando o dataset é o sintético."""
    if len(rotulos) != len(referencia):
        raise ValueError("Rótulos e referência precisam ter o mesmo tamanho.")
    return {
        "ari": float(adjusted_rand_score(referencia, rotulos)),
        "nmi": float(normalized_mutual_info_score(referencia, rotulos)),
    }


def comparar_divisivo(matriz: np.ndarray, k: int = K_PADRAO) -> dict[str, float]:
    """Clusterização hierárquica divisiva (BisectingKMeans) com o mesmo k.

    A resolução oficial compara aglomerativo com divisivo; reproduzimos a
    comparação para mostrar que o recorte em k=10 não depende do método.
    """
    from sklearn.cluster import BisectingKMeans

    modelo = BisectingKMeans(n_clusters=k, random_state=42, n_init=10)
    rotulos = modelo.fit_predict(matriz)
    resultado = {"metodo": "divisivo", "clusters": float(k)}
    resultado |= metricas(matriz, rotulos)
    return resultado


def silhueta_por_cluster(matriz: np.ndarray, rotulos: np.ndarray) -> pd.DataFrame:
    """Silhueta média de cada cluster (com o valor de cada amostra)."""
    from sklearn.metrics import silhouette_samples

    amostras = silhouette_samples(matriz, rotulos)
    tabela = pd.DataFrame({"cluster": rotulos, "silhueta": amostras})
    agrupado = (
        tabela.groupby("cluster")["silhueta"]
        .agg(["mean", "min", "max", "count"])
        .reset_index()
        .rename(columns={"mean": "media", "min": "minimo", "max": "maximo", "count": "n"})
    )
    return agrupado.sort_values("media", ascending=False).reset_index(drop=True)
