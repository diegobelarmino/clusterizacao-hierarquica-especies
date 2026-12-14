"""Clusterização hierárquica: linkages, cophenética, cortes e fusões."""

from __future__ import annotations

from typing import Final

import numpy as np
from scipy.cluster.hierarchy import cophenet, fcluster, linkage
from scipy.spatial.distance import pdist

METODOS: Final = ("ward", "complete", "average", "single")


def calcular_linkage(matriz: np.ndarray, metodo: str = "ward") -> np.ndarray:
    """Calcula o linkage (matriz de fusões) para o método escolhido."""
    if metodo not in METODOS:
        raise ValueError(f"Método inválido: {metodo!r}. Aceitos: {', '.join(METODOS)}.")
    if matriz.ndim != 2:
        raise ValueError("A matriz precisa ser 2-D.")
    return linkage(matriz, method=metodo, metric="euclidean")


def cophenetica(linkage_matriz: np.ndarray, matriz: np.ndarray) -> float:
    """Correlação cofenética: o quanto a árvore preserva as distâncias originais."""
    distancias = pdist(matriz, metric="euclidean")
    correlacao, _ = cophenet(linkage_matriz, distancias)
    return float(correlacao)


def cortar_em_k(linkage_matriz: np.ndarray, k: int) -> np.ndarray:
    """Corta a árvore para obter exatamente ``k`` clusters (1..k)."""
    if k < 1:
        raise ValueError("k precisa ser >= 1.")
    return fcluster(linkage_matriz, t=k, criterion="maxclust")


def cortar_por_distancia(linkage_matriz: np.ndarray, limiar: float) -> np.ndarray:
    """Corta a árvore num limiar de altura (distância de fusão)."""
    if limiar <= 0:
        raise ValueError("O limiar precisa ser > 0.")
    return fcluster(linkage_matriz, t=limiar, criterion="distance")


def altura_do_corte(linkage_matriz: np.ndarray, k: int) -> float:
    """Altura em que a árvore passa de ``k + 1`` para ``k`` clusters."""
    alturas = linkage_matriz[:, 2]
    posicoes = np.sort(alturas)[::-1]
    if k < 1 or k > len(posicoes):
        raise ValueError("k fora do intervalo possível para esta árvore.")
    return float(posicoes[k - 1])


def ultimas_fusoes(linkage_matriz: np.ndarray, quantidade: int = 10) -> list[dict[str, float]]:
    """Últimas fusões (mais altas), com a altura e o ganho em relação à anterior."""
    alturas = linkage_matriz[:, 2]
    ultimas = alturas[-quantidade:][::-1]
    fusoes = []
    anterior = None
    for posicao, altura in enumerate(ultimas, start=1):
        fusoes.append(
            {
                "ordem": posicao,
                "altura": float(altura),
                "salto": float(altura - anterior) if anterior is not None else 0.0,
            }
        )
        anterior = altura
    return fusoes


def tamanhos(rotulos: np.ndarray) -> dict[int, int]:
    """Quantidade de espécies por cluster, ordenado do maior para o menor."""
    valores, contagens = np.unique(rotulos, return_counts=True)
    pares = sorted(zip(valores.tolist(), contagens.tolist(), strict=True), key=lambda par: -par[1])
    return {int(valor): int(contagem) for valor, contagem in pares}
