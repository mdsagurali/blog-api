# Blog API

A RESTful blog backend built with **Django 6.1**, **Django REST Framework**, and **JWT authentication**. It provides account management, blog post CRUD, publishing and featuring permissions, likes, comments, pagination, search, ordering, and interactive OpenAPI documentation.

## Features

- Custom user model with email-based login
- User registration, profile retrieval/update, and password change
- Password reset flow using email
- JWT access/refresh tokens, refresh-token blacklist, and token-version invalidation
- Blog post CRUD with published/draft visibility rules
- Permission-controlled publish/unpublish and feature/unfeature actions
- Like/unlike posts and nested comments
- Search, ordering, author filtering, and page-number pagination
- Swagger UI, ReDoc, and OpenAPI schema
- Automated API tests

## Tech stack

- Python 3.12+
- Django 6.1.3
- Django REST Framework 3.18.3
- SimpleJWT 5.5.1
- drf-spectacular 0.30.0
- SQLite for the included local configuration

## Project structure

```text
blog_api/
├── accounts/          # Custom user, auth serializers, JWT and account endpoints
├── blog/              # Posts, likes, comments, permissions and API endpoints
├── config/            # Django settings and root URL configuration
├── docs/              # API, architecture, frontend and deployment guides
├── manage.py
├── requirements.txt
├── .env.example
└── README.md
```

## Quick start

### 1. Clone and enter the project

```bash
git clone https://github.com/<your-username>/<your-repository>.git
cd <your-repository>
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate       # Linux/macOS
# venv\Scripts\activate      # Windows PowerShell
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

Put the generated value in `.env` as `SECRET_KEY`. Keep `.env` private and never commit it. For local development, use `DEBUG=True` and `ALLOWED_HOSTS=localhost,127.0.0.1`.

### 5. Apply migrations and create an admin account

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 6. Run the development server

```bash
python manage.py runserver
```

The API is available at `http://127.0.0.1:8000/`.

## API documentation

| Resource | URL |
|---|---|
| API root | `/` |
| Swagger UI | `/api/docs/` |
| ReDoc | `/api/redoc/` |
| OpenAPI schema | `/api/schema/` |
| Django admin | `/admin/` |

See [`docs/API_REFERENCE.md`](docs/API_REFERENCE.md) for endpoints, request examples, and permission notes.

## Authentication

1. Register using `POST /api/auth/register/`.
2. Obtain tokens using `POST /api/auth/login/` with email and password.
3. Send the access token on protected requests:

```http
Authorization: Bearer <access_token>
```

4. Refresh using `POST /api/auth/token/refresh/` and the refresh token.
5. Logout using `POST /api/auth/logout/` with the refresh token. Logout invalidates the user's current token version and blacklists the supplied refresh token.

Access tokens expire after 30 minutes; refresh tokens expire after 7 days. See [`docs/FRONTEND_INTEGRATION.md`](docs/FRONTEND_INTEGRATION.md).

## Permissions overview

- Anonymous users can list and retrieve published posts.
- Authenticated users can create posts and manage their own posts.
- Authors can view their own unpublished posts.
- Users with `blog.can_publish_post` can access all posts and publish/unpublish them.
- Users with `blog.can_feature_post` can feature/unfeature posts.
- Only authenticated users can like posts or access comment endpoints.
- Comment modification is restricted to the comment owner; draft-post comment visibility is limited by the view's access rules.

Assign the custom permissions to a Django group or user in `/admin/` after running migrations.

## Run tests

```bash
python manage.py test
```

The supplied project snapshot was tested locally with **70 tests passing**. Re-run the suite after changing code or dependencies.

## Deployment notes

The included database configuration uses SQLite and is suitable for local development or a small demonstration. For a public production deployment, configure a persistent production database, HTTPS, allowed hosts, environment variables, and SMTP credentials. Production startup intentionally requires SMTP host, username, and password when `DEBUG=False`.

Read [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) before deploying. Do not assume the project is production-ready merely because the test suite passes.

## Important security notes

- Never publish `.env`, database files, access tokens, SMTP credentials, or a real `SECRET_KEY`.
- Generate a fresh `SECRET_KEY` for every environment. Rotate any key that has been shared or uploaded.
- Set `DEBUG=False` in production and provide the real hostnames in `ALLOWED_HOSTS`.
- Use HTTPS and configure a trusted SMTP provider for password reset emails.
- The password-reset request endpoint currently distinguishes unknown email addresses from known ones; this can enable account enumeration. Consider changing it to a generic response before exposing the service publicly.
- CORS is not configured in this repository. If a browser frontend is hosted on a different origin, configure an appropriate CORS policy before integration.

## License

No license file is included. Add a license before allowing others to reuse or redistribute this project.
