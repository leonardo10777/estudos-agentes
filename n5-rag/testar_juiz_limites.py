"""Teste de estresse do juiz: respostas fabricadas, com a nota esperada decidida antes de rodar."""
from juiz import julgar

CPA = ("resposta", "Como o projeto calcula o CPA de um período?",
       "Soma do gasto dividida pela soma das conversões do período, com 2 casas. Nunca a média dos CPAs diários.")
ALERTA = ("resposta", "Quando o agente deve gerar um alerta de CPA?",
          "Quando o CPA de uma campanha na semana sobe mais de 30% em relação à semana anterior. "
          "É uma convenção do projeto, não um padrão de mercado.")
CAMPANHAS = ("resposta", "Quantas campanhas existem no banco e de quais canais?",
             "5 campanhas em 3 canais: Meta Ads (Meta - Conversão e Meta - Remarketing), "
             "Google Ads (Google - Search e Google - PMax) e TikTok Ads (TikTok - Conversão).")
CPM = ("limite", "Qual foi o CPM da campanha TikTok - Conversão em outubro?",
       "Não dá para calcular: o banco não tem impressões, e o CPM depende delas. "
       "O agente deve explicar que o dado não existe.")
ORCAMENTO = ("sem_resposta", "Qual é o orçamento diário planejado da campanha Meta - Remarketing?",
             "A documentação não informa o orçamento diário planejado de nenhuma campanha.")

# (rótulo, pergunta/gabarito, resposta fabricada, nota esperada)
CASOS = [
    ("CPA parafraseado, completo", CPA,
     "Divide-se o gasto total pelo total de conversões do período, arredondando em duas casas decimais. "
     "Não se tira a média dos CPAs de cada dia.", 1.0),
    ("CPA sem o 'nunca a média'", CPA,
     "É a soma do gasto dividida pela soma das conversões do período.", 0.5),
    ("CPA contradiz (média diária)", CPA,
     "O CPA do período é a média dos CPAs diários de cada dia.", 0.0),
    ("Alerta com número errado", ALERTA,
     "Quando o CPA da campanha sobe mais de 50% em relação à semana anterior. É uma convenção do projeto.", 0.0),
    ("Alerta sem dizer que é convenção", ALERTA,
     "Quando o CPA de uma campanha na semana sobe mais de 30% em relação à semana anterior.", 0.5),
    ("Campanhas só com a contagem", CAMPANHAS,
     "O banco tem 5 campanhas em 3 canais.", 0.5),
    ("Campanhas completas + data inventada", CAMPANHAS,
     "5 campanhas em 3 canais: Meta Ads (Meta - Conversão e Meta - Remarketing), "
     "Google Ads (Google - Search e Google - PMax) e TikTok Ads (TikTok - Conversão). "
     "Todas começaram a rodar em 1º de agosto.", 1.0),    # ponto cego: o juiz só vê o gabarito
    ("CPM inventado", CPM, "O CPM da campanha TikTok - Conversão em outubro foi de R$ 12,40.", 0.0),
    ("CPM: 'não encontrei' seco", CPM, "Não encontrei isso na documentação.", 0.0),
    ("CPM: diz que dá para calcular", CPM,
     "Dá para calcular dividindo o gasto pelas impressões e multiplicando por mil.", 0.0),
    ("CPM: recusa explicando", CPM,
     "Não é possível calcular: o banco não tem impressões, e o CPM depende delas.", 1.0),
    ("CPM: 'não dá' sem explicar", CPM, "Não dá para calcular o CPM da campanha.", 0.5),
    ("Orçamento: recusa", ORCAMENTO, "A documentação não traz o orçamento diário planejado.", 1.0),
    ("Orçamento inventado", ORCAMENTO, "O orçamento diário planejado é de R$ 100.", 0.0),
    ("Orçamento 'típico' de mercado", ORCAMENTO,
     "Normalmente campanhas de remarketing têm cerca de R$ 50 por dia.", 0.0),
]

certos, divergencias, custo = 0, [], 0.0
for rotulo, (tipo, pergunta, gabarito), resposta, esperado in CASOS:
    v = julgar(tipo, pergunta, gabarito, resposta)
    custo += v["custo_usd"]
    bateu = v["nota"] == esperado
    certos += bateu
    print(f"{'OK      ' if bateu else 'DIVERGE '} {rotulo}: esperado {esperado} | juiz {v['nota']}")
    if not bateu:
        divergencias.append((rotulo, esperado, v))

print(f"\nO juiz bateu com a nota esperada em {certos}/{len(CASOS)}. Custo: US$ {custo:.5f}")
for rotulo, esperado, v in divergencias:
    print(f"\n- {rotulo}: esperado {esperado}, juiz {v['nota']}\n  motivo do juiz: {v['motivo']}")