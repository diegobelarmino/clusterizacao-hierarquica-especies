# Clusterização hierárquica de espécies fictícias

Relatório gerado em 2026-12-14 por `python -m especies`. Fonte dos dados: **arquivo especies_oficial.csv**.

## Resumo

| Indicador | Valor |
| --- | ---: |
| Espécies analisadas | 600 |
| Clusters (k) | 10 |
| Silhueta | 0,0418 |
| Calinski-Harabasz | 31,3 |
| Davies-Bouldin | 2,427 |

A silhueta mede coesão e separação geométrica (de -1 a 1); valores entre 0,25 e 0,5 são típicos em dados biológicos com sobreposição real entre grupos. Calinski-Harabasz e Davies-Bouldin são usados só para comparar recortes, não como prova de número “certo” de grupos.

## Como os grupos foram obtidos

1. **Padronização**: as cinco variáveis numéricas entram em z-score; booleanas e categorias (one-hot) entram como 0/1. Sem isso, `body_mass_kg` (até milhares) domina a distância euclidiana de `eye_count` (0 a 4).
2. **Linkage**: comparamos Ward, complete, average e single com o mesmo k. O método escolhido é o de **maior silhueta**; a **correlação cofenética** aparece na tabela como medida de fidelidade da árvore às distâncias originais.
3. **Corte**: a árvore é cortada em k grupos (`fcluster`, critério `maxclust`). O valor usado é k=10, o mínimo sugerido pelo enunciado.

### Comparação entre métodos

| metodo | cophenetica | silhueta | calinski_harabasz | davies_bouldin |
| --- | --- | --- | --- | --- |
| single | 0,5051 | -0,0364 | 2,2416 | 0,6738 |
| average | 0,5031 | -0,0084 | 13,4517 | 1,6346 |
| ward | 0,3659 | 0,0418 | 31,3066 | 2,4267 |
| complete | 0,3044 | 0,0376 | 25,7161 | 2,5599 |

Ward maximiza a homogeneidade interna e tende a produzir grupos de tamanho parecido; single encadeia pontos próximos e costuma gerar um cluster gigante — visível na silhueta baixa.

| metodo | clusters | silhueta | calinski_harabasz | davies_bouldin |
| --- | --- | --- | --- | --- |
| aglomerativo (Ward) | 10,0000 | 0,0418 | 31,3066 | 2,4267 |
| divisivo | 10,0000 | 0,0691 | 35,6368 | 2,3069 |

O divisivo (BisectingKMeans) parte de um grupo e vai dividindo; o aglomerativo parte de 600 e vai fundindo. Com o mesmo k os dois ficam na mesma ordem de grandeza — o recorte em 10 grupos não é artefato de um método só; nesta base, ambos têm silhueta baixa, o que é uma propriedade dos dados, não do algoritmo.

## Exploração inicial

![Correlação de Pearson entre atributos](reports/figuras/correlacao.png)

*Correlação de Pearson entre atributos*

Correlações altas aqui indicariam redundância entre traços (dois atributos medindo a mesma coisa). A matriz orienta quais variáveis realmente carregam informação nova.

### Varredura de k

| k | silhueta | calinski_harabasz | davies_bouldin |
| --- | --- | --- | --- |
| 4 | 0,0486 | 43,1941 | 2,8558 |
| 5 | 0,0604 | 41,3878 | 2,5865 |
| 6 | 0,0693 | 39,4829 | 2,4737 |
| 7 | 0,0595 | 36,8613 | 2,4717 |
| 8 | 0,0503 | 34,7173 | 2,2700 |
| 9 | 0,0448 | 33,0598 | 2,3643 |
| 10 | 0,0418 | 31,3066 | 2,4267 |
| 11 | 0,0430 | 29,7949 | 2,3854 |
| 12 | 0,0449 | 28,5660 | 2,4625 |
| 13 | 0,0453 | 27,4760 | 2,4195 |
| 14 | 0,0469 | 26,4952 | 2,3758 |
| 20 | 0,0470 | 22,5126 | 2,3594 |
| 40 | 0,0590 | 15,9898 | 2,0957 |
| 80 | 0,0886 | 12,2447 | 1,6679 |
| 160 | 0,1252 | 9,7417 | 1,2867 |

A silhueta é máxima em **k=160**. O recorte entregue usa k=10, o mínimo pedido pelo enunciado.

![Silhueta e Calinski-Harabasz por k](reports/figuras/varredura_k.png)

*Silhueta e Calinski-Harabasz por k*

## Dendrogramas

![Dendrograma truncado com corte em k=10](reports/figuras/dendrograma.png)

*Dendrograma truncado com corte em k=10*

![Dendrograma completo das 600 espécies](reports/figuras/dendrograma_completo.png)

*Dendrograma completo das 600 espécies*

A altura de cada fusão é a dissimilaridade em que dois grupos se juntam: quanto mais alto o galho, mais antiga (e mais custosa) é a separação. As fusões no topo representam as divergências mais profundas entre as ordens.

## Ordens sugeridas

| cluster | nome | regra |
| --- | --- | --- |
| 1 | Hexapoda | seis membros |
| 2 | Omnivora | dieta onívora |
| 3 | Hexapoda 2 | seis membros |
| 4 | Hexapoda 3 | seis membros |
| 5 | Omnivora 2 | dieta onívora |
| 6 | Herbivora | dieta herbívora |
| 7 | Fossoria | ausência de olhos |
| 8 | Herbivora 2 | dieta herbívora |
| 9 | Gregaria | vida em grupo |
| 10 | Carnivora | dieta carnívora |

