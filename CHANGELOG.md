# Changelog

Todas as mudanças relevantes deste projeto são registradas aqui.
O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/).

## [Não lançado]

### Adicionado

- Dataset oficial (`data/especies_oficial.csv`) da resolução da Rocketseat; `python -m especies`
  usa-o por padrão e cai no sintético se ele não existir.
- Comparação aglomerativo × divisivo (BisectingKMeans) no mesmo k.
- Heatmap de correlação de Pearson entre atributos.
- Varredura de k estendida até 160 para mostrar que a silhueta cresce com k.
- `docs/comparacao-oficial.md` com a comparação item a item contra o notebook oficial.
- Gerador sintético com 12 ordens latentes e ruído controlado (`especies.dados`), usado como
  substituto do dataset oficial.
- Comparação de quatro linkages (Ward, complete, average, single) por silhueta e correlação
  cofenética; Ward vence em silhueta neste dataset.
- Varredura de k (4 a 14) com silhueta, Calinski-Harabasz, Davies-Bouldin e ARI/NMI contra a
  ordem latente.
- Dendrogramas (truncado e completo), heatmap de z-scores, PCA, silhueta por cluster,
  distribuições e composição categórica — 9 figuras versionadas.
- Nomeação taxonômica determinística dos clusters por regras de traços dominantes.
- Relatório em Markdown gerado pela pipeline, com tabelas, figuras, leitura evolutiva e limitações.
- 65 testes cobrindo schema, preparo, hierarquia, avaliação, perfis, taxonomia e CLI.

## [0.1.0] - 2026-12-14

### Adicionado

- Primeira versão da pipeline de clusterização hierárquica e do relatório.
