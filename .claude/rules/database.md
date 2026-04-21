# Regras de Banco de Dados

## SQLAlchemy

- Use sempre SQLAlchemy 2.0 com `Mapped[T]` e `mapped_column()`
- Relações: defina `relationship()` com `lazy="selectin"` ou `lazy="noload"` — **nunca** `lazy="select"` (N+1)
- Índices: crie `Index()` explícito para colunas frequentemente filtradas
- PKs: UUID4 gerado na aplicação (não serial), tipo `UUID(as_uuid=True)`

## Convenções de Schema

- `tenant_id` em toda entidade multi-tenant (herdado de `TenantBaseModel`)
- `created_at` / `updated_at`: `server_default=func.now()`, `onupdate=func.now()`
- Enums: use `SQLAlchemyEnum(PythonEnum)` para type safety
- Strings: defina `String(N)` sempre — não use `Text` sem motivo
- Valores monetários: `Numeric(10, 2)` — nunca `Float`

## Migrations (Alembic)

- Gere sempre com `alembic revision --autogenerate -m "descrição"`
- Revise o arquivo gerado antes de aplicar — autogenerate não é perfeito
- Nunca edite migrações já aplicadas em produção
- Nomeie migrações descritivamente: `add_dental_procedures_table`, `add_idx_user_email`
- Mantenha `downgrade()` implementado para rollback seguro

## Queries

- `select(Model).where(...)` em vez de `session.query(Model).filter(...)`
- Use `scalars().all()` para listas, `scalar_one_or_none()` para único
- Joins explícitos são preferíveis a lazy loading
- Para queries pesadas, use `EXPLAIN ANALYZE` e adicione índices conforme necessário

## Multi-Tenant

- **Toda** query em entidade tenant-scoped DEVE ter `.where(Model.tenant_id == tenant_id)`
- Nunca exponha dados de um tenant para outro
- Testes devem verificar isolamento de tenant

## Nomes

| Tipo | Convenção | Exemplo |
|---|---|---|
| Tabela | snake_case plural | `subscription_plans` |
| Coluna | snake_case | `created_at` |
| FK | `<tabela_singular>_id` | `organization_id` |
| Índice | `ix_<tabela>_<coluna>` | `ix_users_email` |
| Unique | `uq_<tabela>_<coluna>` | `uq_organizations_slug` |
| M2M | `<tabela_a>_<tabela_b>` | `user_roles` |
