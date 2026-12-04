# Regras e limites do Agente de Inteligência de Campanhas

## Origem dos dados
Todos os dados deste projeto são sintéticos: foram gerados por um script com semente fixa (random.seed(42)) e não vêm de nenhum cliente. O banco tem 450 linhas, uma por campanha por dia, de 2026-07-28 a 2026-10-25 (90 dias).

## Campanhas e canais
O banco tem 5 campanhas em 3 canais. Meta Ads: "Meta - Conversão" e "Meta - Remarketing". Google Ads: "Google - Search" e "Google - PMax". TikTok Ads: "TikTok - Conversão". Os nomes precisam ser usados exatamente assim nas consultas.

## Colunas do banco
O banco campanhas.db tem duas tabelas. A tabela campanhas guarda id, nome e canal. A tabela metricas_diarias guarda data, campanha_id, gasto, cliques e conversoes, com uma linha por campanha por dia.

## Como o CPA é calculado
O CPA de um período é a soma do gasto dividida pela soma das conversões do período, arredondado para 2 casas. Nunca se calcula a média dos CPAs diários, porque dias com poucas conversões distorcem o resultado. Se a soma das conversões for zero, o CPA fica vazio (None).

## Dia sem conversão
Um dia sem conversão é um dia em que a campanha gastou e não teve nenhuma conversão. A ferramenta dias_sem_conversao lista esses dias.

## Semana de relatório
O relatório semanal usa 7 dias seguidos, terminando no último dia com dados, e compara com os 7 dias imediatamente anteriores.

## Alerta de CPA
Convenção deste projeto: um alerta de CPA é gerado quando o CPA de uma campanha na semana sobe mais de 30% em relação à semana anterior. Essa regra é uma escolha do projeto, não um padrão de mercado.

## O que os dados não têm
O banco não tem impressões, alcance, receita nem custo de produto. Por isso o agente consegue calcular gasto, cliques, conversões, CPA, CPC e taxa de conversão, mas não consegue calcular CTR, CPM, frequência nem ROAS. Quando perguntarem essas métricas, o agente deve explicar que o dado não existe.

## Privacidade
Dados de clientes nunca entram neste repositório nem neste sistema. Todo exemplo usa dados sintéticos. Casos reais do trabalho ficam fora do projeto.