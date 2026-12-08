"""Roda as perguntas no RAG e salva um CSV para você corrigir.

Uso:  python avaliar_rag.py                                (todas as perguntas, resultados_rag.csv)
      python avaliar_rag.py 14 saida.csv                   (quantas perguntas e nome do arquivo)
      python avaliar_rag.py 14 saida.csv hibrida           (e o modo de busca: semantica ou hibrida)
      python avaliar_rag.py 14 saida.csv hibrida 3         (e o TOP_K: quantos trechos vão para o modelo)
"""
import csv
import sys
import time

import base
import rag
from config import MODO_BUSCA, TOP_K
from perguntas_rag import PERGUNTAS


def fonte_certa(item, r):
    if item["tipo"] == "sem_resposta":
        return "sim" if not r["tem_resposta"] else "não"    # o certo era dizer que não sabe
    return "sim" if set(r["fontes"]) & set(item["fontes_ok"]) else "não"


def main():
    quantas = int(sys.argv[1]) if len(sys.argv) > 1 else len(PERGUNTAS)
    saida = sys.argv[2] if len(sys.argv) > 2 else "resultados_rag.csv"
    modo = sys.argv[3] if len(sys.argv) > 3 else MODO_BUSCA
    k = int(sys.argv[4]) if len(sys.argv) > 4 else TOP_K    # NOVO
    base.garantir_base()
    print(f"Modo de busca: {modo} | TOP_K: {k}")    # NOVO

    linhas, custo_total = [], 0.0
    for item in PERGUNTAS[:quantas]:
        inicio = time.perf_counter()
        try:
            r = rag.responder(item["pergunta"], k=k, modo=modo)    # NOVO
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
        if r["citacao_invalida"]:
            print("   ATENÇÃO: citou um id que não estava nos trechos recuperados.")
        linhas.append({
            "n": item["n"], "tipo": item["tipo"], "pergunta": item["pergunta"],
            "gabarito": item["gabarito"], "resposta": r["resposta"],
            "fontes_citadas": " | ".join(r["fontes"]), "fonte_certa": certa,
            "citacao_invalida": r["citacao_invalida"],
            "segundos": segundos, "custo_usd": round(r["custo_usd"], 5), "acerto": "",
        })

    with open(saida, "w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(linhas[0].keys()))
        escritor.writeheader()
        escritor.writerows(linhas)
    certas = sum(1 for l in linhas if l["fonte_certa"] == "sim")
    invalidas = sum(1 for l in linhas if l["citacao_invalida"])
    print(f"\nFonte certa em {certas} de {len(linhas)}. Citações inválidas: {invalidas}. "
          f"Custo total: US$ {custo_total:.5f}.")
    print(f"Salvei {saida}. Agora preencha a coluna 'acerto' (1, 0.5 ou 0).")


if __name__ == "__main__":
    main()