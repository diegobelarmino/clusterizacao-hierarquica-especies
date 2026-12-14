# Clusterização hierárquica de espécies fictícias

Relatório gerado em 2026-12-14 por `python -m especies`. Fonte dos dados: **sintético (semente=42) — especies_sintetico.csv**.

## Resumo

| Indicador | Valor |
| --- | ---: |
| Espécies analisadas | 600 |
| Clusters (k) | 10 |
| Silhueta | 0,3000 |
| Calinski-Harabasz | 190,9 |
| Davies-Bouldin | 1,403 |
| ARI vs. ordem latente | 0,6384 |
| NMI vs. ordem latente | 0,7897 |
| ARI em k=4 vs. ordem latente | 0,1771 |

A silhueta mede coesão e separação geométrica (de -1 a 1); valores entre 0,25 e 0,5 são típicos em dados biológicos com sobreposição real entre grupos. Calinski-Harabasz e Davies-Bouldin são usados só para comparar recortes, não como prova de número “certo” de grupos.

## Como os grupos foram obtidos

1. **Padronização**: as cinco variáveis numéricas entram em z-score; booleanas e categorias (one-hot) entram como 0/1. Sem isso, `body_mass_kg` (até milhares) domina a distância euclidiana de `eye_count` (0 a 4).
2. **Linkage**: comparamos Ward, complete, average e single com o mesmo k. O método escolhido é o de **maior silhueta**; a **correlação cofenética** aparece na tabela como medida de fidelidade da árvore às distâncias originais.
3. **Corte**: a árvore é cortada em k grupos (`fcluster`, critério `maxclust`). O valor usado é k=10, o mínimo sugerido pelo enunciado.

### Comparação entre métodos

| metodo | cophenetica | silhueta | calinski_harabasz | davies_bouldin |
| --- | --- | --- | --- | --- |
| average | 0,8961 | 0,2310 | 123,0188 | 1,0618 |
| complete | 0,8523 | 0,2655 | 148,9901 | 1,4891 |
| ward | 0,8112 | 0,3000 | 190,8839 | 1,4027 |
| single | 0,8015 | 0,1342 | 68,3526 | 0,8893 |

Ward maximiza a homogeneidade interna e tende a produzir grupos de tamanho parecido; single encadeia pontos próximos e costuma gerar um cluster gigante — visível na silhueta baixa.

### Varredura de k

| k | silhueta | calinski_harabasz | davies_bouldin | ari | nmi |
| --- | --- | --- | --- | --- | --- |
| 4 | 0,3598 | 251,0101 | 0,9367 | 0,1771 | 0,5606 |
| 5 | 0,3053 | 243,9454 | 1,2361 | 0,3219 | 0,6853 |
| 6 | 0,3017 | 229,6773 | 1,2542 | 0,4234 | 0,7436 |
| 7 | 0,3005 | 222,4073 | 1,1555 | 0,4512 | 0,7788 |
| 8 | 0,3096 | 215,8451 | 1,2473 | 0,5596 | 0,8258 |
| 9 | 0,2978 | 203,2187 | 1,4597 | 0,6211 | 0,7995 |
| 10 | 0,3000 | 190,8839 | 1,4027 | 0,6384 | 0,7897 |
| 11 | 0,3013 | 180,8761 | 1,3760 | 0,6501 | 0,7780 |
| 12 | 0,2622 | 171,3108 | 1,5445 | 0,6221 | 0,7594 |
| 13 | 0,2668 | 163,6132 | 1,4943 | 0,6332 | 0,7520 |
| 14 | 0,2760 | 157,2849 | 1,4337 | 0,6335 | 0,7453 |

A silhueta é máxima em **k=4**. O recorte entregue usa k=10, o mínimo pedido pelo enunciado. Contra a ordem latente (só conhecida porque o dataset é sintético), o ARI cresce até **k=11** — ou seja, há estrutura além do que o recorte pedido captura, e a silhueta sozinha subestima a granularidade real.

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
| 1 | Megaherbivora | massa corporal alta e dieta herbívora |
| 2 | Hexapoda | seis membros |
| 3 | Serpentia | sem membros e cobertura de escamas |
| 4 | Fossoria | ausência de olhos |
| 5 | Gregaria | vida em grupo |
| 6 | Socialis | vida em grupo com dieta onívora |
| 7 | Serpentia 2 | sem membros e cobertura de escamas |
| 8 | Volantia | maioria com asas |
| 9 | Noctivolantia | maioria com asas e hábito noturno |
| 10 | Volantia 2 | maioria com asas |

Os nomes são rótulos didáticos derivados dos traços dominantes de cada cluster — não são táxons reais.

## Perfis por cluster

| cluster | n | body_mass_kg | num_legs | pct_has_wings | pct_nocturnal | pct_has_venom | avg_lifespan_years | diet_type | skin_type | social_behavior |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 41 | 616,79 | 4,00 | 2,44 | 12,20 | 2,44 | 43,65 | herbivore | fur | group-living |
| 2 | 104 | 0,24 | 6,00 | 12,50 | 42,31 | 21,15 | 3,86 | carnivore | scales | solitary |
| 3 | 58 | 2,06 | 0,03 | 3,45 | 43,10 | 37,93 | 8,59 | carnivore | scales | solitary |
| 4 | 45 | 0,18 | 3,91 | 4,44 | 66,67 | 11,11 | 5,60 | carnivore | fur | solitary |
| 5 | 58 | 0,83 | 3,93 | 6,90 | 25,86 | 0,00 | 4,15 | herbivore | fur | group-living |
| 6 | 54 | 34,14 | 1,93 | 1,85 | 24,07 | 5,56 | 28,71 | omnivore | fur | group-living |
| 7 | 44 | 6,79 | 0,00 | 4,55 | 34,09 | 9,09 | 9,96 | carnivore | scales | group-living |
| 8 | 102 | 2,26 | 1,98 | 76,47 | 18,63 | 2,94 | 11,39 | carnivore | feathers | pair-living |
| 9 | 42 | 0,74 | 1,95 | 90,48 | 61,90 | 0,00 | 13,17 | omnivore | fur | solitary |
| 10 | 52 | 0,63 | 2,12 | 94,23 | 25,00 | 1,92 | 9,40 | omnivore | feathers | solitary |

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
| 1 | 0,519 | 0,282 | 0,637 | 41 |
| 4 | 0,446 | 0,189 | 0,585 | 45 |
| 3 | 0,397 | 0,117 | 0,541 | 58 |
| 2 | 0,387 | 0,190 | 0,488 | 104 |
| 5 | 0,376 | -0,054 | 0,548 | 58 |
| 6 | 0,290 | -0,081 | 0,474 | 54 |
| 9 | 0,236 | 0,022 | 0,400 | 42 |
| 7 | 0,204 | -0,047 | 0,318 | 44 |
| 8 | 0,138 | -0,177 | 0,259 | 102 |
| 10 | 0,095 | -0,343 | 0,216 | 52 |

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
| 1 | 45,216 | 0,000 |
| 2 | 43,007 | -2,209 |
| 3 | 33,676 | -9,331 |
| 4 | 23,823 | -9,853 |
| 5 | 18,472 | -5,351 |
| 6 | 17,306 | -1,166 |
| 7 | 15,347 | -1,959 |
| 8 | 11,588 | -3,759 |
| 9 | 9,940 | -1,648 |
| 10 | 9,487 | -0,453 |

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
