# Blog API

A RESTful blog backend built with **Django 6.1**, **Django REST Framework**, and **JWT authentication**. It provides account management, email verification, blog post CRUD, publishing and featuring permissions, likes, comments, pagination, search, ordering, and interactive OpenAPI documentation.

## Features

### Account Management & Authentication

- Custom user model with email-based login
- User registration with email OTP verification
- Secure OTP generation and hashed OTP storage
- OTP expiration after 5 minutes
- Email verification with a maximum of 5 incorrect attempts
- Resend verification OTP functionality
- 60-second OTP resend cooldown
- Rate limiting for OTP resend requests
- User profile retrieval and update
- Password change and password reset flow using email
- JWT access/refresh tokens
- Refresh-token rotation and blacklist
- Token-version-based invalidation
- Unverified users cannot log in

### Blog Management

- Blog post CRUD with published/draft visibility rules
- Permission-controlled publish/unpublish actions
- Permission-controlled feature/unfeature actions
- Like/unlike posts
- Nested comments
- Comment ownership restrictions

### API Features

- Search and ordering
- Author filtering
- Page-number pagination
- Swagger UI, ReDoc, and OpenAPI schema
- Automated API tests

## Tech Stack

- Python 3.12+
- Django 6.1.3
- Django REST Framework 3.18.3
- SimpleJWT 5.5.1
- drf-spectacular 0.30.0
- SQLite for the included local configuration

## Project Structure

```text
blog-api/
├── accounts/          # Custom user, authentication, OTP and account endpoints
├── blog/              # Posts, likes, comments, permissions and API endpoints
├── config/            # Django settings and root URL configuration
├── docs/              # API, architecture, frontend and deployment guides
├── manage.py
├── requirements.txt
├── .env.example
└── README.md
```

## Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/mdsagurali/blog-api.git
cd blog-api
```

### 2. Create and activate a virtual environment

**Linux/macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows PowerShell:**

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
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

Put the generated value in `.env` as `SECRET_KEY`.

Keep `.env` private and never commit it.

For local development, use:

```env
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

### 5. Apply migrations and create an admin account

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 6. Run the development server

```bash
python manage.py runserver
```

The API is available at:

`http://127.0.0.1:8000/`

## API Documentation

| Resource | URL |
|---|---|
| API root | `/` |
| Swagger UI | `/api/docs/` |
| ReDoc | `/api/redoc/` |
| OpenAPI schema | `/api/schema/` |
| Django admin | `/admin/` |

See [`docs/API_REFERENCE.md`](https://github.com/mdsagurali/blog-api/blob/main/docs/API_REFERENCE.md) for endpoints, request examples, and permission notes.

## Authentication & Email Verification

New user accounts must verify their email address before logging in.

### Registration and Verification Flow

1. Register using `POST /api/auth/register/`.
2. A six-digit verification OTP is generated and sent to the registered email address.
3. Submit the email and OTP to `POST /api/auth/verify-email/`.
4. After successful verification, the account becomes active.
5. Log in using `POST /api/auth/login/` with email and password.
6. The API returns JWT access and refresh tokens.
7. Send the access token on protected requests:

```http
Authorization: Bearer <access_token>
```

### Email Verification Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register/` | Register a new account |
| POST | `/api/auth/verify-email/` | Verify email using OTP |
| POST | `/api/auth/resend-verification/` | Request a new verification OTP |
| POST | `/api/auth/login/` | Obtain JWT tokens |

### OTP Security Rules

- OTP contains 6 digits.
- OTP is stored as a password hash, not plain text.
- OTP expires after 5 minutes.
- A maximum of 5 incorrect verification attempts is allowed.
- After 5 incorrect attempts, a new OTP must be requested.
- A successfully verified OTP is deleted.
- Resending an OTP invalidates the previous OTP.
- A 60-second cooldown applies between resend requests.
- Resend requests are rate-limited to 1 request per minute and 5 requests per hour per IP address.
- Unverified accounts cannot obtain JWT tokens.

### JWT Token Management

- Access tokens expire after 30 minutes.
- Refresh tokens expire after 7 days.
- Refresh-token rotation and blacklisting are enabled.
- Token-version-based invalidation is used.
- Logout invalidates the user's current token version and blacklists the supplied refresh token.

See [`docs/FRONTEND_INTEGRATION.md`](https://github.com/mdsagurali/blog-api/blob/main/docs/FRONTEND_INTEGRATION.md) for frontend authentication integration details.

## Permissions Overview

- Anonymous users can list and retrieve published posts.
- Authenticated users can create posts and manage their own posts.
- Authors can view their own unpublished posts.
- Users with `blog.can_publish_post` can access all posts and publish/unpublish them.
- Users with `blog.can_feature_post` can feature/unfeature posts.
- Only authenticated users can like posts or access comment endpoints.
- Comment modification is restricted to the comment owner; draft-post comment visibility is limited by the view's access rules.

Assign the custom permissions to a Django group or user in `/admin/` after running migrations.

## Run Tests

Run the automated test suite:

```bash
python manage.py test
```

The project test suite currently contains **70 automated tests**, all passing in the latest local test run.

Re-run the test suite after changing code or dependencies.

## Deployment Notes

The included database configuration uses SQLite and is suitable for local development or a small demonstration.

For a public production deployment, configure:

- A persistent production database
- HTTPS
- Appropriate allowed hosts
- Secure environment variables
- A trusted SMTP email provider
- Production-ready caching and rate limiting

The development email backend may use the console for local OTP testing. Configure real SMTP credentials for production email delivery.

Production startup intentionally requires SMTP host, username, and password when `DEBUG=False`.

Read [`docs/DEPLOYMENT.md`](https://github.com/mdsagurali/blog-api/blob/main/docs/DEPLOYMENT.md) before deploying.

Do not assume the project is production-ready merely because the test suite passes.

## Important Security Notes

- Never publish `.env`, database files, access tokens, SMTP credentials, or a real `SECRET_KEY`.
- Generate a fresh `SECRET_KEY` for every environment. Rotate any key that has been shared or uploaded.
- Set `DEBUG=False` in production and provide the real hostnames in `ALLOWED_HOSTS`.
- Use HTTPS and configure a trusted SMTP provider for password reset and email verification.
- The password-reset request endpoint currently distinguishes unknown email addresses from known ones; this can enable account enumeration. Consider changing it to a generic response before exposing the service publicly.
- CORS is not configured in this repository. If a browser frontend is hosted on a different origin, configure an appropriate CORS policy before integration.
- The current OTP throttling and email delivery implementation should receive additional production security review before public deployment.

## License

No license file is included. Add a license before allowing others to reuse or redistribute this project.
