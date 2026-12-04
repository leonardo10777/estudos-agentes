"""Indexa os documentos com 2 estratégias de chunk e mostra o que cada uma encontra."""
import base
from chunking import chunks_por_secao, chunks_tamanho_fixo

secao = base.indexar(chunks_por_secao(), nome="metricas")             # base oficial do projeto
fixo = base.indexar(chunks_tamanho_fixo(300, 50), nome="teste_300")   # só para comparar

PERGUNTAS = [
    "O que acontece com o CPA quando não há conversões?",
    "Qual a regra do alerta de CPA?",
    "O banco tem receita?",
]
for pergunta in PERGUNTAS:
    print(f"\n{pergunta}")
    for nome, colecao in [("seção", secao), ("fixo 300", fixo)]:
        melhor = base.buscar(pergunta, 1, colecao)[0]
        print(f"  [{nome:<8}] dist {melhor['distancia']:.3f} | {melhor['id']}")
        print(f"             {melhor['texto'][:110]}...")