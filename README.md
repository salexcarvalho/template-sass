# Template SaaS Multi-Tenant — Python Backend

[![CI](https://github.com/salexcarvalho/template-sass/actions/workflows/ci.yml/badge.svg)](https://github.com/salexcarvalho/template-sass/actions/workflows/ci.yml)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green.svg)](https://fastapi.tiangolo.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Base reutilizável para MVPs SaaS de nicho. Stack produção desde o primeiro dia.

---

## Stack

| Camada | Tecnologia |
|---|---|
| API | FastAPI 0.115 + Pydantic v2 |
| Banco de Dados | PostgreSQL 16 + SQLAlchemy 2.0 (async) |
| Migrations | Alembic |
| Cache / Broker | Redis 7 |
| Filas | Celery 5 |
| Auth | JWT (python-jose) + bcrypt |
| Storage | Local ou S3/MinIO |
| IA | OpenAI API / Ollama (self-hosted) |
| Notificações | SMTP + WhatsApp (Evolution API) |
| Pagamentos | Stripe |
| Observabilidade | structlog (JSON) |
| Testes | pytest + pytest-asyncio + httpx |
| Linting | Ruff + mypy |
| Containers | Docker + Docker Compose |
| CI/CD | GitHub Actions |

---

## Arquitetura

```
app/
├── core/           # Fundação: config, logging, enums, security, exceptions, middleware, deps
├── infrastructure/ # Conexão com banco (engine, Base, AsyncSessionLocal)
├── models/         # SQLAlchemy ORM — 13 entidades base + módulos
├── schemas/        # Pydantic v2 — request/response por domínio
├── repositories/   # Acesso a dados (Repository Pattern)
├── services/       # Lógica de negócio
├── workers/        # Celery: celery_app + tasks (notifications, ai, billing)
├── integrations/   # Provedores externos (OpenAI, Ollama, SMTP, WhatsApp, S3, Stripe)
├── api/v1/         # Routers FastAPI — endpoints REST
├── modules/        # ← Aqui ficam os módulos de nicho
└── tests/          # pytest (unit/ + integration/)
```

### Multi-Tenancy

Isolamento **lógico** via `tenant_id` (= `organization.id`).  
O `tenant_id` é embutido no JWT no login e lido automaticamente pelas dependencies do FastAPI.  
Cada query tenant-scoped filtra por `tenant_id` — nunca confie no cliente.

### Repository Pattern

```
Endpoint → Service → Repository → SQLAlchemy → PostgreSQL
```

Services nunca acessam o banco diretamente. Repositories não contêm lógica de negócio.

---

## Quick Start

### Pré-requisitos

- Docker + Docker Compose
- Make

### 1. Clone e configure

```bash
git clone https://github.com/salexcarvalho/template-sass.git meu-saas
cd meu-saas
cp .env.example .env
# Edite .env com suas configurações
```

### 2. Suba o ambiente

```bash
make up        # Inicia todos os serviços
make migrate   # Aplica migrations
make seed      # Cria superadmin + planos iniciais
```

### 3. Acesse

| Serviço | URL |
|---|---|
| API | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| MailHog (emails) | http://localhost:8025 |

---

## Desenvolvimento Local (sem Docker)

```bash
make install        # pip install -e ".[dev]"
# Configure DATABASE_URL e REDIS_URL no .env apontando para instâncias locais
make migrate
make dev            # uvicorn com hot-reload
```

---

## Entidades Base

| Entidade | Descrição |
|---|---|
| `Organization` | Tenant raiz — cada org é um tenant |
| `User` | Usuário vinculado a uma org |
| `Role` / `Permission` | RBAC — papéis e permissões |
| `SubscriptionPlan` | Planos disponíveis (Free, Starter, Pro) |
| `Subscription` | Assinatura ativa de uma org |
| `Notification` | Envio de email/WhatsApp |
| `NotificationLog` | Histórico de tentativas de envio |
| `AIProviderConfig` | Config de provedor de IA por tenant |
| `AIInteractionLog` | Log de chamadas de IA |
| `AuditLog` | Log de auditoria de ações |
| `UploadedFile` | Arquivos enviados por usuários |
| `FeatureFlag` | Flags de feature por tenant |

---

## Como usar para criar um novo MVP de nicho

### 1. Use como GitHub Template

Clique em **"Use this template"** no GitHub para criar seu repositório.

### 2. Crie o módulo de nicho

```bash
make module NAME=dental
```

Isso gera `app/modules/dental/` com toda a estrutura:

```
app/modules/dental/
├── models.py       ← Suas entidades SQLAlchemy
├── schemas.py      ← Pydantic schemas
├── repository.py   ← Acesso a dados
├── service.py      ← Lógica de negócio
├── router.py       ← Endpoints FastAPI
└── tasks.py        ← Background jobs (Celery)
```

### 3. Registre o router

Em `app/api/v1/router.py`:
```python
from app.modules.dental.router import router as dental_router
api_v1_router.include_router(dental_router, prefix="/dental", tags=["Dental"])
```

### 4. Crie a migration

```bash
make migration MSG="add dental module"
make migrate
```

### Exemplos de nichos

| Nicho | Exemplos de Entidades |
|---|---|
| `dental` | `DentalPatient`, `Procedure`, `Appointment` |
| `beauty` | `Client`, `Service`, `Booking`, `BeautyProfessional` |
| `legal` | `LegalCase`, `Document`, `Deadline`, `Client` |
| `gym` | `Member`, `Plan`, `CheckIn`, `Trainer` |
| `school` | `Student`, `Course`, `Lesson`, `Enrollment` |
| `agro` | `Farm`, `Crop`, `Harvest`, `Equipment` |
| `clinic` | `Patient`, `Appointment`, `Prescription`, `Doctor` |
| `construction` | `Project`, `Stage`, `Material`, `Worker` |

---

## Comandos Make

```bash
make install      # Instala dependências Python
make dev          # Inicia servidor de desenvolvimento (hot-reload)
make up           # Docker Compose up (todos os serviços)
make down         # Docker Compose down
make logs         # Logs dos containers
make migrate      # alembic upgrade head
make migration    # alembic revision --autogenerate -m "MSG"
make seed         # Popula banco inicial
make test         # pytest
make test-cov     # pytest com coverage
make lint         # ruff check + mypy
make format       # ruff format
make module       # Scaffold de módulo (NAME=<nicho>)
make clean        # Remove __pycache__, .pyc etc.
```

---

## Variáveis de Ambiente

Veja `.env.example` para lista completa. As principais:

```dotenv
APP_NAME=Meu SaaS
SECRET_KEY=change-me-in-production          # OBRIGATÓRIO mudar em prod!
DATABASE_URL=postgresql+asyncpg://...
REDIS_URL=redis://localhost:6379/0
FIRST_SUPERUSER_EMAIL=admin@example.com
FIRST_SUPERUSER_PASSWORD=SenhaForte123!
STRIPE_SECRET_KEY=sk_...                    # Pagamentos
OPENAI_API_KEY=sk-...                       # IA
```

---

## Módulos de IA

O template suporta dois provedores de IA com interface unificada:

- **OpenAI** — via API oficial
- **Ollama** — self-hosted (Llama, Mistral, etc.)

Configure via `AIProviderConfig` por tenant ou via variáveis de ambiente.

Endpoint: `POST /api/v1/ai/complete`

---

## Billing (Stripe)

- Planos configurados em `SubscriptionPlan`
- Checkout via `POST /api/v1/billing/checkout`
- Webhook Stripe em `POST /api/v1/billing/webhook/stripe`
- Verificação HMAC de webhook já implementada

---

## Estrutura de Testes

```bash
app/tests/
├── conftest.py            # Fixtures: db, org, admin_user, client
├── unit/
│   └── test_auth_service.py
└── integration/
    └── test_api.py
```

Banco de teste separado (`sass_test`). Override de `get_db` via `dependency_overrides`.

---

## CI/CD

GitHub Actions (`.github/workflows/ci.yml`):

1. **Lint** — ruff check + format
2. **Type check** — mypy
3. **Tests** — pytest com postgres + redis como services
4. **Docker build** — valida que a imagem constrói

Coverage exportado para Codecov (configure `CODECOV_TOKEN`).

---

## Contribuindo

1. Fork + branch
2. Implemente seguindo as convenções em `.claude/rules/`
3. Testes para a funcionalidade nova
4. PR com descrição clara

---

## Licença

MIT — veja [LICENSE](LICENSE).
