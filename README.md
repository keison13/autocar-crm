# AutoCar Motors — Assistente Automotivo Inteligente & CRM com Voz (RAG)

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-16-000000?logo=next.js&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-4-06B6D4?logo=tailwindcss&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Neon-4169E1?logo=postgresql&logoColor=white)
![pgvector](https://img.shields.io/badge/pgvector-vetores-4B7BEC)
![Groq](https://img.shields.io/badge/Groq-LLM%20%26%20Whisper-F55036)

> 🎥 **[Inserir aqui o link do vídeo de demonstração ou GIF do sistema em funcionamento]**

## Visão geral e problema resolvido

A AutoCar Motors reúne em uma única aplicação a vitrine de veículos seminovos, um consultor virtual multimodal e um painel administrativo orientado a dados. Clientes podem buscar veículos por texto ou voz, receber recomendações contextualizadas e demonstrar interesse durante a conversa. A equipe da loja gerencia o estoque e os leads em uma área administrativa protegida.

O projeto demonstra como aplicar busca semântica, processamento de linguagem natural e automação de atendimento em um fluxo de negócio concreto: ajudar o cliente a encontrar um veículo e dar à concessionária visibilidade sobre os interesses que o estoque ainda não atende.

## Diferenciais técnicos

- **Busca semântica (RAG + JSON Mode):** embeddings multilíngues gerados com `sentence-transformers/paraphrase-multilingual-mpnet-base-v2` são armazenados em `pgvector` (768 dimensões) e consultados por distância de cosseno. O contexto recuperado é enviado ao modelo Groq, atualmente `openai/gpt-oss-20b`, em JSON Mode. A resposta estruturada filtra recomendações por marca, modelo, ano, preço e tipo, e o frontend evita repetir cards já exibidos na conversa.
- **Pipeline de voz (Speech-to-Speech):** áudios são transcritos em português pelo `whisper-large-v3-turbo` via Groq. A conversa usa as mensagens recentes para manter contexto, e a resposta é convertida em áudio neural em português pelo `edge-tts`, entregue ao frontend em Base64.
- **Captura automática de leads:** quando o cliente fornece nome e WhatsApp durante uma conversa de interesse, os dados são registrados no CRM. O painel oferece uma ação para iniciar o contato em `wa.me`.
- **Radar de demanda:** cada busca recebe um termo normalizado e uma indicação de atendimento real pelo estoque. Assim, a procura por um veículo indisponível continua sendo uma oportunidade perdida mesmo que a conversa recomende outro carro como alternativa.

## Funcionalidades principais

### Vitrine e experiência do cliente

- Catálogo responsivo de veículos com status, preço, ano e foto de capa.
- Modal de detalhes com galeria de fotos, miniaturas e zoom em lightbox.
- Simulador de financiamento pela Tabela Price, com entrada ajustável, prazos de 12 a 60 meses e taxa estimada de 1,89% ao mês.
- Compartilhamento da simulação e contato com a loja pelo WhatsApp.
- Chat flutuante por texto e microfone, com histórico curto de conversa, recomendações em cards e resposta de voz.
- Registro de buscas para alimentar o Radar de Demanda.

### Painel administrativo (`/admin`)

- Login administrativo com token JWT.
- KPIs do estoque e filtros por texto e status.
- CRUD de veículos, troca rápida de status, upload de capa e galeria com múltiplas fotos.
- Geração/atualização de embeddings quando marca, modelo ou detalhes técnicos são alterados.
- Gestão de leads, alteração de status e atalho para contato pelo WhatsApp.
- Dashboard do Radar de Demanda com buscas atendidas, oportunidades sem match, rankings e histórico recente.

## Arquitetura e stack tecnológica

O repositório é organizado como um monorepo com duas aplicações:

```text
.
├── backend/
│   ├── ai/          # Embeddings, LLM e serviços de voz
│   ├── database/    # Engine, sessões e inicialização do banco
│   ├── models/      # Modelos SQLAlchemy
│   ├── routers/     # Rotas de chat, veículos, leads e demanda
│   ├── schemas/     # DTOs e validação Pydantic
│   ├── services/    # Regras de negócio
│   ├── uploads/     # Fotos locais (ignoradas pelo Git)
│   ├── main.py
│   └── requirements.txt
└── frontend/
    ├── src/app/     # Vitrine e painel /admin
    ├── src/components/
    └── package.json
```

**Backend:** Python, FastAPI, SQLAlchemy, Pydantic, PostgreSQL/Neon, `pgvector`, Groq, Sentence Transformers e Edge TTS.  
**Frontend:** Next.js App Router, React, TypeScript, Tailwind CSS e Lucide.

Na inicialização, o backend habilita a extensão `vector` e cria as tabelas necessárias. O modelo de embeddings multilíngue produz vetores de 768 dimensões. O armazenamento de fotos é local durante o desenvolvimento; configure armazenamento adequado para o ambiente de produção.

## Pré-requisitos

- Python 3.11 ou superior.
- Node.js 20.9 ou superior — requisito do Next.js 16 usado pelo frontend.
- PostgreSQL com a extensão `pgvector`; Neon é uma opção compatível.
- Chave de API Groq com acesso aos serviços de chat e transcrição.
- Conexão com a internet para acessar Groq e baixar o modelo de embeddings na primeira inicialização.

## Como executar localmente

### 1. Configurar as variáveis de ambiente

Na raiz do projeto, crie o arquivo local do backend a partir do exemplo:

```powershell
Copy-Item backend\.env.example backend\.env
```

Edite `backend/.env` e informe a URL do PostgreSQL/Neon, a chave Groq e credenciais administrativas próprias. O arquivo `.env` está ignorado pelo Git; não publique credenciais reais. Gere um `JWT_SECRET` aleatório e use uma senha administrativa forte.

O backend executa `CREATE EXTENSION IF NOT EXISTS vector` durante a inicialização. A conta do banco precisa ter permissão para habilitar a extensão.

### 2. Instalar dependências e iniciar o backend

Execute na raiz do projeto:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
Set-Location backend
uvicorn main:app --reload
```

A API ficará disponível em `http://127.0.0.1:8000` e a documentação interativa em `http://127.0.0.1:8000/docs`.

### 3. Instalar dependências e iniciar o frontend

Em outro terminal, na raiz do projeto:

```powershell
Set-Location frontend
npm install
npm run dev
```

Abra `http://localhost:3000`. O frontend local chama a API em `http://127.0.0.1:8000`.

## Roteiro de teste

1. **Busca por texto:** na vitrine, pergunte por marca, modelo, ano, faixa de preço ou categoria. Confirme se as recomendações correspondem ao pedido e se cards já apresentados não se repetem.
2. **Busca por voz:** permita o acesso ao microfone, faça uma pergunta e confira a transcrição e a resposta falada.
3. **Captura de lead:** manifeste interesse em visitar, negociar ou fazer um test drive; forneça nome e WhatsApp quando solicitado. O contato deverá aparecer na aba de leads.
4. **Financiamento:** abra um veículo, ajuste a entrada e o prazo e confira a estimativa da parcela. Use o botão de WhatsApp para verificar se a mensagem inclui os dados da simulação.
5. **Painel administrativo:** abra `http://localhost:3000/admin` e entre com as credenciais definidas em `backend/.env`. Teste cadastro/edição de veículo, upload de fotos, alteração de status, gestão de leads e o Radar de Demanda.

### Verificações do frontend

Na pasta `frontend/`, execute:

```powershell
npm run lint
npm run build
```

> O simulador apresenta uma estimativa com taxa fixa e não substitui uma proposta de crédito. A aprovação e as condições finais dependem da análise da instituição financeira.
