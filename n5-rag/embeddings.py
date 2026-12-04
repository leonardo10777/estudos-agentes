"""Embeddings locais e gratuitos com fastembed (roda no seu computador)."""
import numpy as np
from fastembed import TextEmbedding

from config import EMBED_MODELO

_modelo = None


def modelo():
    """Carrega o modelo uma vez só. Na 1ª vez, baixa os arquivos (cerca de 220 MB)."""
    global _modelo
    if _modelo is None:
        _modelo = TextEmbedding(EMBED_MODELO)
    return _modelo


def embed(textos):
    """Devolve uma matriz (n, dimensão) com vetores de comprimento 1."""
    vetores = np.array(list(modelo().embed(list(textos))), dtype="float32")
    normas = np.linalg.norm(vetores, axis=1, keepdims=True)
    return vetores / normas