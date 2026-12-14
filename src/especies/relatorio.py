"""Montagem do relatório em Markdown a partir dos resultados da pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd


@dataclass(frozen=True, slots=True)
class Insumos:
    """Tudo que o relatório precisa, já calculado."""

    k: int
    origem: str
    df: pd.DataFrame
    rotulos: Any
    metricas: dict[str, float]
    comparacao: pd.DataFrame
    varredura: pd.DataFrame
    perfis: pd.DataFrame
    nomes: pd.DataFrame
    silhuetas: pd.DataFrame
    fusoes: list[dict[str, float]]
    figuras: dict[str, Path]
    concordancia: dict[str, float] | None = None
    semente: int = 42
    extras: dict[str, Any] = field(default_factory=dict)


def _fmt(valor: Any, casas: int = 2) -> str:
    if isinstance(valor, (int,)) and not isinstance(valor, bool):
        return str(valor)
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        return str(valor)
    texto = f"{numero:,.{casas}f}"
    return texto.replace(",", "_").replace(".", ",").replace("_", ".")


def _tabela(df: pd.DataFrame, casas: int = 2, colunas: list[str] | None = None) -> str:
    dados = df[colunas] if colunas else df
    cabecalho = "| " + " | ".join(str(coluna) for coluna in dados.columns) + " |"
    separador = "| " + " | ".join("---" for _ in dados.columns) + " |"
    linhas = [
        "| " + " | ".join(_fmt(valor, casas) for valor in linha) + " |"
        for linha in dados.itertuples(index=False)
    ]
    return "\n".join([cabecalho, separador, *linhas])


def _figura(caminho: Path, legenda: str, raiz: Path) -> str:
    try:
        relativo = caminho.relative_to(raiz).as_posix()
    except ValueError:
        relativo = caminho.as_posix()
    return f"![{legenda}]({relativo})\n\n*{legenda}*"


def _figura_de(insumos: Insumos, chave: str, legenda: str, raiz: Path) -> str:
    """Devolve o bloco da figura ou string vazia quando ela não foi gerada."""
    caminho = insumos.figuras.get(chave)
    return _figura(caminho, legenda, raiz) if caminho else ""


def _frase_varredura(insumos: Insumos) -> str:
    """Explica a tensão entre o ótimo geométrico (silhueta) e o recorte entregue."""
    varredura = insumos.varredura
    melhor_silhueta = int(varredura.loc[varredura["silhueta"].idxmax(), "k"])
    frase = (
        f"A silhueta é máxima em **k={melhor_silhueta}**. O recorte entregue usa k={insumos.k}, "
        "o mínimo pedido pelo enunciado."
    )
    if "ari" in varredura.columns:
        melhor_ari = int(varredura.loc[varredura["ari"].idxmax(), "k"])
        frase += (
            f" Contra a ordem latente (só conhecida porque o dataset é sintético), o ARI "
            f"cresce até **k={melhor_ari}** — ou seja, há estrutura além do que o recorte "
            "pedido captura, e a silhueta sozinha subestima a granularidade real."
        )
    return frase


def montar(insumos: Insumos, raiz: Path) -> str:
    """Gera o Markdown completo do relatório."""
    m = insumos.metricas
    part = [
        "# Clusterização hierárquica de espécies fictícias",
        "",
        f"Relatório gerado em {date.today().isoformat()} por `python -m especies`. "
        f"Fonte dos dados: **{insumos.origem}**.",
        "",
        "## Resumo",
        "",
        "| Indicador | Valor |",
        "| --- | ---: |",
        f"| Espécies analisadas | {len(insumos.df)} |",
        f"| Clusters (k) | {insumos.k} |",
        f"| Silhueta | {_fmt(m['silhueta'], 4)} |",
        f"| Calinski-Harabasz | {_fmt(m['calinski_harabasz'], 1)} |",
        f"| Davies-Bouldin | {_fmt(m['davies_bouldin'], 3)} |",
    ]
    if insumos.concordancia:
        part.append(f"| ARI vs. ordem latente | {_fmt(insumos.concordancia['ari'], 4)} |")
        part.append(f"| NMI vs. ordem latente | {_fmt(insumos.concordancia['nmi'], 4)} |")
        melhor = insumos.extras.get("concordancia_melhor_k")
        if melhor:
            part.append(
                f"| ARI em k={insumos.extras.get('melhor_k')} vs. ordem latente "
                f"| {_fmt(melhor['ari'], 4)} |"
            )
    part += [
        "",
        "A silhueta mede coesão e separação geométrica (de -1 a 1); valores entre 0,25 e 0,5 "
        "são típicos em dados biológicos com sobreposição real entre grupos. "
        "Calinski-Harabasz e Davies-Bouldin são usados só para comparar recortes, "
        "não como prova de número “certo” de grupos.",
        "",
        "## Como os grupos foram obtidos",
        "",
        "1. **Padronização**: as cinco variáveis numéricas entram em z-score; booleanas e "
        "categorias (one-hot) entram como 0/1. Sem isso, `body_mass_kg` (até milhares) "
        "domina a distância euclidiana de `eye_count` (0 a 4).",
        "2. **Linkage**: comparamos Ward, complete, average e single com o mesmo k. O método "
        "escolhido é o de **maior silhueta**; a **correlação cofenética** aparece na tabela "
        "como medida de fidelidade da árvore às distâncias originais.",
        "3. **Corte**: a árvore é cortada em k grupos (`fcluster`, critério `maxclust`). "
        f"O valor usado é k={insumos.k}, o mínimo sugerido pelo enunciado.",
        "",
        "### Comparação entre métodos",
        "",
        _tabela(
            insumos.comparacao,
            casas=4,
            colunas=["metodo", "cophenetica", "silhueta", "calinski_harabasz", "davies_bouldin"],
        ),
        "",
        "Ward maximiza a homogeneidade interna e tende a produzir grupos de tamanho "
        "parecido; single encadeia pontos próximos e costuma gerar um cluster gigante — "
        "visível na silhueta baixa.",
        "",
        _tabela(
            pd.DataFrame(
                [
                    {"metodo": "aglomerativo (Ward)", **insumos.metricas},
                    {"metodo": "divisivo (BisectingKMeans)", **insumos.extras["divisivo"]},
                ]
            ),
            casas=4,
            colunas=["metodo", "clusters", "silhueta", "calinski_harabasz", "davies_bouldin"],
        ),
        "",
        "O divisivo (BisectingKMeans) parte de um grupo e vai dividindo; o aglomerativo parte "
        "de 600 e vai fundindo. Com o mesmo k os dois ficam na mesma ordem de grandeza — o "
        "recorte em 10 grupos não é artefato de um método só; nesta base, ambos têm silhueta "
        "baixa, o que é uma propriedade dos dados, não do algoritmo.",
        "",
        "## Exploração inicial",
        "",
        _figura_de(insumos, "correlacao", "Correlação de Pearson entre atributos", raiz),
        "",
        "Correlações altas aqui indicariam redundância entre traços (dois atributos medindo a "
        "mesma coisa). A matriz orienta quais variáveis realmente carregam informação nova.",
        "",
        "### Varredura de k",
        "",
        _tabela(
            insumos.varredura,
            casas=4,
            colunas=[
                "k",
                "silhueta",
                "calinski_harabasz",
                "davies_bouldin",
                *(["ari", "nmi"] if "ari" in insumos.varredura.columns else []),
            ],
        ),
        "",
        _frase_varredura(insumos),
        "",
        _figura_de(insumos, "varredura_k", "Silhueta e Calinski-Harabasz por k", raiz),
        "",
        "## Dendrogramas",
        "",
        _figura_de(
            insumos, "dendrograma", f"Dendrograma truncado com corte em k={insumos.k}", raiz
        ),
        "",
        _figura_de(insumos, "dendrograma_completo", "Dendrograma completo das 600 espécies", raiz),
        "",
        "A altura de cada fusão é a dissimilaridade em que dois grupos se juntam: quanto mais "
        "alto o galho, mais antiga (e mais custosa) é a separação. As fusões no topo "
        "representam as divergências mais profundas entre as ordens.",
        "",
        "## Ordens sugeridas",
        "",
        _tabela(insumos.nomes[["cluster", "nome", "regra"]], casas=0),
        "",
        "Os nomes são rótulos didáticos derivados dos traços dominantes de cada cluster — "
        "não são táxons reais.",
        "",
        "## Perfis por cluster",
        "",
        _tabela(
            insumos.perfis,
            casas=2,
            colunas=[
                "cluster",
                "n",
                "body_mass_kg",
                "num_legs",
                "pct_has_wings",
                "pct_nocturnal",
                "pct_has_venom",
                "avg_lifespan_years",
                "diet_type",
                "skin_type",
                "social_behavior",
            ],
        ),
        "",
        "Colunas `pct_*` são a porcentagem de espécies do cluster com o traço; as colunas "
        "categóricas mostram a categoria mais frequente.",
        "",
        _figura_de(insumos, "heatmap", "Z-scores dos traços médios por cluster", raiz),
        "",
        "## Estrutura no plano principal",
        "",
        _figura_de(insumos, "pca", "Espécies projetadas nas duas primeiras componentes", raiz),
        "",
        "O PCA é só visualização: a clusterização usa todas as dimensões, não as duas "
        "componentes. Sobreposição no plano não implica sobreposição no espaço completo.",
        "",
        "## Coesão interna",
        "",
        _tabela(insumos.silhuetas, casas=3),
        "",
        _figura_de(insumos, "silhueta", "Silhueta média por cluster", raiz),
        "",
        "Clusters com silhueta negativa contêm espécies mais próximas de outro grupo do que "
        "do próprio — são os candidatos naturais a fusão num corte mais alto.",
        "",
        "## Variáveis por cluster",
        "",
        _figura_de(
            insumos, "distribuicoes", "Distribuição das variáveis numéricas por cluster", raiz
        ),
        "",
        _figura_de(insumos, "frequencias", "Composição categórica por cluster", raiz),
        "",
        "## Leitura evolutiva simulada",
        "",
        _tabela(pd.DataFrame(insumos.fusoes), casas=3),
        "",
        "As fusões mais altas indicam onde a árvore separa linhagens com histórias "
        "morfológicas bem distintas (por exemplo, vertebrados alados versus hexápodes). "
        "Saltos grandes de altura (`salto`) sugerem fronteiras naturais entre ordens; "
        "saltos pequenos indicam subgrupos que compartilham muitos traços.",
        "",
        "## Limitações",
        "",
        "- Os dados são sintéticos; qualquer narrativa evolutiva é uma simulação didática.",
        "- Clusterização hierárquica impõe uma árvore aos dados; ela não prova relações "
        "ancestrais, apenas organização por similaridade.",
        "- One-hot de categorias trata `fur` e `scales` como equidistantes, o que ignora "
        "possíveis relações biológicas entre coberturas.",
        "- O corte em k fixo ignora a altura natural das fusões; a varredura de k e o "
        "dendrograma servem para checar se o recorte faz sentido.",
        "",
        "## Como reproduzir",
        "",
        "```bash",
        "python -m venv .venv && .venv/Scripts/activate",
        'pip install -e ".[dev]"',
        "python -m especies            # gera dataset sintético, figuras e este relatório",
        "python -m especies --dados data/arquivo_oficial.csv   # com o dataset do desafio",
        "```",
        "",
        f"Pipeline determinística: `semente={insumos.semente}` em todos os sorteios.",
        "",
    ]
    texto = "\n".join(part)
    while "\n\n\n" in texto:
        texto = texto.replace("\n\n\n", "\n\n")
    return texto
