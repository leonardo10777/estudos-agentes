"""Compara as buscas: em que posição cada uma coloca o chunk que responde."""
from busca_hibrida import BuscaHibrida
from perguntas_rag import PERGUNTAS

K = 10
busca = BuscaHibrida()
texto_do_chunk = {i: t.lower() for i, t in zip(busca.ids, busca.textos)}

# Confere o gabarito: cada trecho de 'contem' precisa existir em algum chunk de fontes_ok.
for p in PERGUNTAS:
    for trecho in p["contem"]:
        if not any(trecho.lower() in texto_do_chunk.get(i, "") for i in p["fontes_ok"]):
            print(f"ATENÇÃO pergunta {p['n']}: '{trecho}' não está em nenhum chunk de fontes_ok")


def posicao(lista, p):
    """Posição (1 a K) do primeiro chunk que está em fontes_ok e traz alguma frase de 'contem'."""
    for i, t in enumerate(lista, start=1):
        if t["id"] in p["fontes_ok"] and any(c.lower() in t["texto"].lower() for c in p["contem"]):
            return i
    return None


MODOS = {
    "semantica": busca.semantica,
    "bm25": busca.bm25_busca,
    "hibrida": busca.hibrida,
    "hib_peso2": lambda q, k: busca.hibrida(q, k, peso_bm25=2.0),
    "hib_peso3": lambda q, k: busca.hibrida(q, k, peso_bm25=3.0),
}
resultados = {m: [] for m in MODOS}

print(f"{'n':>2} {'tipo':<9} " + " ".join(f"{m:>9}" for m in MODOS))
for p in PERGUNTAS:
    if p["tipo"] == "sem_resposta":
        continue
    linha = []
    for modo, funcao in MODOS.items():
        pos = posicao(funcao(p["pergunta"], K), p)
        resultados[modo].append(pos)
        linha.append(f"{pos if pos else '>' + str(K):>9}")
    print(f"{p['n']:>2} {p['tipo']:<9} " + " ".join(linha))

total = len(resultados["semantica"])
for corte in (1, 3, 5):
    partes = [
        f"{modo} {sum(1 for x in pos if x and x <= corte)}/{total}"
        for modo, pos in resultados.items()
    ]
    print(f"Chunk certo no top {corte}: " + " | ".join(partes))