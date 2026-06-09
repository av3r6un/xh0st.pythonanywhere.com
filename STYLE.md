# Python Code Style

This project is a small async Python backend built around `aiohttp`, SQLAlchemy async sessions, service classes, and ORM models with explicit validation. Keep new code close to the existing shape of the repository.

## General Principles

- Write straightforward, explicit code. Prefer a clear sequence of reads, checks, mutations, flushes, and returns over clever abstractions.
- Match the nearby file first. If this document conflicts with a strong local pattern in the file you are editing, follow the local pattern.
- Keep business logic in `backend/services/*` and model-level validation/serialization in `backend/models/*`.
- Keep route handlers thin. Routes should extract `user`, `uid`, query parameters, or JSON payloads, then delegate to a service.
- Use async database APIs consistently. Service and route functions are usually `async def`.
- Return plain `dict`, `list[dict]`, or `bool` from services unless the surrounding code already returns something else.
- Prefer the existing repository helpers: `Model.first`, `Model.all`, `Model.create_uid`, `model.save`, `model.edit`, `model.json`, and `JSRError`.

## Formatting

- Use 2 spaces for indentation in Python files.
- Keep imports at the top. Use `from __future__ import annotations` in model/service files when adding new files in those areas.
- Group imports simply: standard library, third-party packages, local `backend` imports, then relative imports when needed.
- Avoid large formatting-only rewrites. Preserve the surrounding style, even when it is not the default formatter style.
- Short guard clauses may stay on one line when that is the local style:

```python
if not account: raise JSRError('not_found', message=f'Account[{uid}] not found!')
```

- Use single quotes for application strings in Python code unless the nearby file mostly uses double quotes or a string contains single quotes.
- Prefer compact `dict(...)` serialization blocks for model `.json`/`.info` properties, matching existing models.

## Naming

- Service classes use singular domain names with the `Service` suffix: `AccountService`, `CategoryService`, `TransactionService`.
- Public service methods use simple action names: `all`, `get`, `create`, `update`, `delete`, `archive`, `restore`.
- Internal service helpers are prefixed with `_`: `_validate_payload`, `_resolve_parent`, `_create_transaction`.
- Route tables use plural domain names: `accounts = RouteTableDef()`, `transactions = RouteTableDef()`.
- Route handler names describe the endpoint action: `list_accounts`, `create_account`, `update_transaction`.
- Database identifiers are named `uid` for the current resource and `{domain}_uid` for related resources.
- Use `user_uid` in service/model boundaries, not a whole user object, unless the surrounding code does otherwise.
- Payload variables are normally called `payload`; ORM objects use short domain names such as `account`, `category`, `trans`.

## Services

- Services are classes containing mostly `@classmethod` and `@staticmethod` methods. They are not instantiated.
- Fetch helpers should validate ownership by including `user_uid` in queries.
- Raise `JSRError` as soon as a requested entity is missing or invalid.
- Use model helper methods instead of manually building SQL queries when possible.
- Generate new resource ids with `await Model.create_uid(session)`.
- After creating or changing ORM objects, follow the surrounding transaction pattern:
  - use `await model.save(session)` when the nearby service commits through model helpers;
  - use `session.add(...)` plus `await session.flush()` when the nearby service keeps the transaction open;
  - call `await session.refresh(model)` before returning fresh model state when the nearby service does it.
- Return serialized models with `.json` or `.info`, not raw ORM instances.
- Keep side effects visible. For example, when a transaction changes an account balance, update the account in the same service method near the transaction mutation.

## Routes

- Routes are thin `aiohttp` functions decorated on a `RouteTableDef`.
- Accept `(req: Request, session)` and read `req['current_user']` inside handlers that need authentication.
- Extract path ids with `req.match_info.get('uid')`.
- Extract request bodies with `payload = await req.json()`.
- Pass `user.uid` into services for user-scoped operations.
- Do not put validation or database mutation logic in route handlers unless an existing nearby route already does.

## Models

- SQLAlchemy models inherit from `Base`.
- Use typed mapped columns: `uid: Mapped[str] = mapped_column(...)`.
- Define enum classes as `class AccountType(str, Enum)` or similar when values are stored and serialized as strings.
- Constructors set required fields explicitly and call private validation helpers.
- Validation helpers should raise `JSRError` with concise user-facing messages.
- Model `edit` methods should protect fields that must not be updated directly and validate any changed fields before delegating to `super().edit`.
- Serialization belongs in `@property` methods such as `json` or `info`.
- Serialize `Decimal` values as strings and datetimes as integer timestamps, matching existing API responses.

## Errors

- Use `JSRError` for application errors.
- Use the existing error code style when a code is needed: `JSRError('not_found', message='...')`.
- For validation failures, `JSRError(message='...')` is enough unless nearby code uses a specific error code.
- Error messages are short and direct. Include a uid in missing-resource messages when useful.
- Avoid broad exception handling unless the nearby validation code already uses it for parsing input.

## Types

- Add type hints for service method parameters and return values when touching or adding methods.
- Use built-in generic syntax: `list[dict]`, `str | None`, `tuple[str, str | None]`.
- Keep payloads typed as `dict` unless a typed schema layer already exists for that endpoint.
- Avoid introducing dataclasses, pydantic models, repositories, or dependency injection containers unless the project already has that layer for the feature you are editing.

## Tests

- Keep tests small and endpoint-focused.
- Follow existing test naming under `tests/`.
- When changing service behavior, prefer adding a focused test for the API behavior or model validation that changed.
- Do not rewrite test infrastructure as part of a feature change.

## Examples

### Thin Routes

Bad:

```python
@accounts.post('/api/accounts')
async def create_account(req: Request, session):
  payload = await req.json()
  if not payload.get('name'):
    raise JSRError(message='Account name is required')
  account_uid = await Account.create_uid(session)
  account = Account(uid=account_uid, user_uid=req['current_user'].uid, **payload)
  await account.save(session)
  return account.json
```

Good:

```python
@accounts.post('/api/accounts')
async def create_account(req: Request, session):
  payload = await req.json()
  user = req['current_user']
  result = await AccountService.create(session, user.uid, payload)
  return result
```

### Service Fetching

Bad:

```python
@classmethod
async def get(cls, session: AsyncSession, uid: str, user_uid: str) -> dict:
  account = await session.get(Account, uid)
  if account is None:
    return {}
  return account.json
```

Good:

```python
@staticmethod
async def get_account(session: AsyncSession, uid: str, user_uid: str) -> Account:
  account = await Account.first(session, uid=uid, user_uid=user_uid)
  if not account: raise JSRError('not_found', message=f'Account[{uid}] not found!')
  return account

@classmethod
async def get(cls, session: AsyncSession, uid: str, user_uid: str) -> dict:
  account = await cls.get_account(session, uid, user_uid)
  return account.json
```

### Model Validation

Bad:

```python
def __init__(self, uid, user_uid, **kwargs):
  self.uid = uid
  self.user_uid = user_uid
  self.name = kwargs['name']
  self.currency_code = kwargs['currency_code']
```

Good:

```python
def __init__(self, uid, user_uid, **kwargs) -> None:
  self.uid = uid
  self.user_uid = user_uid
  self.name = self._validate_name(**kwargs)
  self.currency_code = self._validate_currency(**kwargs)
```

