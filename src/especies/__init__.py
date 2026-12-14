"""Clusterização hierárquica de espécies fictícias (desafio Rocketseat)."""

from .avaliacao import comparar_linkages, concordancia, metricas, varredura_k
from .dados import COLUNAS, carregar, gerar_dataset, validar
from .hierarquica import calcular_linkage, cortar_em_k, cortar_por_distancia
from .perfil import perfis
from .preparo import matriz
from .taxonomia import nomear

__version__ = "0.1.0"

__all__ = [
    "COLUNAS",
    "calcular_linkage",
    "carregar",
    "comparar_linkages",
    "concordancia",
    "cortar_em_k",
    "cortar_por_distancia",
    "gerar_dataset",
    "matriz",
    "metricas",
    "nomear",
    "perfis",
    "validar",
    "varredura_k",
    "__version__",
]
