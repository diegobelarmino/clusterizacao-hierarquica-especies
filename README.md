# Clusterização hierárquica de espécies fictícias

[![CI](https://github.com/diegobelarmino/clusterizacao-hierarquica-especies/actions/workflows/ci.yml/badge.svg)](https://github.com/diegobelarmino/clusterizacao-hierarquica-especies/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Pipeline completa de aprendizado não supervisionado sobre as 600 espécies fictícias do
desafio: validação do schema, EDA, pré-processamento, **clusterização hierárquica aglomerativa
(Ward) e divisiva (BisectingKMeans)**, dendrogramas, corte em 10 grupos, perfilagem dos
clusters e leitura taxonômica.

Desafio da formação de Machine Learning da [Rocketseat](https://app.rocketseat.com.br/projects/desenvolvimento-de-ia-clusterizacao-hierarquica).
Comparação item a item com a resolução oficial em [`docs/comparacao-oficial.md`](docs/comparacao-oficial.md).

## O achado principal

Ao contrário do que o enunciado sugere, a base oficial tem **pouca estrutura de agrupamento** —
e as métricas denunciam isso:

| Leitura | k | Silhueta | Observação |
| --- | ---: | ---: | --- |
| Corte entregue (mínimo do enunciado) | 10 | 0,042 | aglomerativo (Ward) |
| Mesmo k, divisivo | 10 | 0,069 | BisectingKMeans |
| Busca livre da silhueta (até k=160) | 160 | 0,125 | cresce com k |
| Resolução oficial (Optuna) | 197 | 0,145 | limite superior da busca |

A silhueta **sobe com k** (0,049 em k=4 → 0,125 em k=160): maximizá-la sem limite produz 197
grupos, como fez a resolução oficial — e não é possível interpretar 197 ordens. Os perfis dos
10 clusters confirmam: todos têm ~30% de asas, ~40% noturnos e ~15% venenosos. O recorte em
k=10 atende ao enunciado de forma explícita, e o relatório mostra a curva inteira.

**Validação do método.** Sem `--dados`, a pipeline roda num substituto sintético com 12 ordens
latentes: silhueta 0,300, ARI 0,638 contra a verdade-terreno em k=10 (0,650 em k=11). Ou seja, o
método **recupera estrutura quando ela existe** — o resultado fraco na base oficial é dos dados,
não da pipeline.

## Dataset

CSV oficial: `data/especies_oficial.csv`, de
[`rocketseat-education/Desenvolvimento-de-IA`](https://github.com/rocketseat-education/Desenvolvimento-de-IA/commit/61c66101ba401d631f75684c665f4f4e175f744a).

| Coluna | Tipo | Descrição |
| --- | --- | --- |
| `species_id` | texto | identificador único (`SP000`…) |
| `body_mass_kg` | float | massa corporal média |
| `num_legs` | int | membros locomotores |
| `has_wings` | bool | possui asas |
| `tail_length_cm` | float | comprimento da cauda |
| `eye_count` | int | quantidade de olhos |
| `nocturnal` | bool | hábito noturno |
| `avg_lifespan_years` | float | expectativa de vida |
| `has_venom` | bool | possui veneno |
| `diet_type` | categórico | herbivore, carnivore, omnivore |
| `skin_type` | categórico | fur, scales, feathers, skin |
| `social_behavior` | categórico | solitary, pair-living, group-living |

`--dados` aceita qualquer CSV com esse schema; sem ele, a pipeline usa
`data/especies_oficial.csv` se existir, senão gera o sintético.

## Método

1. **Padronização** — cinco numéricas em z-score; booleanas e one-hot (3 categorias) como 0/1.
   Sem isso `body_mass_kg` (5–127) domina a distância de `eye_count` (0–4).
2. **Linkage** — Ward, complete, average e single comparados com o mesmo k; o método escolhido é
   o de maior silhueta, e a correlação cofenética de cada um fica no relatório como fidelidade
   da árvore.
3. **Corte** — `fcluster` com `maxclust` em k=10.
4. **Perfilagem** — médias, frequências e moda por cluster; z-scores para o heatmap.
5. **Nomeação** — regras determinísticas traduzem o perfil em nomes de ordens fictícias.

## Resultados (k=10, base oficial)

| Cluster | Ordem sugerida | n | Massa média (kg) | Pernas (média) | % asas | Dieta dominante |
| ---: | --- | ---: | ---: | ---: | ---: | --- |
| 1 | Hexapoda | 43 | 77,63 | 5,0 | 33% | carnivore |
| 2 | Omnivora | 89 | 45,92 | 3,5 | 26% | omnivore |
| 3 | Hexapoda 2 | 54 | 43,07 | 6,9 | 30% | omnivore |
| 4 | Hexapoda 3 | 94 | 38,09 | 6,0 | 20% | herbivore |
| 5 | Omnivora 2 | 43 | 51,34 | 1,6 | 23% | omnivore |
| 6 | Herbivora | 62 | 59,12 | 2,3 | 42% | herbivore |
| 7 | Fossoria | 54 | 45,21 | 4,3 | 30% | herbivore |
| 8 | Herbivora 2 | 73 | 56,05 | 3,6 | 26% | herbivore |
| 9 | Gregaria | 39 | 30,85 | 1,3 | 31% | herbivore |
| 10 | Carnivora | 49 | 59,80 | 3,4 | 33% | carnivore |

Métricas: silhueta 0,0418 · Calinski-Harabasz 31,31 · Davies-Bouldin 2,427.

### Dendrograma com corte em 10 grupos

![Dendrograma truncado](reports/figuras/dendrograma.png)

### Traços médios por cluster (z-score)

![Heatmap de perfis](reports/figuras/heatmap_perfis.png)

### Estrutura no plano principal

![PCA](reports/figuras/pca_especies.png)

### Coesão por cluster

![Silhueta por cluster](reports/figuras/silhueta_clusters.png)

Mais figuras em [`reports/figuras/`](reports/figuras): dendrograma completo, comparação entre
linkages, varredura de k (4 a 160), correlação, distribuições e composição categórica.

## Comparação com a resolução oficial

Resumo (detalhes em [`docs/comparacao-oficial.md`](docs/comparacao-oficial.md)):

- a oficial **descarta `has_wings`** (não entra no `ColumnTransformer`);
- maximiza silhueta com k livre até 200 e escolhe **197 grupos** — e depois corta o dendrograma
  em `height=1`, gerando 576 grupos; o notebook termina sem conclusão;
- a nossa entrega usa **k=10** (mínimo do enunciado), inclui `has_wings`, compara divisivo no
  mesmo k, gera relatório, figuras, testes e CI.

## Como rodar

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"

python -m especies                       # usa data/especies_oficial.csv
python -m especies --k 12                # outro recorte
python -m especies --dados data/outro.csv
pytest && ruff check .
```

Saídas: `reports/relatorio.md`, `reports/perfis_clusters.csv`,
`reports/ordens_sugeridas.csv` e 10 figuras em `reports/figuras/`.

## Estrutura

```text
src/especies/
  dados.py       # schema, validação e gerador sintético (12 ordens)
  preparo.py     # padronização + one-hot estável
  hierarquica.py # linkage, cophenética, cortes por k e por distância
  avaliacao.py   # silhueta, CH, DB, ARI/NMI, varredura de k, divisivo
  perfil.py      # perfis, z-scores e traços marcantes
  taxonomia.py   # nomeação das ordens por regras
  graficos.py    # 10 figuras
  relatorio.py   # relatório em Markdown
  cli.py         # python -m especies
tests/           # 65 testes, sem rede
reports/         # relatório, CSVs e figuras (versionados)
docs/            # comparação com a resolução oficial
data/            # dataset oficial + sintético de validação
```

## Checklist do desafio

| Tarefa | Onde está |
| --- | --- |
| Carregar e explorar o dataset | `dados.py` (validação) + correlação e `preparo.descrever` |
| Aplicar clusterização hierárquica | `hierarquica.py` (4 linkages) + `avaliacao.comparar_divisivo` |
| Gerar e interpretar dendrogramas | `dendrograma`, `dendrograma_completo` e seção *Dendrogramas* |
| Corte para ≥ 10 clusters | `cli.py` (k=10) + varredura de 4 a 160 |
| Identificar e descrever os grupos | `perfil.py` + `taxonomia.py`, seção *Perfis por cluster* |
| Análise e relações evolutivas | seção *Leitura evolutiva simulada* + *Limitações* |

## Limitações

- A base oficial tem atributos praticamente independentes; os grupos em k=10 são um recorte
  didático, não ordens naturais.
- Agrupamento hierárquico impõe uma árvore; organiza por similaridade, não prova ancestralidade.
- One-hot trata `fur` e `scales` como equidistantes.
- O corte em k fixo ignora a altura natural das fusões — por isso a varredura e o dendrograma
  acompanham o resultado.

## Licença

MIT © Diego Belarmino
