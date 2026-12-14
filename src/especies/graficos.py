"""Figuras do relatório: dendrogramas, heatmap, PCA, silhueta e distribuições."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402
from scipy.cluster.hierarchy import dendrogram  # noqa: E402
from sklearn.decomposition import PCA  # noqa: E402

from .dados import COLUNAS_BOOLEANAS, COLUNAS_CATEGORICAS, COLUNAS_NUMERICAS  # noqa: E402
from .hierarquica import altura_do_corte  # noqa: E402

PALETA = "viridis"


def _salvar(fig: plt.Figure, caminho: Path) -> Path:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(caminho, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return caminho


def correlacao(df: pd.DataFrame, caminho: Path) -> Path:
    """Matriz de correlação de Pearson entre variáveis numéricas e booleanas."""
    colunas = [*COLUNAS_NUMERICAS, *COLUNAS_BOOLEANAS]
    tabela = df[colunas].astype(float).corr()
    fig, ax = plt.subplots(figsize=(9, 7))
    sns.heatmap(
        tabela,
        annot=True,
        fmt=".2f",
        cmap="RdBu_r",
        center=0,
        vmin=-1,
        vmax=1,
        linewidths=0.4,
        ax=ax,
    )
    ax.set_title("Correlação de Pearson entre atributos")
    fig.tight_layout()
    return _salvar(fig, caminho)


def dendrograma(
    arvore: np.ndarray, caminho: Path, k: int, titulo: str = "Dendrograma (Ward)"
) -> Path:
    """Dendrograma truncado, com a linha de corte que produz ``k`` clusters."""
    corte = altura_do_corte(arvore, k)
    fig, ax = plt.subplots(figsize=(14, 6))
    dendrogram(
        arvore,
        ax=ax,
        truncate_mode="lastp",
        p=max(30, k * 3),
        leaf_rotation=90,
        leaf_font_size=8,
        color_threshold=corte,
        above_threshold_color="#9aa0a6",
        show_contracted=True,
    )
    ax.axhline(corte, color="#d62728", linestyle="--", linewidth=1.2)
    ax.text(
        ax.get_xlim()[1],
        corte,
        f" corte em k={k} (altura {corte:.2f})",
        va="bottom",
        ha="right",
        fontsize=8,
        color="#d62728",
    )
    ax.set_title(f"{titulo} — corte para {k} grupos")
    ax.set_xlabel("grupos de espécies (galhos contraídos)")
    ax.set_ylabel("distância de fusão (dissimilaridade)")
    fig.tight_layout()
    return _salvar(fig, caminho)


def dendrograma_completo(arvore: np.ndarray, caminho: Path) -> Path:
    """Árvore completa, sem rótulos — mostra a topologia geral das 600 espécies."""
    fig, ax = plt.subplots(figsize=(14, 5))
    dendrogram(
        arvore,
        ax=ax,
        no_labels=True,
        color_threshold=0,
        above_threshold_color="#4c72b0",
        link_color_func=lambda _: "#4c72b0",
    )
    ax.set_title("Dendrograma completo (Ward, 600 espécies)")
    ax.set_xlabel("espécies")
    ax.set_ylabel("distância de fusão")
    fig.tight_layout()
    return _salvar(fig, caminho)


def heatmap_perfis(z: pd.DataFrame, nomes: dict[int, str], caminho: Path) -> Path:
    """Heatmap dos z-scores dos traços médios por cluster."""
    rotulos = [f"{cluster} · {nomes.get(cluster, '')}" for cluster in z.index]
    fig, ax = plt.subplots(figsize=(12, max(4, 0.55 * len(z))))
    sns.heatmap(
        z,
        annot=True,
        fmt=".1f",
        cmap="RdBu_r",
        center=0,
        linewidths=0.4,
        cbar_kws={"label": "z-score"},
        yticklabels=rotulos,
        ax=ax,
    )
    ax.set_title("Traços médios por cluster (z-score em relação à média geral)")
    ax.set_xlabel("traço")
    ax.set_ylabel("cluster · ordem sugerida")
    fig.tight_layout()
    return _salvar(fig, caminho)


def pca_dispersao(
    matriz: np.ndarray, rotulos: np.ndarray, nomes: dict[int, str], caminho: Path
) -> Path:
    """Projeção 2D (PCA) colorida pelos clusters, com a variância explicada."""
    pca = PCA(n_components=2, random_state=42)
    coords = pca.fit_transform(matriz)
    tabela = pd.DataFrame(
        {
            "pc1": coords[:, 0],
            "pc2": coords[:, 1],
            "cluster": [f"{c} · {nomes.get(c, '')}" for c in rotulos],
        }
    )
    fig, ax = plt.subplots(figsize=(10, 7))
    sns.scatterplot(
        data=tabela,
        x="pc1",
        y="pc2",
        hue="cluster",
        palette=PALETA,
        s=28,
        alpha=0.85,
        linewidth=0,
        ax=ax,
    )
    ax.set_title("Espécies no plano principal (PCA)")
    ax.set_xlabel(f"PC1 ({pca.explained_variance_ratio_[0] * 100:.1f}% da variância)")
    ax.set_ylabel(f"PC2 ({pca.explained_variance_ratio_[1] * 100:.1f}% da variância)")
    ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", fontsize=8, frameon=False)
    fig.tight_layout()
    return _salvar(fig, caminho)


def silhueta_barras(tabela: pd.DataFrame, nomes: dict[int, str], caminho: Path) -> Path:
    """Silhueta média por cluster, com barras de erro mínimo/máximo."""
    rotulos = [f"{int(c)} · {nomes.get(int(c), '')}" for c in tabela["cluster"]]
    fig, ax = plt.subplots(figsize=(10, max(4, 0.45 * len(tabela))))
    erro = [tabela["media"] - tabela["minimo"], tabela["maximo"] - tabela["media"]]
    ax.barh(rotulos, tabela["media"], xerr=erro, color="#4c72b0", alpha=0.85, capsize=3)
    ax.axvline(0, color="#333", linewidth=0.8)
    ax.set_title("Silhueta por cluster (média e faixa)")
    ax.set_xlabel("coeficiente de silhueta")
    ax.set_ylabel("cluster · ordem sugerida")
    fig.tight_layout()
    return _salvar(fig, caminho)


def comparacao_linkages(tabela: pd.DataFrame, caminho: Path) -> Path:
    """Cophenética e silhueta para cada método de linkage."""
    fig, eixos = plt.subplots(1, 2, figsize=(12, 4))
    sns.barplot(data=tabela, y="metodo", x="cophenetica", ax=eixos[0], color="#4c72b0")
    eixos[0].set_title("Correlação cofenética (maior = árvore mais fiel)")
    eixos[0].set_xlabel("cofenética")
    eixos[0].set_ylabel("")
    sns.barplot(data=tabela, y="metodo", x="silhueta", ax=eixos[1], color="#55a868")
    eixos[1].set_title("Silhueta no mesmo k")
    eixos[1].set_xlabel("silhueta")
    eixos[1].set_ylabel("")
    fig.tight_layout()
    return _salvar(fig, caminho)


def varredura_k(tabela: pd.DataFrame, k_escolhido: int, caminho: Path) -> Path:
    """Silhueta e Calinski-Harabasz ao longo de k."""
    fig, eixos = plt.subplots(1, 2, figsize=(12, 4))
    sns.lineplot(data=tabela, x="k", y="silhueta", marker="o", ax=eixos[0])
    eixos[0].axvline(k_escolhido, color="#d62728", linestyle="--", linewidth=1)
    eixos[0].set_title("Silhueta por k")
    eixos[0].set_xlabel("número de clusters (k)")
    sns.lineplot(data=tabela, x="k", y="calinski_harabasz", marker="o", ax=eixos[1])
    eixos[1].axvline(k_escolhido, color="#d62728", linestyle="--", linewidth=1)
    eixos[1].set_title("Calinski-Harabasz por k")
    eixos[1].set_xlabel("número de clusters (k)")
    fig.tight_layout()
    return _salvar(fig, caminho)


def distribuicoes(
    df: pd.DataFrame, rotulos: np.ndarray, nomes: dict[int, str], caminho: Path
) -> Path:
    """Boxplots das variáveis numéricas por cluster (massa em escala log)."""
    trabalho = df.copy()
    trabalho["cluster"] = [f"{c} · {nomes.get(c, '')}" for c in rotulos]
    colunas = list(COLUNAS_NUMERICAS)
    fig, eixos = plt.subplots(1, len(colunas), figsize=(4 * len(colunas), 5))
    for ax, coluna in zip(np.atleast_1d(eixos), colunas, strict=False):
        sns.boxplot(data=trabalho, y=coluna, x="cluster", ax=ax, color="#4c72b0")
        if coluna == "body_mass_kg":
            ax.set_yscale("log")
        ax.set_title(coluna)
        ax.set_xlabel("")
        ax.tick_params(axis="x", rotation=90, labelsize=7)
    fig.suptitle("Distribuição das variáveis numéricas por cluster")
    fig.tight_layout()
    return _salvar(fig, caminho)


def frequencias(
    df: pd.DataFrame, rotulos: np.ndarray, nomes: dict[int, str], caminho: Path
) -> Path:
    """Composição categórica de cada cluster (dieta, pele, comportamento)."""
    trabalho = df.copy()
    trabalho["cluster"] = [f"{c} · {nomes.get(c, '')}" for c in rotulos]
    fig, eixos = plt.subplots(1, len(COLUNAS_CATEGORICAS), figsize=(15, 5))
    for ax, coluna in zip(np.atleast_1d(eixos), COLUNAS_CATEGORICAS, strict=False):
        tabela = pd.crosstab(trabalho["cluster"], trabalho[coluna], normalize="index") * 100
        tabela.plot(kind="bar", stacked=True, ax=ax, colormap=PALETA, width=0.85)
        ax.set_title(f"% de {coluna} por cluster")
        ax.set_xlabel("")
        ax.set_ylabel("%")
        ax.tick_params(axis="x", rotation=90, labelsize=7)
        ax.legend(fontsize=7, frameon=False)
    fig.tight_layout()
    return _salvar(fig, caminho)
