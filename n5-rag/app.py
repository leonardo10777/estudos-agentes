import os

import anthropic
import streamlit as st

LIMITE_PERGUNTAS = 10    # por sessão do navegador: reduz abuso casual, NÃO é proteção de verdade

# No Streamlit Cloud as chaves vêm de st.secrets; local, do .env
try:
    if "ANTHROPIC_API_KEY" in st.secrets:
        os.environ["ANTHROPIC_API_KEY"] = st.secrets["ANTHROPIC_API_KEY"]
    SENHA = st.secrets.get("APP_SENHA")
except Exception:
    SENHA = None    # sem secrets.toml local: sem senha, e a chave vem do .env

import base
import rag

st.set_page_config(page_title="Métricas de mídia paga", page_icon="📊")
st.title("📊 Pergunte sobre métricas")
st.caption("Respondo só com base na documentação do projeto (dados sintéticos).")

if SENHA:    # se existir APP_SENHA nos secrets, pede a senha antes de tudo
    if st.text_input("Senha", type="password") != SENHA:
        st.info("Digite a senha para usar o app.")
        st.stop()


@st.cache_resource    # carrega o modelo e a base uma vez, não a cada pergunta
def colecao():
    return base.garantir_base(base.abrir_cliente(em_memoria=True))


if "historico" not in st.session_state:
    st.session_state.historico = []


def mostrar(msg):
    st.markdown(msg["texto"])
    if msg.get("fontes"):
        st.caption("Fontes: " + ", ".join(msg["fontes"]))
    if msg.get("custo") is not None:
        st.caption(f"Custo desta resposta: US$ {msg['custo']:.6f}")
    if msg.get("aviso"):
        st.warning(msg["aviso"])


for msg in st.session_state.historico:
    with st.chat_message(msg["papel"]):
        mostrar(msg)

pergunta = st.chat_input("Ex.: como o CPA é calculado?")
if pergunta:
    feitas = sum(1 for m in st.session_state.historico if m["papel"] == "user")
    if feitas >= LIMITE_PERGUNTAS:
        st.warning(f"Limite de {LIMITE_PERGUNTAS} perguntas por sessão atingido. Recarregue a página.")
        st.stop()
    st.session_state.historico.append({"papel": "user", "texto": pergunta})
    with st.chat_message("user"):
        st.markdown(pergunta)
    with st.chat_message("assistant"):
        with st.spinner("Buscando na documentação..."):
            try:
                r = rag.responder(pergunta, colecao=colecao())
                nova = {"papel": "assistant", "texto": r["resposta"], "fontes": r["fontes"],
                        "custo": r["custo_usd"]}
                if r["citacao_invalida"]:
                    nova["aviso"] = "O modelo citou uma fonte que não estava nos trechos recuperados."
            except anthropic.APIError:
                nova = {"papel": "assistant", "texto": "Não consegui falar com a API agora. Tente de novo."}
            except Exception as erro:
                nova = {"papel": "assistant", "texto": f"Não consegui responder agora ({type(erro).__name__})."}
        mostrar(nova)
    st.session_state.historico.append(nova)