"""Busca híbrida: embedding (Chroma) + BM25, combinadas por RRF."""
import re
import unicodedata

from rank_bm25 import BM25Okapi

import base

RRF_K = 60
CANDIDATOS_BM25 = None    # None = o BM25 devolve o mesmo numero de candidatos que a semantica (original)


def tokens(texto):
    """Minúsculas, sem acento, só letras e números: o BM25 compara palavras exatas."""
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]+", texto)


class BuscaHibrida:
    def __init__(self, colecao=None):
        self.colecao = colecao or base.abrir_colecao()
        dados = self.colecao.get(include=["documents", "metadatas"])
        self.ids, self.textos, self.metas = dados["ids"], dados["documents"], dados["metadatas"]
        self.bm25 = BM25Okapi([tokens(t) for t in self.textos])

    def _item(self, i):
        return {"id": self.ids[i], "texto": self.textos[i],
                "fonte": self.metas[i].get("fonte"), "secao": self.metas[i].get("secao")}

    def semantica(self, pergunta, k=10):
        return base.buscar(pergunta, k, self.colecao)

    def bm25_busca(self, pergunta, k=10):
        notas = self.bm25.get_scores(tokens(pergunta))
        ordem = sorted(range(len(notas)), key=lambda i: notas[i], reverse=True)
        return [self._item(i) for i in ordem[:k] if notas[i] > 0]    # nota 0 = nenhuma palavra em comum

    def hibrida(self, pergunta, k=10, candidatos=10, peso_bm25=1.0):
        """RRF ponderado: cada lista dá peso / (RRF_K + posição) ao chunk, e as notas se somam."""
        lista_sem = self.semantica(pergunta, candidatos)
        lista_bm25 = self.bm25_busca(pergunta, CANDIDATOS_BM25 or candidatos)

        notas, itens = {}, {}
        for posicao, item in enumerate(lista_sem, start=1):
            notas[item["id"]] = notas.get(item["id"], 0.0) + 1.0 / (RRF_K + posicao)
            itens[item["id"]] = item    # o item da semântica traz a distância
        for posicao, item in enumerate(lista_bm25, start=1):
            notas[item["id"]] = notas.get(item["id"], 0.0) + peso_bm25 / (RRF_K + posicao)
            itens.setdefault(item["id"], item)

        melhores = sorted(notas, key=lambda i: notas[i], reverse=True)[:k]
        return [itens[i] for i in melhores]
