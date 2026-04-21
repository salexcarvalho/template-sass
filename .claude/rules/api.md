# Regras de Design de API

## Padrões REST

- Recursos no plural: `/users`, `/organizations`, `/notifications`
- Hierarquia clara: `/organizations/{id}/users` para sub-recursos
- Verbos HTTP corretos:
  - `GET` — leitura, idempotente
  - `POST` — criação ou ação não-idempotente
  - `PATCH` — atualização parcial
  - `PUT` — substituição completa (evitar)
  - `DELETE` — remoção

## Status Codes

| Situação | Código |
|---|---|
| Criação bem-sucedida | 201 Created |
| Operação async/enfileirada | 202 Accepted |
| Sucesso sem conteúdo | 204 No Content |
| Não encontrado | 404 Not Found |
| Conflito (já existe) | 409 Conflict |
| Não autorizado (sem token) | 401 Unauthorized |
| Proibido (sem permissão) | 403 Forbidden |
| Validação falhou | 422 Unprocessable Entity |

## Paginação

Use sempre `PageParams` e retorne `Page[T]`:

```python
@router.get("", response_model=Page[UserResponse])
async def list_users(params: Annotated[PageParams, Depends()], ...):
    ...
```

## Respostas

- Sucesso: retorne o schema do resource diretamente
- Erros: `{"detail": "...", "code": "error_code"}` via `AppException`
- Nunca retorne stacktraces em produção

## Nomes de Campos

- snake_case em Python/JSON (pydantic v2 sem alias por padrão)
- UUIDs como strings no JSON
- Datas no formato ISO 8601: `2024-01-15T10:30:00Z`

## Versionamento

- Versão na URL: `/api/v1/`
- Ao introduzir breaking changes, crie `/api/v2/` — nunca quebre `/v1/`
- Deprecate gradualmente com header `Deprecation: true`

## Segurança

- Todos os endpoints protegidos exigem `CurrentUserID` ou `CurrentTenantID`
- Use `require_permission("resource:action")` para controle granular
- Sempre valide que o recurso pertence ao `tenant_id` do token antes de retornar
