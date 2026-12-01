# Frontend Integration Guide

## Base URL

Use the deployed API origin in production, for example `https://api.example.com`. Locally, use `http://127.0.0.1:8000`.

## Login and authenticated requests

1. Send `POST /api/auth/login/` with `{ "email": "...", "password": "..." }`.
2. Store tokens using the frontend's security model. Avoid persistent browser storage for sensitive tokens where possible; prefer a backend-for-frontend or secure, HttpOnly cookie architecture for higher-risk applications.
3. Send the access token in the `Authorization: Bearer <access>` header.
4. When the access token expires, call `POST /api/auth/token/refresh/` with the refresh token.
5. If refresh fails, clear the local session and ask the user to log in again.
6. On logout, call `POST /api/auth/logout/` with `{ "refresh": "<refresh-token>" }` and the access token header.

## Example fetch

```javascript
const response = await fetch(`${API_BASE_URL}/api/blog/posts/`, {
  headers: {
    Authorization: `Bearer ${accessToken}`,
    Accept: "application/json",
  },
});

if (!response.ok) {
  throw new Error(`API request failed: ${response.status}`);
}

const data = await response.json();
```

## Pagination

Post and comment list endpoints use page-number pagination. The response contains `count`, `next`, `previous`, and `results`. The configured page size is 5. Follow the `next` URL or increment the `page` query parameter.

## Password reset

- Request: `POST /api/auth/password-reset/` with `{ "email": "user@example.com" }`.
- The email link points to `${FRONTEND_URL}/reset-password/?uid=...&token=...`.
- Confirm: `POST /api/auth/password-reset/confirm/` with `uid`, `token`, `new_password`, and `confirm_password`.
- Set `FRONTEND_URL` to the real frontend origin in the deployment environment.

## CORS

This repository does not currently configure CORS. If the frontend is served from a different origin, add and configure `django-cors-headers` with an explicit allowlist of trusted frontend origins. Do not use a wildcard origin with credentialed requests.

## Explore the API

Use `/api/docs/` (Swagger UI) or `/api/redoc/` (ReDoc) to inspect generated request and response schemas.
