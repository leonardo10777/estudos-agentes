"""Base vetorial no Chroma: guardar os chunks e buscar os mais parecidos."""
import chromadb

from chunking import chunks_por_secao
from config import COLECAO, PASTA_BASE
from embeddings import embed


def abrir_cliente(em_memoria=False):
    """Em disco (padrão) ou só na memória (útil no deploy, onde o disco some)."""
    if em_memoria:
        return chromadb.EphemeralClient()
    return chromadb.PersistentClient(path=str(PASTA_BASE))


def indexar(chunks, nome=COLECAO, cliente=None):
    """Recria a coleção do zero e grava os chunks com seus vetores."""
    cliente = cliente or abrir_cliente()
    if nome in [c.name for c in cliente.list_collections()]:
        cliente.delete_collection(nome)
    colecao = cliente.create_collection(
        name=nome,
        configuration={"hnsw": {"space": "cosine"}},   # distância = 1 - cosseno
        embedding_function=None,                       # os vetores vêm do nosso embed()
    )
    colecao.add(
        ids=[c["id"] for c in chunks],
        documents=[c["texto"] for c in chunks],
        embeddings=embed([c["texto"] for c in chunks]).tolist(),
        metadatas=[{"fonte": c["fonte"], "secao": c["secao"]} for c in chunks],
    )
    return colecao


def abrir_colecao(nome=COLECAO, cliente=None):
    cliente = cliente or abrir_cliente()
    return cliente.get_collection(name=nome, embedding_function=None)


def garantir_base(cliente=None, nome=COLECAO):
    """Usa a coleção se ela existir; senão indexa os documentos por seção."""
    cliente = cliente or abrir_cliente()
    if nome in [c.name for c in cliente.list_collections()]:
        return cliente.get_collection(name=nome, embedding_function=None)
    return indexar(chunks_por_secao(), nome, cliente)


def buscar(pergunta, k=3, colecao=None):
    """Os k chunks mais parecidos com a pergunta, do mais perto para o mais longe."""
    colecao = colecao or abrir_colecao()
    achados = colecao.query(
        query_embeddings=embed([pergunta]).tolist(),
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )
    return [
        {"id": id_, "texto": texto, "fonte": meta["fonte"], "secao": meta["secao"], "distancia": dist}
        for id_, texto, meta, dist in zip(
            achados["ids"][0], achados["documents"][0], achados["metadatas"][0], achados["distances"][0]
        )
    ]