"""Busca semântica em 23 frases: embeddings locais + similaridade de cosseno."""
import numpy as np

from embeddings import embed

FRASES = [
    "CPA é o custo médio de cada conversão.",
    "ROAS mede a receita gerada para cada real investido em anúncios.",
    "CTR é a porcentagem de impressões que viraram cliques.",
    "CPC é quanto se paga, em média, por cada clique no anúncio.",
    "Impressões são as vezes em que o anúncio apareceu na tela.",
    "Alcance conta as pessoas diferentes que viram o anúncio.",
    "A frequência indica quantas vezes, em média, cada pessoa viu o anúncio.",
    "Taxa de conversão é a parcela dos cliques que viram compras ou cadastros.",
    "O orçamento diário limita quanto a campanha pode gastar por dia.",
    "Campanhas de remarketing mostram anúncios para quem já visitou o site.",
    "O público semelhante reúne pessoas parecidas com os seus melhores clientes.",
    "Um criativo cansado perde desempenho porque o público já viu demais.",
    "A tag de rastreamento registra quando alguém converte no site.",
    "Cache é uma cópia temporária de dados para acelerar o acesso.",
    "Para fazer um bolo de cenoura, bata as cenouras com óleo e ovos no liquidificador.",
    "O time paulista venceu a partida por dois gols de diferença.",
    "A reunião de planejamento foi remarcada para a próxima quinta-feira.",
    "Python é uma linguagem de programação muito usada em análise de dados.",
    "O banco SQLite guarda tudo em um único arquivo.",
    "The cost per acquisition shows how much each customer costs.",
    "Taxa de rejeição no GA4 mostra a parcela de sessões sem engajamento.",
    "CPM é o custo para exibir o anúncio mil vezes.",
    "LTV é a receita total que um cliente gera ao longo do tempo em que compra da empresa.",
]

vetores = embed(FRASES)    # matriz (23, dimensão): uma linha por frase


def buscar(consulta, k=3):
    """As k frases mais parecidas com a consulta, da mais parecida para a menos."""
    vetor = embed([consulta])[0]
    notas = vetores @ vetor    # cosseno: os vetores têm comprimento 1, então o produto é a similaridade
    ordem = np.argsort(-notas)[:k]
    return [(float(notas[i]), FRASES[i]) for i in ordem]


if __name__ == "__main__":
    print("Formato dos vetores:", vetores.shape)
    print("Comprimento do 1º vetor:", round(float(np.linalg.norm(vetores[0])), 3))
    while True:
        consulta = input("\nBusca (Enter vazio sai): ").strip()
        if not consulta:
            break
        for nota, frase in buscar(consulta):
            print(f"  {nota:.3f}  {frase}")