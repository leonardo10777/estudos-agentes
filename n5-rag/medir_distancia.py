"""Mede, para cada pergunta, a distância do chunk mais próximo
e a posição (ranking) do chunk esperado entre os 10 mais próximos."""
import base
from perguntas_rag import PERGUNTAS

K = 10

print(f"{'n':>2} {'tipo':<12} {'1º dist':>7}  {'pos. certo':>10}  {'dist certo':>10}  chunk mais próximo")
for p in PERGUNTAS:
    achados = base.buscar(p["pergunta"], K)
    primeiro = achados[0]

    pos, dist = "-", "-"
    for i, t in enumerate(achados, start=1):
        if t["id"] in p["fontes_ok"]:
            pos, dist = str(i), f"{t['distancia']:.3f}"
            break
    if p["fontes_ok"] and pos == "-":
        pos = f">{K}"

    print(f"{p['n']:>2} {p['tipo']:<12} {primeiro['distancia']:>7.3f}  {pos:>10}  {dist:>10}  {primeiro['id']}")