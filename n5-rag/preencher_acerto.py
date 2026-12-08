"""Preenche a coluna 'acerto' de um CSV de resultados.

Uso:  python preencher_acerto.py resultados_x.csv 1 1 1 1 1 1 1 0 1 1 1 1 1 1
(uma nota por pergunta, na ordem do arquivo: 1, 0.5 ou 0, com ponto)
"""
import csv
import sys

arquivo = sys.argv[1]
notas = [n.replace(",", ".") for n in sys.argv[2:]]

with open(arquivo, encoding="utf-8") as f:
    linhas = list(csv.DictReader(f))
if len(notas) != len(linhas):
    sys.exit(f"O arquivo tem {len(linhas)} perguntas e você passou {len(notas)} notas.")

for linha, nota in zip(linhas, notas):
    linha["acerto"] = nota
with open(arquivo, "w", newline="", encoding="utf-8") as f:
    escritor = csv.DictWriter(f, fieldnames=list(linhas[0].keys()))
    escritor.writeheader()
    escritor.writerows(linhas)

certos = sum(1 for n in notas if n == "1")
custo = sum(float(l["custo_usd"]) for l in linhas)
print(f"Acertos (só nota 1): {certos}/{len(linhas)} | pontos: {sum(float(n) for n in notas)} | custo: US$ {custo:.5f}")