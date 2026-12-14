"""Pipeline completa: dados → matriz → árvore → clusters → figuras → relatório."""

from __future__ import annotations

import argparse
from pathlib import Path

from . import __version__
from .avaliacao import (
    comparar_divisivo,
    comparar_linkages,
    concordancia,
    metricas,
    silhueta_por_cluster,
    varredura_k,
)
from .dados import carregar, gerar_dataset, salvar
from .graficos import (
    comparacao_linkages,
    correlacao,
    dendrograma,
    dendrograma_completo,
    distribuicoes,
    frequencias,
    heatmap_perfis,
    pca_dispersao,
    silhueta_barras,
)
from .graficos import varredura_k as figura_varredura
from .hierarquica import calcular_linkage, cortar_em_k, ultimas_fusoes
from .perfil import perfis, z_scores
from .preparo import matriz
from .relatorio import Insumos, montar
from .taxonomia import nomear


def executar(
    dados: str | Path | None = None,
    k: int = 10,
    semente: int = 42,
    raiz: str | Path = ".",
    figuras: bool = True,
) -> dict[str, object]:
    """Roda a análise inteira e devolve um resumo com os caminhos gerados."""
    if k < 2:
        raise ValueError("k precisa ser >= 2.")

    raiz = Path(raiz)
    reports = raiz / "reports"
    pasta_figuras = reports / "figuras"

    oficial = raiz / "data" / "especies_oficial.csv"
    if dados is None and oficial.exists():
        dados = oficial

    if dados is None:
        df, referencia = gerar_dataset(semente=semente)
        caminho_dados = salvar(df, raiz / "data" / "especies_sintetico.csv")
        origem = f"sintético (semente={semente}) — {caminho_dados.name}"
    else:
        df = carregar(dados)
        referencia = None
        origem = f"arquivo {Path(dados).name}"

    if len(df) - 1 < k:
        raise ValueError(f"k={k} é grande demais para {len(df)} espécies.")

    matriz_attr, _ = matriz(df)

    comparacao = comparar_linkages(matriz_attr, k)
    # O método é escolhido pela silhueta (qualidade do recorte); a cofenética fica
    # no relatório como medida de fidelidade da árvore.
    metodo = str(comparacao.sort_values("silhueta", ascending=False).iloc[0]["metodo"])
    arvore = calcular_linkage(matriz_attr, metodo)

    # Varredura curta (k-6..k+4) + pontos altos: a resolução oficial otimiza k até 200
    # maximizando silhueta, que cresce artificialmente com k. Incluir pontos altos permite
    # comparar as duas leituras em pé de igualdade.
    ks_varredura = [*range(max(3, k - 6), k + 5), 20, 40, 80, 160]
    ks_varredura = [valor for valor in dict.fromkeys(ks_varredura) if valor < len(df)]
    varredura = varredura_k(matriz_attr, arvore, ks_varredura, referencia)
    melhor_k = int(varredura.loc[varredura["silhueta"].idxmax(), "k"])
    rotulos = cortar_em_k(arvore, k)
    resumo_metricas = metricas(matriz_attr, rotulos)

    tabela_perfis = perfis(df, rotulos)
    tabela_nomes = nomear(tabela_perfis)
    mapa_nomes = dict(zip(tabela_nomes["cluster"], tabela_nomes["nome"], strict=True))
    tabela_silhuetas = silhueta_por_cluster(matriz_attr, rotulos)
    fusoes = ultimas_fusoes(arvore, 10)
    divisivo = comparar_divisivo(matriz_attr, k)
    referencia_concordancia = concordancia(rotulos, referencia) if referencia is not None else None
    concordancia_melhor_k = None
    if referencia is not None and melhor_k != k:
        concordancia_melhor_k = concordancia(cortar_em_k(arvore, melhor_k), referencia)

    arquivos: dict[str, Path] = {}
    if figuras:
        arquivos = {
            "correlacao": correlacao(df, pasta_figuras / "correlacao.png"),
            "dendrograma": dendrograma(arvore, pasta_figuras / "dendrograma.png", k),
            "dendrograma_completo": dendrograma_completo(
                arvore, pasta_figuras / "dendrograma_completo.png"
            ),
            "heatmap": heatmap_perfis(
                z_scores(tabela_perfis), mapa_nomes, pasta_figuras / "heatmap_perfis.png"
            ),
            "pca": pca_dispersao(
                matriz_attr, rotulos, mapa_nomes, pasta_figuras / "pca_especies.png"
            ),
            "silhueta": silhueta_barras(
                tabela_silhuetas, mapa_nomes, pasta_figuras / "silhueta_clusters.png"
            ),
            "comparacao_linkages": comparacao_linkages(
                comparacao, pasta_figuras / "comparacao_linkages.png"
            ),
            "varredura_k": figura_varredura(varredura, k, pasta_figuras / "varredura_k.png"),
            "distribuicoes": distribuicoes(
                df, rotulos, mapa_nomes, pasta_figuras / "distribuicoes.png"
            ),
            "frequencias": frequencias(df, rotulos, mapa_nomes, pasta_figuras / "frequencias.png"),
        }

    insumos = Insumos(
        k=k,
        origem=origem,
        df=df,
        rotulos=rotulos,
        metricas=resumo_metricas,
        comparacao=comparacao,
        varredura=varredura,
        perfis=tabela_perfis,
        nomes=tabela_nomes,
        silhuetas=tabela_silhuetas,
        fusoes=fusoes,
        figuras=arquivos,
        concordancia=referencia_concordancia,
        semente=semente,
        extras={
            "metodo": metodo,
            "melhor_k": melhor_k,
            "concordancia_melhor_k": concordancia_melhor_k,
            "divisivo": divisivo,
        },
    )

    reports.mkdir(parents=True, exist_ok=True)
    caminho_relatorio = reports / "relatorio.md"
    caminho_relatorio.write_text(montar(insumos, raiz), encoding="utf-8")

    tabela_perfis.assign(ordem=tabela_perfis["cluster"].map(mapa_nomes)).to_csv(
        reports / "perfis_clusters.csv", index=False
    )
    tabela_nomes.to_csv(reports / "ordens_sugeridas.csv", index=False)

    return {
        "relatorio": caminho_relatorio,
        "perfis": reports / "perfis_clusters.csv",
        "ordens": reports / "ordens_sugeridas.csv",
        "figuras": arquivos,
        "metricas": resumo_metricas,
        "metodo": metodo,
        "k": k,
        "n": len(df),
        "concordancia": referencia_concordancia,
        "origem": origem,
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="especies",
        description="Clusterização hierárquica de espécies fictícias (desafio Rocketseat).",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--dados", help="CSV do desafio. Sem esta opção, gera o sintético.")
    parser.add_argument("--k", type=int, default=10, help="Número de clusters (padrão: 10).")
    parser.add_argument("--semente", type=int, default=42, help="Semente do gerador sintético.")
    parser.add_argument("--raiz", default=".", help="Diretório do projeto (padrão: atual).")
    parser.add_argument("--sem-figuras", action="store_true", help="Não gera as figuras.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as saida:
        return int(saida.code or 0)
    try:
        resumo = executar(
            dados=args.dados,
            k=args.k,
            semente=args.semente,
            raiz=args.raiz,
            figuras=not args.sem_figuras,
        )
    except (ValueError, OSError) as erro:
        print(f"erro: {erro}")
        return 2

    metricas_finais = resumo["metricas"]
    print(f"fonte: {resumo['origem']}")
    print(f"método: {resumo['metodo']} | k={resumo['k']} | n={resumo['n']}")
    print(
        f"silhueta={metricas_finais['silhueta']:.4f} "
        f"calinski={metricas_finais['calinski_harabasz']:.1f} "
        f"davies={metricas_finais['davies_bouldin']:.3f}"
    )
    if resumo["concordancia"]:
        print(
            f"ARI={resumo['concordancia']['ari']:.4f} "
            f"NMI={resumo['concordancia']['nmi']:.4f} (contra a ordem latente)"
        )
    print(f"relatório: {resumo['relatorio']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
