# Comparação com a resolução oficial

Referência: commit
[`61c6610`](https://github.com/rocketseat-education/Desenvolvimento-de-IA/commit/61c66101ba401d631f75684c665f4f4e175f744a)
(`ia-para-produtos-desafio-clusterizacao-hierarquica/desafio_clusterizacao_hierarquica.ipynb`),
que também trouxe o `species_dataset.csv` oficial usado aqui.

## Onde a nossa entrega é mais completa

| Ponto | Resolução oficial | Nossa entrega |
| --- | --- | --- |
| Número final de grupos | Otimiza k entre 10 e 200 com Optuna e escolhe **k=197** (silhueta 0,1445). Depois corta o dendrograma em `height=1` e obtém **576 grupos**. | **k=10**, o mínimo pedido no enunciado. A varredura vai até k=160 e explica por que a silhueta sobe com k. |
| Variável `has_wings` | **Descartada**: não está em `numeric_features` nem em `categorical_features`, então o `ColumnTransformer` a ignora. | Incluída como booleana (0/1). |
| Justificativa do recorte | “Melhor silhueta” — métrica que favorece k grande e não corresponde ao pedido. | Silhueta + Calinski-Harabasz + Davies-Bouldin + decisão explícita pelo mínimo do enunciado; no sintético, ARI contra a verdade-terreno. |
| Interpretação dos grupos | Não há: o notebook termina em `## Conclusão do Projeto` vazio. | Perfis por cluster, nomes de ordens, heatmap de z-scores, PCA, silhueta por cluster, distribuições, frequências e leitura das fusões. |
| Dendrograma | Truncado em p=200, sem linha de corte; o corte por altura produz 576 grupos. | Truncado com linha de corte em k=10 + árvore completa; altura de cada fusão analisada. |
| Divisivo | Testado via Optuna (BisectingKMeans, melhor k=10, silhueta 0,075). | Reproduzido e comparado **no mesmo k**: divisivo 0,069 vs Ward 0,042. |
| Relatório | Só o notebook, com saídas do Optuna. | `reports/relatorio.md` gerado pela pipeline + CSVs + 10 figuras versionadas. |
| Testes / CI | Nenhum. | 65 testes, `ruff`, CI em 3.11/3.12/3.13. |
| Reprodutibilidade | Optuna com 760+ trials; saídas dependem da ordem dos trials. | Pipeline determinística (semente fixa), sem rede. |

## O que a oficial tem e nós não

- **EDA mais visual**: countplots por categoria, histogramas com KDE, boxplots por
  `nocturnal`/`skin_type` e `pairplot`. Equivalentes nossos: heatmap de correlação, distribuições
  por cluster e composição categórica. Um `pairplot` seria o único extra genuíno.
- **Plotly interativo** nos cruzamentos cluster × atributo. Estética, não análise.
- **`optimal_ordering=True`** no `linkage`: só afeta a ordem das folhas do dendrograma.

## Por que a silhueta oficial é maior (0,144 vs 0,042)

Não é qualidade melhor: é **tamanho de k**. Com 197 grupos, cada ponto fica perto do próprio
centroide e longe dos outros por construção. Na nossa varredura com a mesma base:

| k | 4 | 6 | 10 | 20 | 40 | 80 | 160 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| silhueta | 0,049 | 0,069 | 0,042 | 0,047 | 0,059 | 0,089 | 0,125 |

A curva sobe com k — o “melhor” k=197 é só o limite superior da busca. Além disso, os perfis dos
10 clusters mostram atributos praticamente independentes (todos com ~30% de asas, ~40% noturnos,
~15% venenosos), o que confirma: **a base oficial tem pouca estrutura de agrupamento**; o mínimo
de 10 grupos do enunciado é uma exigência didática, não um fato dos dados.

## Erro identificado na oficial

1. `has_wings` fica de fora do `ColumnTransformer` (variável existente no CSV e nunca usada).
2. O critério de escolha (maximizar silhueta com k livre até 200) contradiz o enunciado
   (“pelo menos 10”, recomendado 10) e produz 197 grupos — e depois 576 no `cut_tree`.
3. O notebook não conclui: a última seção está vazia.
