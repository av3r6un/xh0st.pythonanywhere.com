# Agent Instructions

Before writing Python code:

1. Read `STYLE.md`.
2. Inspect nearby files before editing.
3. Match naming, structure, imports, error handling, async database usage, and formatting style.

When generating new files:

- Keep code straightforward and explicit.
- Avoid clever abstractions, new architectural layers, or broad refactors unless the task clearly needs them.
- Preserve the project style: 2-space indentation, thin routes, service classes for business logic, model-level validation, and `JSRError` for application errors.
- Prefer existing helpers such as `Model.first`, `Model.all`, `Model.create_uid`, `model.save`, `model.edit`, and `model.json`.
- Return plain dictionaries/lists from services and keep ORM instances inside the backend layer.

## Examples

Bad:

```python
async def update_account(req, session):
  payload = await req.json()
  account = await session.get(Account, req.match_info['uid'])
  for key, value in payload.items():
    setattr(account, key, value)
  await session.commit()
  return account
```

Good:

```python
@accounts.patch('/api/accounts/{uid}')
async def update_account(req: Request, session):
  account_uid = req.match_info.get('uid')
  payload = await req.json()
  user = req['current_user']
  account = await AccountService.update(session, account_uid, user.uid, payload)
  return account
```

Bad:

```python
class AccountRepository:
  async def find_owned_account(self, session, uid, user_uid):
    ...
```

Good:

```python
class AccountService:
  
  @staticmethod
  async def get_account(session: AsyncSession, uid: str, user_uid: str) -> Account:
    account = await Account.first(session, uid=uid, user_uid=user_uid)
    if not account: raise JSRError('not_found', message=f'Account[{uid}] not found!')
    return account
```

