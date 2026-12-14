# Clusterização hierárquica de espécies fictícias

[![CI](https://github.com/diegobelarmino/clusterizacao-hierarquica-especies/actions/workflows/ci.yml/badge.svg)](https://github.com/diegobelarmino/clusterizacao-hierarquica-especies/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Pipeline completo de aprendizado não supervisionado sobre 600 espécies fictícias: EDA,
pré-processamento, **clusterização hierárquica (Ward)**, dendrogramas, corte em 10 grupos,
perfilagem dos clusters e uma leitura taxonômica dos agrupamentos.

Desafio da formação de Machine Learning da [Rocketseat](https://app.rocketseat.com.br/projects/desenvolvimento-de-ia-clusterizacao-hierarquica).

## O achado principal

O recorte que o enunciado pede (≥ 10 grupos) **não é** o que a geometria prefere — e isso é
esperado, não é bug:

| Leitura | k | Silhueta | ARI vs. ordens reais |
| --- | ---: | ---: | ---: |
| Máximo geométrico (silhueta) | 4 | **0,360** | 0,177 |
| Melhor recuperação das ordens | 11 | 0,301 | **0,650** |
| **Entregue (mínimo do enunciado)** | **10** | **0,300** | **0,638** |

A silhueta mede separação no espaço de atributos; com 12 ordens latentes, agrupar em 4 é
"fácil" e esconde estrutura. O ARI só pode ser calculado porque o dataset é sintético — e ele
mostra que o recorte em 10–11 grupos é o que de fato reconstrói as ordens. O relatório completo
traz a varredura de k de 4 a 14 com as três métricas.

## Dataset

| Coluna | Tipo | Descrição |
| --- | --- | --- |
| `species_id` | texto | identificador único (`SP001`…) |
| `body_mass_kg` | float | massa corporal média |
| `num_legs` | int | membros locomotores (0, 2, 4, 6) |
| `has_wings` | bool | possui asas |
| `tail_length_cm` | float | comprimento da cauda |
| `eye_count` | int | quantidade de olhos |
| `nocturnal` | bool | hábito noturno |
| `avg_lifespan_years` | float | expectativa de vida |
| `has_venom` | bool | possui veneno |
| `diet_type` | categórico | herbivore, carnivore, omnivore |
| `skin_type` | categórico | fur, scales, feathers, skin |
| `social_behavior` | categórico | solitary, pair-living, group-living |

> **Fonte dos dados.** O CSV oficial é distribuído no zip de *Recursos* do desafio (download
> autenticado). Como ele não estava disponível no ambiente, a pipeline foi executada com um
> substituto sintético de mesma estrutura, gerado por `especies.dados.gerar_dataset` com 12
> ordens latentes. Para rodar com o arquivo oficial:
>
> ```bash
> python -m especies --dados data/seu_arquivo.csv
> ```
>
> Todo o relatório, as figuras e os CSVs são regerados; a seção de ARI simplesmente desaparece,
> porque só existe com a verdade-terreno do sintético.

## Método

1. **Padronização** — as cinco numéricas entram em z-score; booleanas e categorias (one-hot)
   entram como 0/1. Sem isso `body_mass_kg` (até milhares) dominaria a distância euclidiana de
   `eye_count` (0 a 4).
2. **Linkage** — Ward, complete, average e single são comparados com o mesmo k. Ward venceu em
   silhueta (0,300 contra 0,266 / 0,231 / 0,134); a correlação cofenética de cada método fica no
   relatório como medida de fidelidade da árvore.
3. **Corte** — `fcluster` com critério `maxclust` em k=10.
4. **Perfilagem** — médias, frequências e moda por cluster; z-scores para o heatmap.
5. **Nomeação** — regras determinísticas traduzem o perfil em nomes de ordens fictícias
   (didático, não taxonomia real).

## Resultados

| Cluster | Ordem sugerida | n | Massa média (kg) | Pernas | % asas | Dieta dominante |
| ---: | --- | ---: | ---: | ---: | ---: | --- |
| 1 | Megaherbivora | 41 | 616,79 | 4 | 2% | herbivore |
| 2 | Hexapoda | 104 | 0,24 | 6 | 13% | carnivore |
| 3 | Serpentia | 58 | 2,06 | 0 | 3% | carnivore |
| 4 | Fossoria | 45 | 0,18 | 4 | 4% | carnivore |
| 5 | Gregaria | 58 | 0,83 | 4 | 7% | herbivore |
| 6 | Socialis | 54 | 34,14 | 2 | 2% | omnivore |
| 7 | Serpentia 2 | 44 | 6,79 | 0 | 5% | carnivore |
| 8 | Volantia | 102 | 2,26 | 2 | 76% | carnivore |
| 9 | Noctivolantia | 42 | 0,74 | 2 | 90% | omnivore |
| 10 | Volantia 2 | 52 | 0,63 | 2 | 94% | omnivore |

### Dendrograma com corte em 10 grupos

![Dendrograma truncado](reports/figuras/dendrograma.png)

### Traços médios por cluster (z-score)

![Heatmap de perfis](reports/figuras/heatmap_perfis.png)

### Estrutura no plano principal

![PCA](reports/figuras/pca_especies.png)

### Coesão por cluster

![Silhueta por cluster](reports/figuras/silhueta_clusters.png)

Mais figuras em [`reports/figuras/`](reports/figuras): dendrograma completo, comparação entre
linkages, varredura de k, distribuições e composição categórica.

## Como rodar

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"

python -m especies                       # sintético → figures + relatório
python -m especies --dados data/x.csv    # dataset oficial
python -m especies --k 12                # outro recorte
pytest && ruff check .
```

Saídas: `reports/relatorio.md`, `reports/perfis_clusters.csv`,
`reports/ordens_sugeridas.csv` e 9 figuras em `reports/figuras/`.

## Estrutura

```text
src/especies/
  dados.py       # schema, validação e gerador sintético (12 ordens)
  preparo.py     # padronização + one-hot estável
  hierarquica.py # linkage, cophenética, cortes por k e por distância
  avaliacao.py   # silhueta, CH, DB, ARI/NMI, varredura de k
  perfil.py      # perfis, z-scores e traços marcantes
  taxonomia.py   # nomeação das ordens por regras
  graficos.py    # 9 figuras
  relatorio.py   # relatório em Markdown
  cli.py         # python -m especies
tests/           # 65 testes, sem rede
reports/         # relatório, CSVs e figuras (versionados)
data/            # dataset sintético gerado
```

## Checklist do desafio

| Tarefa | Onde está |
| --- | --- |
| Carregar e explorar o dataset | `especies/preparo.py::descrever`, seção *Dataset* e validação em `dados.py` |
| Aplicar clusterização hierárquica | `hierarquica.py` + comparação de 4 linkages |
| Gerar e interpretar dendrogramas | `graficos.py::dendrograma` e `dendrograma_completo`, seção *Dendrogramas* |
| Corte para ≥ 10 clusters | `cli.py` (k=10) + varredura de 4 a 14 |
| Identificar e descrever os grupos | `perfil.py` + `taxonomia.py`, seção *Perfis por cluster* |
| Análise e relações evolutivas | seção *Leitura evolutiva simulada* (alturas de fusão) + *Limitações* |

## Limitações

- Dados sintéticos: qualquer narrativa evolutiva é didática, não biológica.
- Agrupamento hierárquico impõe uma árvore; ele organiza por similaridade, não prova ancestralidade.
- One-hot trata `fur` e `scales` como equidistantes, ignorando relações biológicas plausíveis.
- O corte em k fixo ignora a altura natural das fusões — por isso a varredura e o dendrograma
  acompanham o resultado.

## Licença

MIT © Diego Belarmino
