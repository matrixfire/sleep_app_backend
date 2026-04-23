# Phase 0 Contract (user_manage)

## Scope

This document freezes the v0.1 boundary and contract for `#108` (logout/cancel/account center) so subsequent modules can follow one template.

## Status Contract

- `terminal_user.status`
  - `0`: enabled
  - `1`: disabled
  - `2`: cancelled

- `is_online` (admin list/detail output)
  - `0`: offline
  - `1`: online
  - `2`: cancelled

Rules:

- If `status=2`, `is_online` must always be `2`.
- If `status!=2`, `is_online` is computed from terminal Redis sessions.

## API Contract

- Existing: `POST /terminal/auth/logout`
  - Input: `{"token": "<access_token>"}`
  - Effect: clear current session tokens in Redis.

- New: `POST /terminal/auth/cancel`
  - Auth: terminal bearer token (`Depends(get_current_terminal_user)`).
  - Input: none (token from `Authorization` header).
  - Effect:
    1. set `terminal_user.status = "2"`
    2. clear all Redis sessions for that terminal user
    3. subsequent profile/API calls with old tokens must fail.

## Compatibility Guardrails

- Keep `/terminal/**` route prefix unchanged.
- Do not change admin endpoint URLs.
- Keep error envelope compatible with current frontend expectations.
- Keep behavior logs and historical records retained (logical cancel only, no physical delete in v0.1).

## Phase 3 Modular Guardrails (Agreed)

Goal: keep delivery speed while preventing `user_manage` from becoming a monolith.

### 1) Physical Isolation (mandatory)

The following capabilities must be physically isolated in independent files:

- sleep
- nap
- focus
- breath
- meditation

For each capability, use dedicated files at minimum:

- API file (example: `api/sleep_api.py`)
- Service file (example: `services/sleep_service.py`)

Do not mix multiple capability business logic in one API/service file.

### 2) Current Boundary (mandatory)

At current phase, these capabilities stay in `user_manage` only as:

- terminal user preference + behavior record handling

They must not expand into unrelated cross-domain responsibilities.

### 3) Split-out Readiness (mandatory)

If a capability grows complex, it must be extracted to an independent sub-module.

Use these split triggers:

- trigger A: new related tables for this capability >= 3
- trigger B: requires independent admin config/approval/task workflow
- trigger C: dedicated API endpoints for this capability >= 10
- trigger D: requires independent permission model or release rhythm

Execution rule:

- If any 2 triggers are met, start split-out immediately.
