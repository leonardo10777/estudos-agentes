"""Roda as perguntas no RAG e salva um CSV para você corrigir.

Uso:  python avaliar_rag.py                 (as 10 primeiras, grava resultados_rag.csv)
      python avaliar_rag.py 10 antes.csv    (quantas perguntas e nome do arquivo)
"""
import csv
import sys
import time

import base
import rag
from perguntas_rag import PERGUNTAS


def fonte_certa(item, r):
    if item["tipo"] == "sem_resposta":
        return "sim" if not r["tem_resposta"] else "não"    # o certo era dizer que não sabe
    return "sim" if set(r["fontes"]) & set(item["fontes_ok"]) else "não"


def main():
    quantas = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    saida = sys.argv[2] if len(sys.argv) > 2 else "resultados_rag.csv"
    base.garantir_base()

    linhas, custo_total = [], 0.0
    for item in PERGUNTAS[:quantas]:
        inicio = time.perf_counter()
        try:
            r = rag.responder(item["pergunta"])
        except Exception as erro:    # uma pergunta que quebra não derruba as outras
            r = {"tem_resposta": False, "resposta": f"FALHOU: {erro}", "fontes": [],
                 "citacao_invalida": False, "custo_usd": 0.0, "trechos": []}
        segundos = round(time.perf_counter() - inicio, 1)
        custo_total += r["custo_usd"]
        certa = fonte_certa(item, r)

        print(f"\n{item['n']}. [{item['tipo']}] {item['pergunta']}")
        print(f"   esperado: {item['gabarito']}")
        print(f"   resposta: {r['resposta']}")
        print(f"   fontes: {r['fontes'] or 'nenhuma'} | fonte certa: {certa} ({segundos}s, US$ {r['custo_usd']:.5f})")
        linhas.append({
            "n": item["n"], "tipo": item["tipo"], "pergunta": item["pergunta"],
            "gabarito": item["gabarito"], "resposta": r["resposta"],
            "fontes_citadas": " | ".join(r["fontes"]), "fonte_certa": certa,
            "segundos": segundos, "custo_usd": round(r["custo_usd"], 5), "acerto": "",
        })

    with open(saida, "w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(linhas[0].keys()))
        escritor.writeheader()
        escritor.writerows(linhas)
    certas = sum(1 for l in linhas if l["fonte_certa"] == "sim")
    print(f"\nFonte certa em {certas} de {len(linhas)}. Custo total: US$ {custo_total:.5f}.")
    print(f"Salvei {saida}. Agora preencha a coluna 'acerto' (1, 0,5 ou 0).")


if __name__ == "__main__":
    main()