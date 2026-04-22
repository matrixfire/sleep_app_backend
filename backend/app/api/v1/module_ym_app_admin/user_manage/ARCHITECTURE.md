# user_manage architecture

## Scope

`user_manage` is a user-domain module that supports both:

- terminal-side user features (client APIs)
- admin-side management features (operation APIs)

The external HTTP contract remains under `/terminal/**`.

## Layering

- `api/`: route declarations only
- `services/`: business orchestration
- `repositories/`: persistence access via CRUD wrappers
- `domain/`: reusable domain workflows/events
- `models/`: ORM entities
- `schemas/`: schema exports grouped by concern

## Shared platform integration

- Identity provider gateway lives in `module_common/identity`
- WeChat core capabilities live in `module_common/wechat_core`

`user_manage/services/auth_service.py` resolves identities through the common identity registry.

## Import rules

- New code must not import from deleted legacy paths under `user_manage/terminal/*` except `terminal/schema.py` during migration.
- Prefer model imports from `user_manage.models.user`.
- Prefer repository imports from `user_manage.repositories.*`.
