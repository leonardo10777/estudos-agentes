import anthropic
import streamlit as st

import base
import rag


@st.cache_resource
def iniciar():
    base.garantir_base()  # uma vez por processo, não a cada interação
    return True


iniciar()

st.title("Documentação de métricas de campanhas")
st.caption("Pergunte sobre CPA, regras do projeto, limites dos dados.")

if "historico" not in st.session_state:
    st.session_state.historico = []

# Redesenha o histórico a cada execução do script
for msg in st.session_state.historico:
    with st.chat_message(msg["papel"]):
        st.markdown(msg["texto"])
        if msg.get("fontes"):
            st.caption("Fontes: " + ", ".join(msg["fontes"]))
        if msg.get("custo") is not None:
            st.caption(f"Custo desta resposta: US$ {msg['custo']:.6f}")

pergunta = st.chat_input("Faça uma pergunta")

if pergunta:
    st.session_state.historico.append({"papel": "user", "texto": pergunta})
    with st.chat_message("user"):
        st.markdown(pergunta)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Buscando na documentação..."):
                r = rag.responder(pergunta)
        except anthropic.APIError as erro:
            st.error(f"Falha ao chamar o modelo: {type(erro).__name__}")
            st.stop()

        st.markdown(r["resposta"])
        if r["fontes"]:
            st.caption("Fontes: " + ", ".join(r["fontes"]))
        st.caption(f"Custo desta resposta: US$ {r['custo_usd']:.6f}")
        if r["citacao_invalida"]:
            st.warning("O modelo citou uma fonte que não foi recuperada.")

    st.session_state.historico.append(
        {
            "papel": "assistant",
            "texto": r["resposta"],
            "fontes": r["fontes"],
            "custo": r["custo_usd"],
        }
    )