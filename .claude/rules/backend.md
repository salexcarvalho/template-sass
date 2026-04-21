# Regras de Backend — Python / FastAPI

## Geral

- Python 3.12+ apenas. Use `match/case`, `StrEnum`, `TypeAlias`, `type X = Y`
- Todos os arquivos novos devem ter `from __future__ import annotations`
- Line length: 100 caracteres (ruff configurado)
- Sem type: ignore desnecessário — resolva o erro real

## FastAPI

- Sempre use `Annotated` para dependencies: `db: Annotated[AsyncSession, Depends(get_db)]`
- Use os aliases definidos em `dependencies.py`: `DBSession`, `CurrentUserID`, `CurrentTenantID`
- Retorne schemas Pydantic, nunca dicts crus
- Use `status_code=status.HTTP_201_CREATED` em criação de recursos
- Documente `summary=` e `description=` nos endpoints importantes

## SQLAlchemy 2.0

- Use `Mapped[T]` e `mapped_column()` para todos os atributos de model
- Sempre use `select()` do sqlalchemy 2.x, não o método legado `.query()`
- Todas as operações de DB são `async/await`
- Use `await session.flush()` antes de acessar IDs gerados
- Use `await session.commit()` apenas no nível do service ou dependency (get_db)
- **NUNCA** faça `session.commit()` dentro de um repository

## Repositories

- Herdar de `BaseRepository[Model]`
- Filtrar por `tenant_id` em todos os queries de entidades tenant-scoped
- Não conter lógica de negócio — só acesso a dados
- Métodos retornam `Model | None` ou `list[Model]`

## Services

- Construtores recebem `AsyncSession` e instanciam o próprio repository
- Lançar `AppException` e subclasses, nunca `HTTPException` diretamente
- Lógica de autorização fica nos endpoints (dependencies), não nos services

## Segurança

- Senhas: sempre `hash_password()` / `verify_password()` via bcrypt
- Nunca logar senhas, tokens, ou chaves de API
- Entradas de usuário: validar com Pydantic, nunca interpolar SQL
- Uploads: validar MIME type e limitar tamanho antes de salvar
- Chaves de API de terceiros: armazenar criptografadas (TODO no AIProviderConfig)
