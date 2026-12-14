# AGENTS.md

Instruções para agentes de código que trabalharem neste repositório.

## Comandos

```bash
pip install -e ".[dev]"   # instala com dependências de desenvolvimento
pytest                    # testes
ruff check .              # lint
ruff format .             # formata
python -m especies        # pipeline completa: dados → figuras → relatório
```

## Regras

- Código, docstrings, mensagens e documentação em **português**; nomes de variáveis/funções
  também em português, exceto termos consagrados (`linkage`, `cluster`, `z-score`).
- Type hints em toda função pública; `from __future__ import annotations` no topo.
- Determinismo: qualquer sorteio usa semente explícita; a pipeline não pode depender de rede.
- Mudança de comportamento exige teste em `tests/test_<modulo>.py`.
- Figuras e relatório são **versionados** (`reports/`) — após mudar a pipeline, rode
  `python -m especies` e faça commit dos artefatos atualizados.
- Não altere os nomes das colunas do schema: o dataset oficial depende deles.

## Estrutura

```text
src/especies/
  dados.py       # schema, validação e gerador sintético (12 ordens)
  preparo.py     # padronização + one-hot estável
  hierarquica.py # linkage, cophenética, cortes
  avaliacao.py   # silhueta, CH, DB, ARI/NMI, varredura de k
  perfil.py      # perfis, z-scores, traços marcantes
  taxonomia.py   # nomeação das ordens
  graficos.py    # figuras do relatório
  relatorio.py   # Markdown
  cli.py         # python -m especies
tests/           # pytest, sem rede
reports/         # relatório, CSVs e figuras
data/            # dataset sintético gerado
```

## Antes de concluir uma tarefa

Rode `pytest` e `ruff check .`. Se a pipeline mudou, regenere `reports/` e atualize o README
(tabela de resultados e seção "O achado principal").
