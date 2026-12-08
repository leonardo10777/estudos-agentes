"""RAG: busca os trechos certos, responde só com eles, cita a fonte ou diz que não sabe."""
import anthropic
from dotenv import load_dotenv
from pydantic import BaseModel

import base
from busca_hibrida import BuscaHibrida
from config import DISTANCIA_MAX, MODELO, MODO_BUSCA, PESO_BM25, PRECO_ENTRADA, PRECO_SAIDA, TOP_K

load_dotenv()
client = anthropic.Anthropic(max_retries=4, timeout=60)

NAO_SEI = "Não encontrei isso na documentação."

SISTEMA = (
    "Você responde perguntas sobre métricas de mídia paga e sobre as regras do Agente de "
    "Inteligência de Campanhas. Use SOMENTE os trechos dentro de <documentos>. "
    "Cada trecho tem um id. Se os trechos trazem a resposta, responda em português, em até "
    "4 frases, e liste em 'fontes' os ids dos trechos que você realmente usou. "
    "Se os trechos não trazem a resposta, marque tem_resposta como falso, escreva exatamente "
    f"'{NAO_SEI}' em resposta e deixe 'fontes' vazio. "
    "Nunca use conhecimento de fora dos trechos e nunca invente números."
)

_hibrida = None   # o índice BM25 é montado uma vez só e reaproveitado


class Resposta(BaseModel):
    tem_resposta: bool
    resposta: str
    fontes: list[str]


def montar_contexto(trechos):
    """Os trechos viram blocos XML com id, como no Nível 1: dados separados das instruções."""
    return "\n".join(f'<trecho id="{t["id"]}">\n{t["texto"]}\n</trecho>' for t in trechos)


def buscar_trechos(pergunta, k, modo, colecao):
    """semantica = só embedding (Chroma); hibrida = embedding + BM25 combinados por RRF."""
    global _hibrida
    if modo == "semantica":
        return base.buscar(pergunta, k, colecao)
    if modo == "hibrida":
        if _hibrida is None:
            _hibrida = BuscaHibrida(colecao)
        return _hibrida.hibrida(pergunta, k, peso_bm25=PESO_BM25)
    raise ValueError(f"modo de busca desconhecido: {modo}")


def responder(pergunta, k=TOP_K, distancia_max=DISTANCIA_MAX, colecao=None, modo=MODO_BUSCA):
    trechos = buscar_trechos(pergunta, k, modo, colecao)
    # o corte por distância só existe na busca semântica (chunks vindos do BM25 não têm distância)
    if distancia_max is not None and modo == "semantica":
        trechos = [t for t in trechos if t["distancia"] <= distancia_max]

    if not trechos:    # nada perto o bastante: nem chama o modelo (custo zero)
        return {"tem_resposta": False, "resposta": NAO_SEI, "fontes": [], "trechos": [],
                "citacao_invalida": False, "custo_usd": 0.0}

    prompt = f"<documentos>\n{montar_contexto(trechos)}\n</documentos>\n\nPergunta: {pergunta}"
    retorno = client.messages.parse(
        model=MODELO,
        max_tokens=1024,
        system=SISTEMA,
        output_config={"effort": "low"},
        output_format=Resposta,
        messages=[{"role": "user", "content": prompt}],
    )
    custo = retorno.usage.input_tokens * PRECO_ENTRADA + retorno.usage.output_tokens * PRECO_SAIDA
    dados = retorno.parsed_output
    if dados is None:
        return {"tem_resposta": False, "resposta": "Erro: o modelo não devolveu o formato esperado.",
                "fontes": [], "trechos": trechos, "citacao_invalida": False, "custo_usd": custo}

    ids_recuperados = {t["id"] for t in trechos}
    citacao_invalida = any(f not in ids_recuperados for f in dados.fontes)   # o código confere o modelo
    return {"tem_resposta": dados.tem_resposta, "resposta": dados.resposta, "fontes": dados.fontes,
            "trechos": trechos, "citacao_invalida": citacao_invalida, "custo_usd": custo}


if __name__ == "__main__":
    base.garantir_base()
    pergunta = input("Pergunta: ")
    r = responder(pergunta)
    print("\n" + r["resposta"])
    print("Fontes:", r["fontes"] or "nenhuma")
    if r["citacao_invalida"]:
        print("ATENÇÃO: o modelo citou um id que não estava nos trechos recuperados.")
    print(f"Custo: US$ {r['custo_usd']:.5f}")