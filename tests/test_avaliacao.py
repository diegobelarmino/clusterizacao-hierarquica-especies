import numpy as np
import pytest

from especies.avaliacao import (
    comparar_linkages,
    concordancia,
    metricas,
    silhueta_por_cluster,
    varredura_k,
)
from especies.dados import gerar_dataset
from especies.hierarquica import calcular_linkage, cortar_em_k
from especies.preparo import matriz


@pytest.fixture(scope="module")
def cenario():
    df, referencia = gerar_dataset(quantidade=300)
    matriz_attr, _ = matriz(df)
    arvore = calcular_linkage(matriz_attr)
    rotulos = cortar_em_k(arvore, 10)
    return df, referencia, matriz_attr, arvore, rotulos


class TestMetricas:
    def test_chaves_e_intervalos(self, cenario):
        _, _, matriz_attr, _, rotulos = cenario
        resultado = metricas(matriz_attr, rotulos)
        assert set(resultado) == {"clusters", "silhueta", "calinski_harabasz", "davies_bouldin"}
        assert resultado["clusters"] == 10
        assert -1 <= resultado["silhueta"] <= 1
        assert resultado["calinski_harabasz"] > 0
        assert resultado["davies_bouldin"] > 0

    def test_um_cluster_e_invalido(self, cenario):
        _, _, matriz_attr, _, rotulos = cenario
        with pytest.raises(ValueError):
            metricas(matriz_attr, np.ones_like(rotulos))


class TestComparacao:
    def test_quatro_metodos(self, cenario):
        _, _, matriz_attr, _, _ = cenario
        tabela = comparar_linkages(matriz_attr, 10)
        assert len(tabela) == 4
        assert set(tabela["metodo"]) == {"ward", "complete", "average", "single"}
        assert tabela["cophenetica"].between(-1, 1).all()

    def test_ward_lidera_em_silhueta_neste_dataset(self, cenario):
        _, _, matriz_attr, _, _ = cenario
        tabela = comparar_linkages(matriz_attr, 10)
        melhor = tabela.sort_values("silhueta", ascending=False).iloc[0]["metodo"]
        assert melhor == "ward"


class TestVarredura:
    def test_sem_referencia(self, cenario):
        _, _, matriz_attr, arvore, _ = cenario
        tabela = varredura_k(matriz_attr, arvore, [5, 10])
        assert list(tabela["k"]) == [5, 10]
        assert "ari" not in tabela.columns

    def test_com_referencia_inclui_ari(self, cenario):
        _, referencia, matriz_attr, arvore, _ = cenario
        tabela = varredura_k(matriz_attr, arvore, [8, 10, 12], referencia)
        assert {"ari", "nmi"} <= set(tabela.columns)
        assert tabela["ari"].between(-1, 1).all()

    def test_altura_cai_com_k(self, cenario):
        _, _, matriz_attr, arvore, _ = cenario
        tabela = varredura_k(matriz_attr, arvore, [5, 10])
        assert tabela["altura_corte"].iloc[0] > tabela["altura_corte"].iloc[1]


class TestConcordancia:
    def test_rotulos_identicos_ari_um(self, cenario):
        _, referencia, _, _, _ = cenario
        assert concordancia(referencia.to_numpy(), referencia)["ari"] == pytest.approx(1.0)

    def test_tamanhos_diferentes(self, cenario):
        _, referencia, _, _, _ = cenario
        with pytest.raises(ValueError):
            concordancia(referencia.to_numpy()[:-1], referencia)


class TestSilhuetaPorCluster:
    def test_uma_linha_por_cluster(self, cenario):
        _, _, matriz_attr, _, rotulos = cenario
        tabela = silhueta_por_cluster(matriz_attr, rotulos)
        assert len(tabela) == 10
        assert tabela["n"].sum() == len(rotulos)
        assert tabela["media"].between(-1, 1).all()

    def test_ordenada_por_media(self, cenario):
        _, _, matriz_attr, _, rotulos = cenario
        tabela = silhueta_por_cluster(matriz_attr, rotulos)
        assert tabela["media"].is_monotonic_decreasing
