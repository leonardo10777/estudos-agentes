"""Reindexa os documentos por seção e responde uma pergunta passada na linha de comando."""
import sys

import base
from chunking import chunks_por_secao

colecao = base.indexar(chunks_por_secao())
pergunta = " ".join(sys.argv[1:])
for r in base.buscar(pergunta, 3, colecao):
    print(f"{r['distancia']:.3f} | {r['id']}")
    print(f"   {r['texto'][:110]}...")