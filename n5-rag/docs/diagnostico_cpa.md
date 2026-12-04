# Guia de diagnóstico: por que o CPA subiu?

## A fórmula por trás do CPA
O CPA é igual ao CPC dividido pela taxa de conversão. Portanto o CPA sobe por dois motivos: o clique ficou mais caro, ou uma parcela menor dos cliques está convertendo. Separar essas duas causas é o primeiro passo da investigação.

## Passo 1: confirmar o problema
Use consultar_metricas para o período suspeito e para o período anterior, com a mesma campanha. Compare gasto, cliques, conversões e CPA. Sem esses números lado a lado, a conclusão é palpite.

## Passo 2: achar quando começou
Use metricas_por_dia na campanha suspeita para ver gasto, cliques e conversões dia a dia. A data em que as conversões ou os cliques mudam de patamar mostra o início do problema.

## Passo 3: separar custo e conversão
Se os cliques e o gasto ficaram estáveis, mas as conversões caíram, a taxa de conversão piorou. Se o gasto subiu sem aumento proporcional de cliques, o clique ficou mais caro. Cada caso aponta para verificações diferentes.

## Gasto sem conversão
Dias com gasto e nenhuma conversão costumam indicar falha de rastreamento, página de destino fora do ar ou problema de integração. Use dias_sem_conversao para listar esses dias e confirme a causa com a equipe, porque ela não aparece no banco.

## Limites da análise
O banco mostra o que aconteceu, não o porquê. Causas como criativo cansado, mudança de público, concorrência ou alteração de oferta não aparecem nos dados. O agente deve apontar hipóteses como hipóteses e nunca afirmar uma causa que os dados não mostram.