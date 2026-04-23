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
