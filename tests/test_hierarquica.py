import numpy as np
import pytest

from especies.dados import gerar_dataset
from especies.hierarquica import (
    METODOS,
    altura_do_corte,
    calcular_linkage,
    cophenetica,
    cortar_em_k,
    cortar_por_distancia,
    tamanhos,
    ultimas_fusoes,
)
from especies.preparo import DUMMIES, descrever, dummies, matriz


@pytest.fixture(scope="module")
def preparado():
    df, _ = gerar_dataset(quantidade=300)
    matriz_attr, nomes = matriz(df)
    return df, matriz_attr, nomes


class TestPreparo:
    def test_formato_da_matriz(self, preparado):
        _, matriz_attr, nomes = preparado
        assert matriz_attr.shape == (300, 5 + 3 + len(DUMMIES))
        assert len(nomes) == matriz_attr.shape[1]

    def test_nomes_das_colunas(self, preparado):
        _, _, nomes = preparado
        assert nomes[:5] == [
            "body_mass_kg",
            "num_legs",
            "tail_length_cm",
            "eye_count",
            "avg_lifespan_years",
        ]
        assert "diet_type=herbivore" in nomes
        assert "skin_type=feathers" in nomes

    def test_numericas_padronizadas(self, preparado):
        _, matriz_attr, _ = preparado
        medias = matriz_attr[:, :5].mean(axis=0)
        desvios = matriz_attr[:, :5].std(axis=0)
        assert np.allclose(medias, 0, atol=1e-9)
        assert np.allclose(desvios, 1, atol=1e-6)

    def test_binarias_ficam_entre_zero_e_um(self, preparado):
        _, matriz_attr, _ = preparado
        assert matriz_attr[:, 5:].min() >= 0
        assert matriz_attr[:, 5:].max() <= 1

    def test_dummies_estaveis(self, preparado):
        df, _, _ = preparado
        tabela = dummies(df)
        assert list(tabela.columns) == list(DUMMIES)
        assert (tabela.sum(axis=1) == 3).all()  # uma categoria por variável

    def test_descrever(self, preparado):
        df, _, _ = preparado
        tabela = descrever(df)
        assert set(tabela["coluna"]) == set(df.columns)
        assert tabela["faltantes"].sum() == 0


class TestHierarquica:
    def test_linkage_formato(self, preparado):
        _, matriz_attr, _ = preparado
        arvore = calcular_linkage(matriz_attr)
        assert arvore.shape == (299, 4)

    def test_metodo_invalido(self, preparado):
        _, matriz_attr, _ = preparado
        with pytest.raises(ValueError, match="Método inválido"):
            calcular_linkage(matriz_attr, "magia")

    def test_todos_os_metodos_funcionam(self, preparado):
        _, matriz_attr, _ = preparado
        for metodo in METODOS:
            assert calcular_linkage(matriz_attr, metodo).shape[0] == 299

    def test_corte_em_k(self, preparado):
        _, matriz_attr, _ = preparado
        arvore = calcular_linkage(matriz_attr)
        rotulos = cortar_em_k(arvore, 10)
        assert len(set(rotulos)) == 10
        assert rotulos.min() >= 1
        assert rotulos.max() <= 10

    def test_corte_por_distancia(self, preparado):
        _, matriz_attr, _ = preparado
        arvore = calcular_linkage(matriz_attr)
        altura = altura_do_corte(arvore, 10)
        rotulos = cortar_por_distancia(arvore, altura)
        assert 2 <= len(set(rotulos)) <= 300

    def test_k_invalido(self, preparado):
        _, matriz_attr, _ = preparado
        arvore = calcular_linkage(matriz_attr)
        with pytest.raises(ValueError):
            cortar_em_k(arvore, 0)
        with pytest.raises(ValueError):
            cortar_por_distancia(arvore, 0)

    def test_cophenetica(self, preparado):
        _, matriz_attr, _ = preparado
        arvore = calcular_linkage(matriz_attr)
        valor = cophenetica(arvore, matriz_attr)
        assert -1 <= valor <= 1
        assert valor > 0.5

    def test_altura_do_corte_decresce(self, preparado):
        _, matriz_attr, _ = preparado
        arvore = calcular_linkage(matriz_attr)
        alturas = [altura_do_corte(arvore, k) for k in (2, 5, 10)]
        assert alturas[0] > alturas[1] > alturas[2]

    def test_ultimas_fusoes(self, preparado):
        _, matriz_attr, _ = preparado
        arvore = calcular_linkage(matriz_attr)
        fusoes = ultimas_fusoes(arvore, 5)
        assert len(fusoes) == 5
        assert fusoes[0]["altura"] > fusoes[1]["altura"]
        assert fusoes[0]["salto"] == 0

    def test_tamanhos_somam_o_total(self, preparado):
        _, matriz_attr, _ = preparado
        arvore = calcular_linkage(matriz_attr)
        rotulos = cortar_em_k(arvore, 10)
        tabela = tamanhos(rotulos)
        assert sum(tabela.values()) == 300
        assert list(tabela.values()) == sorted(tabela.values(), reverse=True)
