"""Configurações compartilhadas do Nível 5 (RAG)."""
from pathlib import Path

PASTA = Path(__file__).parent
PASTA_DOCS = PASTA / "docs"
PASTA_BASE = PASTA / "chroma_db"      # base vetorial em disco (fica fora do Git)

MODELO = "claude-haiku-5-5"
PRECO_ENTRADA = 0.10 / 1_000_000
PRECO_SAIDA = 0.50 / 1_000_000

EMBED_MODELO = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
COLECAO = "metricas"
TOP_K = 3
DISTANCIA_MAX = None    # sem corte por enquanto; na sessão 38 você mede e define