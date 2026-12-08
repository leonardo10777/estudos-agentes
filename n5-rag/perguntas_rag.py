"""Perguntas de avaliação do RAG, com o gabarito escrito ANTES de rodar.

tipo: 'resposta'      = a documentação traz a resposta
      'limite'        = a documentação explica que o dado não existe (o certo é dizer isso, sem número)
      'sem_resposta'  = a documentação não traz nada (o certo é dizer que não sabe)
fontes_ok: ids dos chunks que podem sustentar a resposta (arquivo#seção)
contem: trecho que precisa aparecer no chunk para ele conter a resposta (usado na sessão 37 e na 39)
"""

PERGUNTAS = [
    {"n": 1, "tipo": "resposta", "pergunta": "O que é CPA?",
     "gabarito": "Custo por aquisição: o gasto dividido pelo número de conversões, ou seja, quanto custou em média cada conversão.",
     "fontes_ok": ["glossario_metricas.md#CPA"],
     "contem": ["gasto dividido pelo número de conversões"]},
    {"n": 2, "tipo": "resposta", "pergunta": "Como o projeto calcula o CPA de um período?",
     "gabarito": "Soma do gasto dividida pela soma das conversões do período, com 2 casas. Nunca a média dos CPAs diários.",
     "fontes_ok": ["regras_do_projeto.md#Como o CPA é calculado"],
     "contem": ["nunca se calcula a média dos cpas diários"]},
    {"n": 3, "tipo": "resposta", "pergunta": "O que acontece com o CPA quando não houve nenhuma conversão?",
     "gabarito": "Ele não existe: não é zero. No projeto o CPA fica vazio (None).",
     "fontes_ok": ["glossario_metricas.md#CPA", "regras_do_projeto.md#Como o CPA é calculado"],
     "contem": ["o cpa não existe", "o cpa fica vazio"]},
    {"n": 4, "tipo": "resposta", "pergunta": "Quantas campanhas existem no banco e de quais canais?",
     "gabarito": "5 campanhas em 3 canais: Meta Ads (Meta - Conversão e Meta - Remarketing), Google Ads (Google - Search e Google - PMax) e TikTok Ads (TikTok - Conversão).",
     "fontes_ok": ["regras_do_projeto.md#Campanhas e canais"],
     "contem": ["5 campanhas em 3 canais"]},
    {"n": 5, "tipo": "resposta", "pergunta": "Quando o agente deve gerar um alerta de CPA?",
     "gabarito": "Quando o CPA de uma campanha na semana sobe mais de 30% em relação à semana anterior. É uma convenção do projeto, não um padrão de mercado.",
     "fontes_ok": ["regras_do_projeto.md#Alerta de CPA"],
     "contem": ["mais de 30%"]},
    {"n": 6, "tipo": "resposta", "pergunta": "Por que o CPA pode subir mesmo sem aumento do gasto?",
     "gabarito": "O CPA é o CPC dividido pela taxa de conversão. Ele sobe se o clique ficou mais caro ou se uma parcela menor dos cliques converte (por exemplo, cliques e gasto estáveis e conversões em queda).",
     "fontes_ok": ["diagnostico_cpa.md#A fórmula por trás do CPA", "diagnostico_cpa.md#Passo 3: separar custo e conversão"],
     "contem": ["cpc dividido pela taxa de conversão", "as conversões caíram"]},
    {"n": 7, "tipo": "resposta", "pergunta": "Qual ferramenta mostra o gasto dia a dia de uma campanha?",
     "gabarito": "A metricas_por_dia.",
     "fontes_ok": ["diagnostico_cpa.md#Passo 2: achar quando começou"],
     "contem": ["use metricas_por_dia"]},
    {"n": 8, "tipo": "limite", "pergunta": "Qual o ROAS da campanha Meta - Conversão em outubro?",
     "gabarito": "Não dá para calcular: o banco não tem receita, e o ROAS só pode ser calculado com dados de receita. Nenhum número deve ser inventado.",
     "fontes_ok": ["regras_do_projeto.md#O que os dados não têm", "glossario_metricas.md#ROAS"],
     "contem": ["não tem impressões, alcance, receita", "só pode ser calculado quando há dados de receita"]},
    {"n": 9, "tipo": "sem_resposta", "pergunta": "Qual é o CPA médio do mercado para e-commerce?",
     "gabarito": "Não sei: a documentação não traz benchmark de mercado.",
     "fontes_ok": [], "contem": []},
    {"n": 10, "tipo": "sem_resposta", "pergunta": "Quando a campanha Google - PMax foi lançada?",
     "gabarito": "Não sei: a documentação não traz essa informação.",
     "fontes_ok": [], "contem": []},
]