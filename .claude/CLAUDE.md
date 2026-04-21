# CLAUDE.md — Contexto do Projeto para Agentes de IA

Este é um **Template SaaS Multi-Tenant em Python** criado para servir como base reutilizável para MVPs de nicho.

## Visão Geral

- **Stack**: Python 3.12, FastAPI 0.115, SQLAlchemy 2.0 (async), PostgreSQL, Redis, Celery
- **Arquitetura**: Repository Pattern + Service Layer + Multi-Tenant via `tenant_id`
- **API**: REST em `/api/v1/`, JWT Bearer, versioned
- **Isolamento**: `tenant_id` em todos os modelos tenant-scoped; extraído do JWT claim

## Estrutura do Projeto

```
app/
├── core/           # config, logging, enums, security, exceptions, middleware, deps
├── infrastructure/ # database.py (engine + Base + AsyncSessionLocal)
├── models/         # SQLAlchemy ORM (BaseModel + TenantBaseModel + 13 entidades)
├── schemas/        # Pydantic v2 (request/response)
├── repositories/   # BaseRepository + repos específicos (sem lógica de negócio)
├── services/       # Lógica de negócio (auth, user, org, billing, notification, ai...)
├── workers/        # Celery app + tasks (notification, ai, billing)
├── integrations/   # Provedores externos (OpenAI, Ollama, SMTP, WhatsApp, S3, Stripe)
├── api/v1/         # Routers FastAPI
├── modules/        # Módulos de nicho (dental, beauty, legal etc.)
└── tests/          # pytest (conftest, unit/, integration/)
```

## Convenções Importantes

### Modelos
- PKs são UUID4: `id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)`
- `TenantBaseModel` já inclui `tenant_id` com índice
- `TimestampMixin` inclui `created_at` e `updated_at` automáticos
- Nomes de tabela: snake_case, plural (ex: `subscription_plans`)

### Repositories
- Herdar de `BaseRepository[Model]`
- Métodos CRUD genéricos: `get`, `get_or_raise`, `list`, `count`, `create`, `update`, `delete`
- Sempre filtrar por `tenant_id` em queries de módulos

### Services
- Recebem `AsyncSession` via `__init__`
- Não acessam o banco diretamente — usam o repository
- Retornam instâncias de model ou schemas, nunca dicts crus

### API
- Routers usam `Annotated` aliases: `DBSession`, `CurrentUserID`, `CurrentTenantID`
- Permissões via `require_permission("resource:action")` ou `require_role("admin")`
- Exceções via `AppException` e subclasses (ver `app/core/exceptions.py`)

### Testes
- `pytest-asyncio` com `asyncio_mode = auto`
- `conftest.py` faz override de `get_db` para banco de teste separado
- Fixtures: `organization`, `admin_user`, `admin_token`, `client` (AsyncClient)

## Comandos Principais

```bash
make install        # Instala dependências
make up             # Sobe Docker (app + postgres + redis + mailhog)
make migrate        # Aplica migrations pendentes
make migration MSG="..." # Cria nova migration
make seed           # Popula banco com dados iniciais
make test           # Executa testes
make lint           # Roda ruff + mypy
make module NAME=dental  # Scaffold de novo módulo de nicho
```

## Variáveis de Ambiente Críticas

| Variável | Descrição |
|---|---|
| `SECRET_KEY` | JWT signing key — mude em produção! |
| `DATABASE_URL` | PostgreSQL asyncpg URL |
| `REDIS_URL` | Redis URL |
| `FIRST_SUPERUSER_EMAIL` | Email do admin inicial (seed) |
| `FIRST_SUPERUSER_PASSWORD` | Senha do admin inicial (seed) |
| `STRIPE_SECRET_KEY` | Chave Stripe (billing) |
| `OPENAI_API_KEY` | Chave OpenAI (AI features) |

## Como Adicionar um Novo Módulo de Nicho

```bash
make module NAME=dental
```

Isso gera `app/modules/dental/` com: `models.py`, `schemas.py`, `repository.py`, `service.py`, `router.py`, `tasks.py`

Veja `app/modules/README.md` para documentação completa.

## Segurança

- Nunca faça commit de `SECRET_KEY` real no repositório
- O `Settings` valida que `SECRET_KEY != "change-me-in-production"` em produção
- Tokens JWT expiram: access = 30min, refresh = 7 dias
- Verificação de assinatura Stripe usa `hmac.compare_digest` (timing-safe)
- Uploads: valide MIME type e tamanho máximo antes de armazenar

## Arquitetura Multi-Tenant

O `tenant_id` é **sempre** o `organization.id`. Ele é embutido no JWT durante o login e lido pelo `CurrentTenantID` dependency em todos os endpoints protegidos. Nunca confie em `tenant_id` enviado pelo cliente — use sempre o do token.
