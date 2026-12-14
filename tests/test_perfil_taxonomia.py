import numpy as np
import pandas as pd
import pytest

from especies.dados import COLUNAS_BOOLEANAS, gerar_dataset
from especies.hierarquica import calcular_linkage, cortar_em_k
from especies.perfil import perfis, tracos_marcantes, z_scores
from especies.preparo import matriz
from especies.taxonomia import nomear, renomear_rotulos


@pytest.fixture(scope="module")
def analise():
    df, _ = gerar_dataset(quantidade=300)
    matriz_attr, _ = matriz(df)
    rotulos = cortar_em_k(calcular_linkage(matriz_attr), 10)
    return df, rotulos, perfis(df, rotulos)


class TestPerfis:
    def test_uma_linha_por_cluster(self, analise):
        _, rotulos, tabela = analise
        assert len(tabela) == 10
        assert tabela["n"].sum() == len(rotulos)
        assert tabela["cluster"].is_unique

    def test_medias_numericas(self, analise):
        df, rotulos, tabela = analise
        primeiro = rotulos.min()
        esperado = df.loc[rotulos == primeiro, "body_mass_kg"].mean()
        obtido = tabela.loc[tabela["cluster"] == primeiro, "body_mass_kg"].iloc[0]
        assert obtido == pytest.approx(esperado)

    def test_porcentagens_entre_zero_e_cem(self, analise):
        _, _, tabela = analise
        for coluna in COLUNAS_BOOLEANAS:
            assert tabela[f"pct_{coluna}"].between(0, 100).all()

    def test_pureza_das_categoricas(self, analise):
        _, _, tabela = analise
        for coluna in ("diet_type", "skin_type", "social_behavior"):
            assert tabela[f"pureza_{coluna}"].between(0, 100).all()

    def test_zscores_padronizados(self, analise):
        _, _, tabela = analise
        z = z_scores(tabela)
        assert z.shape[0] == len(tabela)
        assert np.allclose(z.to_numpy().mean(axis=0), 0, atol=1e-9)

    def test_tracos_marcantes(self, analise):
        _, _, tabela = analise
        traços = tracos_marcantes(tabela, limite=3)
        assert set(traços) == set(tabela["cluster"])
        assert all(len(lista) == 3 for lista in traços.values())


class TestTaxonomia:
    def test_nomes_unicos(self, analise):
        _, _, tabela = analise
        nomes = nomear(tabela)
        assert len(nomes) == len(tabela)
        assert nomes["nome"].is_unique

    def test_justificativa_preenchida(self, analise):
        _, _, tabela = analise
        nomes = nomear(tabela)
        assert (nomes["justificativa"].str.len() > 20).all()
        assert (nomes["regra"].str.len() > 5).all()

    def test_renomear_rotulos(self, analise):
        _, rotulos, tabela = analise
        nomes = nomear(tabela)
        renomeados = renomear_rotulos(rotulos, nomes)
        assert renomeados.notna().all()
        assert set(renomeados) == set(nomes["nome"])

    def test_nomes_repetidos_ganham_sufixo(self):
        tabela = pd.DataFrame(
            [
                {
                    "cluster": 1,
                    "n": 10,
                    "body_mass_kg": 0.2,
                    "num_legs": 2,
                    "tail_length_cm": 5.0,
                    "eye_count": 2,
                    "avg_lifespan_years": 4.0,
                    "pct_has_wings": 100.0,
                    "pct_nocturnal": 0.0,
                    "pct_has_venom": 0.0,
                    "diet_type": "carnivore",
                    "pureza_diet_type": 90.0,
                    "skin_type": "feathers",
                    "pureza_skin_type": 90.0,
                    "social_behavior": "solitary",
                    "pureza_social_behavior": 90.0,
                },
                {
                    "cluster": 2,
                    "n": 10,
                    "body_mass_kg": 0.3,
                    "num_legs": 2,
                    "tail_length_cm": 6.0,
                    "eye_count": 2,
                    "avg_lifespan_years": 5.0,
                    "pct_has_wings": 95.0,
                    "pct_nocturnal": 0.0,
                    "pct_has_venom": 0.0,
                    "diet_type": "carnivore",
                    "pureza_diet_type": 90.0,
                    "skin_type": "feathers",
                    "pureza_skin_type": 90.0,
                    "social_behavior": "solitary",
                    "pureza_social_behavior": 90.0,
                },
            ]
        )
        nomes = nomear(tabela)
        assert nomes["nome"].tolist() == ["Volantia", "Volantia 2"]
