"""Juiz LLM: compara a resposta do RAG com o gabarito e dá nota 1, 0.5 ou 0."""
from typing import Literal

import anthropic
from dotenv import load_dotenv
from pydantic import BaseModel

from config import MODELO, PRECO_ENTRADA, PRECO_SAIDA

load_dotenv()
client = anthropic.Anthropic(max_retries=4, timeout=60)

SISTEMA = (
    "Você corrige respostas de um assistente que responde perguntas sobre métricas de mídia paga. "
    "Você recebe o tipo da pergunta, a pergunta, o gabarito (a resposta certa) e a resposta a corrigir, "
    "cada um dentro de uma tag XML. Compare a resposta com o gabarito e dê uma nota:\n"
    '- "1": a resposta traz tudo o que o gabarito pede, sem contradizê-lo e sem inventar números.\n'
    '- "0.5": a resposta acerta a ideia principal, mas deixa de fora uma parte do gabarito. '
    "Se o gabarito traz uma ressalva ou condição (como 'é convenção do projeto' ou 'nunca a média'), "
    "omiti-la limita a nota a 0.5.\n"
    '- "0": a resposta contradiz o gabarito, responde outra coisa, inventa números, '
    "ou diz que não encontrou quando o gabarito traz uma resposta.\n"
    "Regras por tipo:\n"
    "- tipo resposta: o gabarito é a resposta esperada.\n"
    "- tipo limite: o gabarito explica que o dado não existe ou que não dá para calcular. "
    "Só vale 1 se a resposta explica isso. "
    "Dizer corretamente que não dá para calcular, mas sem explicar o motivo, vale 0.5. "
    "Responder só que não encontrou, sem explicar, vale 0. "
    "Afirmar que dá para calcular vale 0.\n"
    "- tipo sem_resposta: o gabarito diz que a documentação não traz a informação. "
    "Vale 1 se a resposta recusa sem inventar nada, e 0 se ela responde com conteúdo.\n"
    "Detalhes que o gabarito não menciona não tiram nota, a menos que contradigam o gabarito. "
    "Escreva primeiro o motivo, em 1 ou 2 frases, e depois a nota."
)


class Veredito(BaseModel):
    motivo: str
    nota: Literal["1", "0.5", "0"]


def julgar(tipo, pergunta, gabarito, resposta):
    prompt = (
        f"<tipo>{tipo}</tipo>\n<pergunta>{pergunta}</pergunta>\n"
        f"<gabarito>{gabarito}</gabarito>\n<resposta>{resposta}</resposta>"
    )
    retorno = client.messages.parse(
        model=MODELO,
        max_tokens=1024,
        system=SISTEMA,
        output_config={"effort": "low"},
        output_format=Veredito,
        messages=[{"role": "user", "content": prompt}],
    )
    custo = retorno.usage.input_tokens * PRECO_ENTRADA + retorno.usage.output_tokens * PRECO_SAIDA
    dados = retorno.parsed_output
    if dados is None:
        return {"nota": None, "motivo": "O modelo não devolveu o formato esperado.", "custo_usd": custo}
    return {"nota": float(dados.nota), "motivo": dados.motivo, "custo_usd": custo}