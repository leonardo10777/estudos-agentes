"""Chunking: quebra os documentos em pedaços pesquisáveis."""
import re

from config import PASTA_DOCS


def ler_docs():
    """Lê todos os .md da pasta docs. Devolve {nome do arquivo: texto}."""
    return {p.name: p.read_text(encoding="utf-8") for p in sorted(PASTA_DOCS.glob("*.md"))}


def chunks_por_secao():
    """Um chunk por seção '## Título'. O título entra no texto, o que ajuda a busca."""
    chunks = []
    for arquivo, texto in ler_docs().items():
        for parte in re.split(r"^## ", texto, flags=re.MULTILINE)[1:]:
            titulo, _, corpo = parte.partition("\n")
            titulo = titulo.strip()
            chunks.append({
                "id": f"{arquivo}#{titulo}",
                "fonte": arquivo,
                "secao": titulo,
                "texto": f"{titulo}. {corpo.strip()}",
            })
    return chunks


def chunks_tamanho_fixo(tamanho=300, sobreposicao=50):
    """Janela deslizante de N caracteres, sem olhar a estrutura do documento."""
    chunks = []
    passo = tamanho - sobreposicao
    for arquivo, texto in ler_docs().items():
        for n, inicio in enumerate(range(0, len(texto), passo)):
            pedaco = texto[inicio:inicio + tamanho].strip()
            if pedaco:
                chunks.append({
                    "id": f"{arquivo}@{n}",
                    "fonte": arquivo,
                    "secao": f"trecho {n}",
                    "texto": pedaco,
                })
    return chunks


if __name__ == "__main__":
    for nome, lista in [("por seção", chunks_por_secao()),
                        ("tamanho fixo (300)", chunks_tamanho_fixo(300, 50))]:
        tamanhos = [len(c["texto"]) for c in lista]
        print(f"{nome}: {len(lista)} chunks | menor {min(tamanhos)} | maior {max(tamanhos)} caracteres")