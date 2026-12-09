"""Roda o juiz nas respostas que você já corrigiu à mão e mede a concordância."""
import csv
import sys
from collections import Counter

from juiz import julgar

ARQUIVOS = [
    "resultados_sem_a.csv", "resultados_sem_b.csv", "resultados_hib_a.csv", "resultados_hib_b.csv",
    "resultados_hib_k3_a.csv", "resultados_hib_k3_b.csv", "resultados_sem_k3.csv",
]
SAIDA = "resultados_calibracao_juiz.csv"    # o nome casa com o .gitignore (resultados_*.csv)


def main():
    arquivos = sys.argv[1:] or ARQUIVOS
    linhas, custo_total = [], 0.0
    for arquivo in arquivos:
        corrigidas = ignoradas = 0
        with open(arquivo, encoding="utf-8") as f:
            for linha in csv.DictReader(f):
                if linha["acerto"].strip() == "":
                    ignoradas += 1
                    continue    # só entram as respostas que você já corrigiu
                corrigidas += 1
                manual = float(linha["acerto"].replace(",", "."))
                try:
                    v = julgar(linha["tipo"], linha["pergunta"], linha["gabarito"], linha["resposta"])
                except Exception as erro:    # uma chamada que falha não derruba as outras
                    v = {"nota": None, "motivo": f"FALHOU: {erro}", "custo_usd": 0.0}
                custo_total += v["custo_usd"]
                linhas.append({"arquivo": arquivo, "n": linha["n"], "tipo": linha["tipo"],
                               "manual": manual, "juiz": v["nota"], "motivo": v["motivo"],
                               "resposta": linha["resposta"]})
        print(f"{arquivo}: {corrigidas} corrigidas, {ignoradas} sem nota (ignoradas)")

    validas = [l for l in linhas if l["juiz"] is not None]
    exata = sum(1 for l in validas if l["juiz"] == l["manual"])
    acertou = sum(1 for l in validas if (l["juiz"] == 1.0) == (l["manual"] == 1.0))
    print(f"\nRespostas comparadas: {len(validas)} de {len(linhas)}")
    print(f"Concordância exata (mesma nota): {exata}/{len(validas)} = {100 * exata / len(validas):.0f}%")
    print(f"Concordância em 'acertou' (nota 1 ou não): {acertou}/{len(validas)} = {100 * acertou / len(validas):.0f}%")
    print("Pares (sua nota, nota do juiz):", dict(Counter((l["manual"], l["juiz"]) for l in validas)))

    divergentes = [l for l in validas if l["juiz"] != l["manual"]]
    print(f"\n{len(divergentes)} divergências:")
    for l in divergentes:
        print(f"- {l['arquivo']} pergunta {l['n']} [{l['tipo']}]: você {l['manual']} | juiz {l['juiz']}")
        print(f"    juiz: {l['motivo']}")
        print(f"    resposta: {l['resposta'][:120]}")

    with open(SAIDA, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=list(linhas[0].keys()))
        escritor.writeheader()
        escritor.writerows(linhas)
    print(f"\nCusto total do juiz: US$ {custo_total:.5f}. Salvei {SAIDA}.")


if __name__ == "__main__":
    main()