# Deployment Checklist

This repository has a local SQLite configuration. A public deployment needs environment-specific infrastructure and settings; the repository does not select a hosting provider or production database for you.

## Required environment variables

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Unique, private Django secret |
| `DEBUG` | Must be `False` in production |
| `ALLOWED_HOSTS` | Comma-separated API hostnames, without URL schemes |
| `FRONTEND_URL` | Public frontend origin used to build password-reset links |
| `DEFAULT_FROM_EMAIL` | Verified sender address |
| `EMAIL_HOST` | SMTP server hostname |
| `EMAIL_PORT` | SMTP port; default 587 |
| `EMAIL_USERNAME` | SMTP username |
| `EMAIL_PASSWORD` | SMTP password/API credential |
| `EMAIL_USE_TLS` | `True` for explicit TLS (commonly port 587) |
| `EMAIL_USE_SSL` | `True` for implicit TLS (commonly port 465); do not enable both TLS and SSL |

Production startup fails fast if SMTP host, username, or password is missing. The sender address should also be a verified address with your provider.

## Deployment steps

1. Provision a persistent database (prefer PostgreSQL for production) and configure Django's `DATABASES` setting for it. The current checked-in configuration uses SQLite and is not a robust multi-instance production database setup.
2. Configure all environment variables in the hosting provider's secret/environment settings. Do not upload `.env`.
3. Set `DEBUG=False` and set `ALLOWED_HOSTS` to the exact API domain(s).
4. Set `FRONTEND_URL` to the real frontend origin.
5. Configure a real SMTP provider and verify that password-reset messages are delivered.
6. Build/install dependencies using `pip install -r requirements.txt`.
7. Run `python manage.py migrate` as a release step.
8. Run `python manage.py collectstatic --noinput` if the deployment serves Django admin static assets; configure `STATIC_ROOT` and static-file hosting as required by your platform.
9. Start the WSGI application with `config.wsgi:application` using the platform's supported WSGI server/process configuration.
10. Verify `/`, `/api/docs/`, login, protected endpoints, and password reset delivery over HTTPS.

## Security checks

Run:

```bash
python manage.py check --deploy
```

Resolve all errors and warnings for the actual deployment environment. HSTS is initially configured for one hour after HTTPS redirect is enabled. Increase the HSTS duration only after confirming HTTPS works reliably; do not enable subdomain or preload directives unless every affected hostname is HTTPS-ready.

## Before going live

- [ ] Replace the development secret with a fresh production secret.
- [ ] `DEBUG=False`.
- [ ] `ALLOWED_HOSTS` contains only real API hostnames.
- [ ] HTTPS is active and reverse-proxy HTTPS detection is configured correctly for the chosen host.
- [ ] Production database is persistent and backed up.
- [ ] SMTP credentials and sender domain are verified.
- [ ] Frontend CORS origins are explicitly allowlisted if needed.
- [ ] Password-reset email flow is tested end to end.
- [ ] Password-reset email enumeration behavior is reviewed and corrected.
- [ ] Admin credentials are strong and not reused.
- [ ] `python manage.py test` passes against the release code.
