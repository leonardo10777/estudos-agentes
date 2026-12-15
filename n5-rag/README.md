# Assistente de campanhas de mídia paga (RAG + agente)

## O que é

Projeto de estudo: um assistente para analistas de mídia paga, com duas partes. Um agente responde perguntas numéricas sobre campanhas de Meta, Google e TikTok consultando um banco SQLite, e um RAG responde dúvidas sobre definições, informações e regras das métricas (como o CPA é calculado, quando gerar alerta), citando a fonte e mostrando o custo da resposta. Todos os dados são sintéticos; nenhum dado de cliente entra no projeto.

## Arquitetura

```mermaid
flowchart TB
  subgraph RAGN5["RAG (N5, existe)"]
    U[Usuário] --> APP["app.py (Streamlit)"]
    APP --> RAG1[rag.py]
    RAG1 --> BUSCA["busca_hibrida.py: BM25 + embeddings (RRF)"]
    DOCS["docs/*.md"] --> CH[chunking.py]
    CH --> EMB[fastembed]
    EMB --> BASE[("Chroma")]
    BUSCA --> BASE
    RAG1 --> LLM1[Claude Haiku]
  end
  subgraph AGN4["Agente de campanhas (N3 e N4, existe)"]
    GRAFO["grafo_mcp.py (LangGraph)"] --> MCP[servidor_mcp.py]
    DESK[Claude Desktop] --> MCP
    MCP --> DB[("campanhas.db (SQLite, n3-python/agente_campanhas)")]
    GRAFO --> LLM2[Claude API]
  end
  subgraph FUT["A construir (planejado)"]
    CRON["GitHub Actions (cron semanal)"] -.-> PREP[preparar_dados.py]
    PREP -.-> DB2[("campanhas.db sintético (n5-rag)")]
    DB2 -.-> PIPE[pipeline_semanal.py]
    PIPE -.-> TG[Telegram]
    AGF[agente_final.py] -.-> MCP
    AGF -.-> RAG1
  end
```

Linhas tracejadas e o bloco "A construir" são o que ainda não existe. Hoje o agente de campanhas e o RAG funcionam separados; o `agente_final.py` é o componente planejado para uni-los.

* Agente de campanhas (`grafo_mcp.py`): usa LangGraph e Claude para decidir quando consultar as ferramentas. As ferramentas são acessadas pelo `servidor_mcp.py`, que consulta os dados no banco SQLite `campanhas.db`.
* Interface do RAG (`app.py`): é a aplicação em Streamlit onde o usuário envia perguntas sobre a documentação.
* Preparação dos documentos: os arquivos em `docs/*.md` são divididos em trechos pelo `chunking.py`; o FastEmbed transforma esses trechos em vetores, armazenados no Chroma.
* Busca e resposta (`rag.py`): utiliza a busca híbrida, que combina BM25 e embeddings por meio do RRF, para encontrar trechos relevantes. O Claude Haiku usa esses trechos para formular a resposta.
* Agente final (`agente_final.py`): componente planejado para conectar a consulta às ferramentas do agente de campanhas com o acesso à documentação pelo RAG.
* Automação semanal (planejada): o GitHub Actions executará `preparar_dados.py`, que prepara um banco sintético. Depois, `pipeline_semanal.py` processará os dados e enviará o resultado pelo Telegram.

## Como rodar

Requisito: Python 3.12 (o Chroma, o fastembed e o onnxruntime não têm pacote para o Python 3.14 no Mac Intel).

```bash
git clone https://github.com/leonardo10777/estudos-agentes.git
cd estudos-agentes
python3.12 -m venv .venv-rag
source .venv-rag/bin/activate
pip install -r n5-rag/requirements-dev.txt
cp .env.example .env          # preencha ANTHROPIC_API_KEY no .env
```

Para abrir o app:

```bash
streamlit run n5-rag/app.py
```

Senha de acesso (opcional): se existir `APP_SENHA` nos secrets, o app pede a senha antes de tudo. Para ativar localmente, crie `n5-rag/.streamlit/secrets.toml` (ignorado pelo git):

```toml
APP_SENHA = "escolha-uma-senha"
```

No primeiro uso, o fastembed baixa o modelo de embeddings e a base do Chroma é construída em memória; as próximas perguntas são mais rápidas. O app também tem uma versão publicada, com senha e limite de perguntas por sessão: https://metricas-rag.streamlit.app/. Na nuvem, a chave e a senha ficam em Secrets do Streamlit Community Cloud; localmente, a chave fica no `.env`. Nenhum dos dois entra no repositório.

## Decisões e por quê

* **Python 3.12 separado (`.venv-rag`):** os pacotes do RAG não existem para o 3.14 no Mac Intel, por isso o RAG usa um ambiente próprio.
* **fastembed local:** gera os embeddings na própria máquina, sem custo por chamada e sem enviar os textos a um serviço de embeddings. (Os trechos recuperados ainda vão ao Claude na hora de responder.)
* **Chunk por seção:** em 3 perguntas de teste, a divisão por seção ganhou em 2 e errou "O banco tem receita?". O ganho é manter título e conteúdo juntos. O defeito: as fichas ficaram com tamanho irregular (de 133 a 322 caracteres) e o método depende de o documento ter títulos.
* **Busca híbrida (RRF, peso 2 para o BM25, 5 trechos):** o trecho certo entrou no top 3 em 10 de 11 perguntas, contra 8 de 11 na busca semântica. De ponta a ponta, o resultado foi 13/14 nas duas, com a pergunta 8 (ROAS) falhando. O peso foi escolhido olhando as mesmas perguntas do teste, então há risco de ajuste ao teste.
* **Claude como juiz da avaliação:** concordou comigo em 20 de 20 respostas, mas só enxerga o gabarito e mede acerto, não alucinação: uma resposta com data inventada recebeu nota máxima.
* **RAG didático:** os documentos são pequenos e caberiam inteiros no prompt. Usei RAG porque o projeto é de estudo; em produção, com documentação desse tamanho, enviar tudo ao Claude a cada pergunta seria mais simples e não dependeria de a busca achar o trecho certo.

## Status

Este README é parcial. Avaliação, custo e limitações conhecidas entram quando os números finais forem medidos.