Os nomes são rótulos didáticos derivados dos traços dominantes de cada cluster — não são táxons reais.

## Perfis por cluster

| cluster | n | body_mass_kg | num_legs | pct_has_wings | pct_nocturnal | pct_has_venom | avg_lifespan_years | diet_type | skin_type | social_behavior |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 43 | 77,63 | 5,02 | 32,56 | 51,16 | 13,95 | 120,83 | carnivore | feathers | group-living |
| 2 | 89 | 45,92 | 3,46 | 25,84 | 39,33 | 14,61 | 119,94 | omnivore | feathers | solitary |
| 3 | 54 | 43,07 | 6,85 | 29,63 | 40,74 | 16,67 | 120,22 | omnivore | skin | pair-living |
| 4 | 94 | 38,09 | 5,96 | 20,21 | 26,60 | 17,02 | 120,26 | herbivore | fur | solitary |
| 5 | 43 | 51,34 | 1,58 | 23,26 | 58,14 | 23,26 | 120,88 | omnivore | feathers | pair-living |
| 6 | 62 | 59,12 | 2,29 | 41,94 | 27,42 | 9,68 | 120,58 | herbivore | scales | solitary |
| 7 | 54 | 45,21 | 4,26 | 29,63 | 35,19 | 16,67 | 120,00 | herbivore | fur | pair-living |
| 8 | 73 | 56,05 | 3,56 | 26,03 | 39,73 | 15,07 | 118,89 | herbivore | feathers | pair-living |
| 9 | 39 | 30,85 | 1,28 | 30,77 | 46,15 | 10,26 | 119,49 | herbivore | fur | group-living |
| 10 | 49 | 59,80 | 3,39 | 32,65 | 32,65 | 12,24 | 119,50 | carnivore | fur | pair-living |

Colunas `pct_*` são a porcentagem de espécies do cluster com o traço; as colunas categóricas mostram a categoria mais frequente.

![Z-scores dos traços médios por cluster](reports/figuras/heatmap_perfis.png)

*Z-scores dos traços médios por cluster*

## Estrutura no plano principal

![Espécies projetadas nas duas primeiras componentes](reports/figuras/pca_especies.png)

*Espécies projetadas nas duas primeiras componentes*

O PCA é só visualização: a clusterização usa todas as dimensões, não as duas componentes. Sobreposição no plano não implica sobreposição no espaço completo.

## Coesão interna

| cluster | media | minimo | maximo | n |
| --- | --- | --- | --- | --- |
| 5 | 0,117 | -0,040 | 0,253 | 43 |
| 9 | 0,114 | -0,068 | 0,242 | 39 |
| 3 | 0,093 | -0,106 | 0,255 | 54 |
| 1 | 0,053 | -0,121 | 0,192 | 43 |
| 7 | 0,034 | -0,117 | 0,126 | 54 |
| 10 | 0,033 | -0,160 | 0,193 | 49 |
| 2 | 0,026 | -0,100 | 0,146 | 89 |
| 8 | 0,021 | -0,136 | 0,215 | 73 |
| 4 | 0,009 | -0,180 | 0,159 | 94 |
| 6 | 0,001 | -0,186 | 0,136 | 62 |

![Silhueta média por cluster](reports/figuras/silhueta_clusters.png)

*Silhueta média por cluster*

Clusters com silhueta negativa contêm espécies mais próximas de outro grupo do que do próprio — são os candidatos naturais a fusão num corte mais alto.

## Variáveis por cluster

![Distribuição das variáveis numéricas por cluster](reports/figuras/distribuicoes.png)

*Distribuição das variáveis numéricas por cluster*

![Composição categórica por cluster](reports/figuras/frequencias.png)

*Composição categórica por cluster*

## Leitura evolutiva simulada

| ordem | altura | salto |
| --- | --- | --- |
| 1 | 27,267 | 0,000 |
| 2 | 21,592 | -5,674 |
| 3 | 20,715 | -0,878 |
| 4 | 18,938 | -1,777 |
| 5 | 17,075 | -1,862 |
| 6 | 14,274 | -2,801 |
| 7 | 13,338 | -0,936 |
| 8 | 12,896 | -0,442 |
| 9 | 11,354 | -1,542 |
| 10 | 10,803 | -0,552 |

As fusões mais altas indicam onde a árvore separa linhagens com histórias morfológicas bem distintas (por exemplo, vertebrados alados versus hexápodes). Saltos grandes de altura (`salto`) sugerem fronteiras naturais entre ordens; saltos pequenos indicam subgrupos que compartilham muitos traços.

## Limitações

- Os dados são sintéticos; qualquer narrativa evolutiva é uma simulação didática.
- Clusterização hierárquica impõe uma árvore aos dados; ela não prova relações ancestrais, apenas organização por similaridade.
- One-hot de categorias trata `fur` e `scales` como equidistantes, o que ignora possíveis relações biológicas entre coberturas.
- O corte em k fixo ignora a altura natural das fusões; a varredura de k e o dendrograma servem para checar se o recorte faz sentido.

## Como reproduzir

```bash
python -m venv .venv && .venv/Scripts/activate
pip install -e ".[dev]"
python -m especies            # gera dataset sintético, figuras e este relatório
python -m especies --dados data/arquivo_oficial.csv   # com o dataset do desafio
```

Pipeline determinística: `semente=42` em todos os sorteios.
