import json
from pathlib import Path

import pytest

from especies.cli import executar, main


@pytest.fixture(scope="module")
def rodada(tmp_path_factory):
    raiz = tmp_path_factory.mktemp("projeto")
    resumo = executar(k=10, semente=3, raiz=raiz, figuras=False)
    return raiz, resumo


class TestPipeline:
    def test_gera_dataset_e_relatorios(self, rodada):
        raiz, resumo = rodada
        assert (raiz / "data" / "especies_sintetico.csv").exists()
        assert Path(resumo["relatorio"]).exists()
        assert Path(resumo["perfis"]).exists()
        assert Path(resumo["ordens"]).exists()

    def test_resumo_tem_chaves(self, rodada):
        _, resumo = rodada
        assert resumo["k"] == 10
        assert resumo["n"] == 600
        assert resumo["metodo"] in {"ward", "complete", "average", "single"}
        assert 0 <= resumo["metricas"]["silhueta"] <= 1
        assert resumo["concordancia"]["ari"] > 0.3

    def test_relatorio_tem_secoes_obrigatorias(self, rodada):
        _, resumo = rodada
        texto = Path(resumo["relatorio"]).read_text(encoding="utf-8")
        for secao in (
            "## Resumo",
            "## Como os grupos foram obtidos",
            "## Dendrogramas",
            "## Ordens sugeridas",
            "## Perfis por cluster",
            "## Leitura evolutiva simulada",
            "## Limitações",
        ):
            assert secao in texto

    def test_ordens_csv_tem_dez_linhas(self, rodada):
        _, resumo = rodada
        linhas = Path(resumo["ordens"]).read_text(encoding="utf-8").strip().splitlines()
        assert len(linhas) == 11  # cabeçalho + 10 clusters

    def test_k_grande_demais(self, tmp_path):
        with pytest.raises(ValueError, match="grande demais"):
            executar(k=700, raiz=tmp_path, figuras=False)

    def test_k_menor_que_dois(self, tmp_path):
        with pytest.raises(ValueError, match=">= 2"):
            executar(k=1, raiz=tmp_path, figuras=False)


class TestCli:
    def test_main_roda_e_imprime(self, tmp_path, capsys):
        codigo = main(["--raiz", str(tmp_path), "--sem-figuras", "--semente", "5"])
        saida = capsys.readouterr().out
        assert codigo == 0
        assert "silhueta=" in saida
        assert "relatório:" in saida

    def test_main_com_k_invalido(self, tmp_path, capsys):
        assert main(["--raiz", str(tmp_path), "--k", "1"]) == 2
        assert "erro" in capsys.readouterr().out

    def test_versao(self, capsys):
        assert main(["--version"]) == 0
        assert "0.1.0" in capsys.readouterr().out


def test_relatorio_e_json_legivel(rodada):
    """O relatório é texto puro; o resumo da pipeline é serializável."""
    _, resumo = rodada
    serializavel = {
        chave: str(valor) if isinstance(valor, Path) else valor
        for chave, valor in resumo.items()
        if chave not in {"figuras"}
    }
    assert json.dumps(serializavel) is not None
