# Módulos de Negócio — Padrão de Arquitetura

Este diretório contém os módulos de domínio específicos de cada nicho SaaS.
O `_template/` é o scaffold base. Todos os módulos seguem a mesma estrutura.

## Estrutura padrão de um módulo

```
app/modules/<nicho>/
├── models.py       ← Entidades SQLAlchemy (herdam de TenantBaseModel)
├── schemas.py      ← Pydantic schemas (Create, Update, Response)
├── repository.py   ← Acesso ao banco (herda de BaseRepository)
├── service.py      ← Lógica de negócio (depende apenas do repository)
├── router.py       ← Endpoints FastAPI (prefixo /api/v1/<nicho>)
└── tasks.py        ← Tarefas Celery assíncronas do módulo
```

## Como criar um novo módulo

### Automático (recomendado)
```bash
make module NAME=dental
# ou
bash scripts/create_module.sh dental
```

### Manual
1. Copie `app/modules/_template/` para `app/modules/<nicho>/`
2. Substitua todos os `{{MODULE_NAME}}` e `{{module}}` pelo nome do nicho
3. Registre o router em `app/api/v1/router.py`:
   ```python
   from app.modules.dental.router import router as dental_router

   api_v1_router.include_router(dental_router, prefix="/dental", tags=["Dental"])
   ```
4. Importe os models em `alembic/env.py` para que as migrations sejam detectadas:
   ```python
   import app.modules.dental.models  # noqa: F401
   ```
5. Gere a migration:
   ```bash
   make migration MSG="add dental module"
   ```

## Exemplos de nichos

| Módulo        | Prefixo API        | Descrição                                |
|---------------|--------------------|------------------------------------------|
| `dental`      | `/api/v1/dental`   | Clínicas odontológicas                   |
| `beauty`      | `/api/v1/beauty`   | Salões / estética / beleza               |
| `legal`       | `/api/v1/legal`    | Escritórios de advocacia / jurídico      |
| `construction`| `/api/v1/construction` | Construtoras / engenharia           |
| `logistics`   | `/api/v1/logistics`| Transportadoras / rotas                  |
| `church`      | `/api/v1/church`   | Igrejas / gestão de membros              |
| `agro`        | `/api/v1/agro`     | Fazendas / agricultura                   |
| `clinic`      | `/api/v1/clinic`   | Clínicas médicas / saúde                 |
| `gym`         | `/api/v1/gym`      | Academias / personal trainer             |
| `school`      | `/api/v1/school`   | Escolas / cursos online                  |

## Convenções

- **Models** herdam de `TenantBaseModel` — `tenant_id` é automático
- **Repositories** herdam de `BaseRepository[Model]` — CRUD genérico gratuito
- **Services** recebem `AsyncSession` via construtor — não acessam DB diretamente
- **Routers** usam as dependências `CurrentTenantID`, `CurrentUserID`, `DBSession` do core
- **Tasks** importam `celery` de `app.workers.celery_app`
- Nomes de tabela: `<nicho>_<entidade>` (e.g., `dental_procedures`)
- Nomes de fila Celery: `<nicho>` (registrar em `task_routes` do `celery_app.py`)

## Isolamento multi-tenant

Todos os queries em repositories de módulo **devem** filtrar por `tenant_id`:

```python
async def list_procedures(self, tenant_id: UUID) -> list[DentalProcedure]:
    stmt = select(DentalProcedure).where(DentalProcedure.tenant_id == tenant_id)
    result = await self.session.execute(stmt)
    return list(result.scalars().all())
```

Nunca faça queries globais sem o filtro de tenant em módulos de negócio.
