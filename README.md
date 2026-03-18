<h1 align="center"><b>Aight Sales Agent - Chatbot de Vendas</b></h1>

<p align="center">
<img src="src/data/img/aight_cover.svg" alt="capa da Aight">
</p>

> **Status**: *Em desenvolvimento* ⚙️

## Objetivo do Projeto

Este projeto implementa uma central de atendimento comercial com IA para a **Aight**, focada na venda do serviço **Diagnóstico de Maturidade Digital**.

A solução combina:

- interface conversacional em **Streamlit**;
- respostas estruturadas com LLM utilizando a API da **OpenAI**;
- recuperação de contexto com **Qdrant** + **Fastembed**;
- persistência de clientes e status da conversa em **PostgreSQL**.

O objetivo é conduzir o cliente por um funil consultivo de vendas, desde o primeiro contato até o fechamento, rejeição ou agendamento.

### Skills

- Sistema Conversacional
- Sistema de Recuperação de Informação e RAG
- Consumo de LLMs
- Engenharia de Prompt
- UX Design
- Conteinerização (Docker)
- Arquitetura Limpa
- Persistência de Conversa e Dados do Cliente

### Ferramentas

<p align="center">
  <img src="https://cdn.simpleicons.org/python/white" alt="Python" height="28" style="margin-right: 6px;" />
  <img src="https://cdn.simpleicons.org/streamlit/white" alt="Streamlit" height="28" style="margin-right: 6px;" />
  <img src="https://img.icons8.com/androidL/512/FFFFFF/chatgpt.png" alt="OpenAI" height="28" style="margin-right: 6px;" />
  <img src="https://qdrant.tech/img/brand-resources-logos/qdrant-brandmark-white.png" alt="Qdrant" height="28" style="margin-right: 6px;" />
  <img src="https://cdn.simpleicons.org/huggingface/white" alt="Hugging Face" height="28" style="margin-right: 6px;" />
  <img src="https://cdn.simpleicons.org/sqlalchemy/white" alt="SQLAlchemy" height="28" style="margin-right: 6px;" />
  <img src="https://cdn.simpleicons.org/postgresql/white" alt="PostgreSQL" height="28" style="margin-right: 6px;" />
  <img src="https://cdn.simpleicons.org/pydantic/white" alt="Pydantic" height="28" style="margin-right: 6px;" />
  <img src="https://cdn.simpleicons.org/uv/white" alt="uv" height="28" style="margin-right: 6px;" />
  <img src="https://cdn.simpleicons.org/docker/white" alt="Docker" height="28" />
</p>


## O que já está funcionando

- Login com Google via `st.login()` na página [`src/interface_adapters/presentation/pages/login_page.py`](src/interface_adapters/presentation/pages/login_page.py).
- Coleta e validação de perfil do cliente/empresa (modal obrigatório) com persistência no PostgreSQL.
- Inicialização automática de histórico de conversa:
  - cria nova conversa na OpenAI quando necessário;
  - reaproveita histórico aberto quando já existe conversa ativa.
- Classificação de contexto da mensagem (`CustomerMessageContextClassifier`) com moderação e definição de:
  - intenção do cliente;
  - etapa do funil;
  - necessidade de recuperação de contexto.
- Geração de resposta do agente (`AssistantResponseGenerator`) usando API Responses com `gpt-5-mini`.
- RAG com Qdrant (`qdrant-client[fastembed]`) para bases de conhecimento locais:
  - `aight_information_base.json`;
  - `maturity_diagnosis_information_base.json`.
- Fluxo guiado por botões em cada estágio do funil e renderização de exemplo em PDF do diagnóstico.
- Atualização de status da conversa (`OPEN`/`CLOSED`) e estágio atual do funil no banco.

## Arquitetura e Fluxo

1. O usuário autentica com Google e entra na central.
2. O sistema coleta/recupera o perfil do cliente.
3. O caso de uso `ConversationHistoryStarter` inicia ou retoma a conversa.
4. Cada nova mensagem passa por moderação + classificação de contexto.
5. Se necessário, o sistema consulta Qdrant para compor contexto adicional.
6. O agente gera resposta estruturada na OpenAI e atualiza histórico/estado.
7. O status da conversa no PostgreSQL é atualizado conforme evolução do funil.

## Estrutura de Pastas

```text
.
├── app.py                                # Entrypoint principal Streamlit
├── pages/                                # Wrappers de páginas Streamlit
├── src/
│   ├── application/                      # Casos de uso e DTOs
│   ├── config/                           # Configuração de logs
│   ├── data/                             # Prompts, bases de informação, PDF e assets
│   ├── domain/                           # Entidades de domínio
│   ├── errors/ e exceptions/             # Erros de aplicação/infraestrutura
│   ├── infrastructure/                   # OpenAI, Qdrant, PostgreSQL, parsers
│   └── interface_adapters/               # Composers, mappers e camada de apresentação
├── docker-compose.yml
├── Dockerfile.streamlit
├── Dockerfile.qdrant
├── pyproject.toml
└── uv.lock
```

## Pré-requisitos

- Python `>=3.11.6`
- `uv` instalado
- Docker e Docker Compose (para execução containerizada)
- Conta/projeto OpenAI com chave de API válida

## Configuração de Ambiente

### 1) Variáveis de ambiente

Defina no ambiente (ou em um arquivo `.env`, conforme seu fluxo):

- `OPENAI_API_KEY`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `POSTGRES_DB`
- `POSTGRES_HOST` (default: `postgres`)
- `POSTGRES_PORT` (default: `5432`)
- `QDRANT_URL` (ex.: `http://qdrant:6333`)
- `HF_TOKEN` (Hugging Face Token - recomendado para cache/modelos do FastEmbed em ambiente Docker)

### 2) Segredos do Streamlit para autenticação

Crie/ajuste o arquivo `.streamlit/secrets.toml` com a seção `[auth]` para OAuth do Google:

- `redirect_uri`
- `cookie_secret`
- `client_id`
- `client_secret`
- `server_metadata_url`

## Como rodar com Docker Compose?

```bash
uv python install 3.11.6
uv venv --python 3.11.6 .venv

uv sync

docker compose --env-file .env up
```

Serviços esperados:

- Streamlit: `http://localhost:8501`
- Qdrant: `http://qdrant:6333`
- PostgreSQL: `postgres:5432`

### Inicializando aplicação...

![Inicialização da aplicação](src/data/img/application_initialization.gif)

## Como usar a aplicação?

- Faça login com Google.
- Preencha os dados de perfil do cliente/empresa no modal inicial.
- Inicie a conversa por botões de atalho ou por texto livre.
- A cada resposta, siga os próximos passos sugeridos no funil.
- Para a intenção `SEE_EXAMPLE`, o app exibe o PDF de exemplo do diagnóstico. 

## Dados e Prompts

- Prompt do agente de vendas: `src/data/prompts/sales_agent/system_prompt_v2.txt`
- Prompt do classificador: `src/data/prompts/custom_context_classifier/system_prompt_v2.txt`
- Instruções de resposta por estágio: `src/data/sales_funnel/assistant_response_instructions_v2.json`
- Bases para recuperação:
  - `src/data/information_bases/aight_information_base.json`
  - `src/data/information_bases/maturity_diagnosis_information_base.json`

## Próximos Passos

- Adicionar suíte de testes automatizados para casos de uso críticos.
- Evoluir observabilidade (métricas, tracing e painéis operacionais).
