import pandas as pd
import pytest

from especies.dados import (
    COLUNAS,
    DIETAS,
    DOMINIOS,
    PELES,
    SOCIABILIDADE,
    SchemaError,
    carregar,
    gerar_dataset,
    salvar,
    validar,
)


@pytest.fixture(scope="module")
def dataset():
    return gerar_dataset()


class TestGerador:
    def test_tamanho_e_colunas(self, dataset):
        df, rotulos = dataset
        assert len(df) == 600
        assert list(df.columns) == list(COLUNAS)
        assert len(rotulos) == 600

    def test_ids_unicos_e_sequenciais(self, dataset):
        df, _ = dataset
        assert df["species_id"].is_unique
        assert df["species_id"].iloc[0] == "SP001"

    def test_dominios_categoricos(self, dataset):
        df, _ = dataset
        assert set(df["diet_type"]) <= set(DIETAS)
        assert set(df["skin_type"]) <= set(PELES)
        assert set(df["social_behavior"]) <= set(SOCIABILIDADE)

    def test_doze_ordens_latentes(self, dataset):
        _, rotulos = dataset
        assert rotulos.nunique() == 12

    def test_reprodutivel_com_mesma_semente(self):
        primeiro, _ = gerar_dataset(semente=7)
        segundo, _ = gerar_dataset(semente=7)
        pd.testing.assert_frame_equal(primeiro, segundo)

    def test_semente_diferente_muda_os_dados(self):
        primeiro, _ = gerar_dataset(semente=7)
        segundo, _ = gerar_dataset(semente=8)
        assert not primeiro["body_mass_kg"].equals(segundo["body_mass_kg"])

    def test_quantidade_minima(self):
        with pytest.raises(ValueError):
            gerar_dataset(quantidade=5)

    def test_massa_sempre_positiva(self, dataset):
        df, _ = dataset
        assert (df["body_mass_kg"] > 0).all()
        assert (df["avg_lifespan_years"] > 0).all()
        assert (df["tail_length_cm"] >= 0).all()


class TestValidacao:
    def test_aceita_dataset_gerado(self, dataset):
        df, _ = dataset
        assert validar(df).shape == df.shape

    def test_coluna_ausente(self, dataset):
        df, _ = dataset
        with pytest.raises(SchemaError, match="Colunas ausentes"):
            validar(df.drop(columns=["body_mass_kg"]))

    def test_coluna_extra(self, dataset):
        df, _ = dataset
        with pytest.raises(SchemaError, match="inesperadas"):
            validar(df.assign(extra=1))

    def test_categoria_invalida(self, dataset):
        df, _ = dataset
        estragado = df.copy()
        estragado.loc[0, "diet_type"] = "photosynthesis"
        with pytest.raises(SchemaError, match="inválidos"):
            validar(estragado)

    def test_id_duplicado(self, dataset):
        df, _ = dataset
        estragado = df.copy()
        estragado.loc[1, "species_id"] = estragado.loc[0, "species_id"]
        with pytest.raises(SchemaError, match="duplicado"):
            validar(estragado)

    def test_massa_negativa(self, dataset):
        df, _ = dataset
        estragado = df.copy()
        estragado.loc[0, "body_mass_kg"] = -1
        with pytest.raises(SchemaError, match="abaixo de 0"):
            validar(estragado)

    def test_valores_ausentes(self, dataset):
        df, _ = dataset
        estragado = df.copy()
        estragado.loc[0, "tail_length_cm"] = None
        with pytest.raises(SchemaError, match="ausentes"):
            validar(estragado)

    def test_carregar_e_salvar(self, dataset, tmp_path):
        df, _ = dataset
        caminho = salvar(df, tmp_path / "especies.csv")
        recarregado = carregar(caminho)
        pd.testing.assert_frame_equal(recarregado, df)

    def test_arquivo_inexistente(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            carregar(tmp_path / "nao_existe.csv")


def test_dominios_declarados():
    assert DOMINIOS["diet_type"] == DIETAS
    assert DOMINIOS["skin_type"] == PELES
    assert DOMINIOS["social_behavior"] == SOCIABILIDADE
