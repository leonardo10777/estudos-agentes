from contextlib import asynccontextmanager

import anthropic
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

import base
import rag


@asynccontextmanager
async def lifespan(app: FastAPI):
    base.garantir_base()  # roda uma vez, quando o servidor liga
    yield


app = FastAPI(title="RAG de métricas de campanhas", lifespan=lifespan)


class Pergunta(BaseModel):
    pergunta: str = Field(min_length=3, max_length=500)


class RespostaAPI(BaseModel):
    resposta: str
    fontes: list[str]
    custo_usd: float
    citacao_invalida: bool


@app.post("/perguntar", response_model=RespostaAPI)
def perguntar(corpo: Pergunta):
    try:
        r = rag.responder(corpo.pergunta)
    except anthropic.APIError as erro:
        raise HTTPException(status_code=502, detail=f"Falha ao chamar o modelo: {type(erro).__name__}")
    return RespostaAPI(
        resposta=r["resposta"],
        fontes=r["fontes"],
        custo_usd=r["custo_usd"],
        citacao_invalida=r["citacao_invalida"],
    )


@app.get("/saude")
def saude():
    colecao = base.abrir_colecao()
    return {"status": "ok", "chunks": colecao.count()}