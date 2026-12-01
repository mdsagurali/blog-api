# API Reference

Base URL for local development: `http://127.0.0.1:8000`

Protected endpoints use `Authorization: Bearer <access_token>`. JSON request bodies use `Content-Type: application/json`.

## Authentication and accounts

| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| POST | `/api/auth/register/` | Public | Create an account |
| POST | `/api/auth/login/` | Public | Obtain access and refresh JWTs; login uses email/password |
| POST | `/api/auth/token/refresh/` | Public + refresh token | Obtain a new access token |
| GET, PUT, PATCH | `/api/auth/profile/` | Required | Read or update the current profile |
| POST | `/api/auth/change-password/` | Required | Change password; requires `old_password`, `new_password`, `confirm_password` |
| POST | `/api/auth/password-reset/` | Public | Request a reset email using `email` |
| POST | `/api/auth/password-reset/confirm/` | Public | Confirm reset using `uid`, `token`, `new_password`, `confirm_password` |
| POST | `/api/auth/logout/` | Required | Logout using the current user's `refresh` token |

### Registration example

```json
{
  "email": "user@example.com",
  "username": "sampleuser",
  "first_name": "Sample",
  "last_name": "User",
  "password": "A-strong-password-123",
  "password2": "A-strong-password-123"
}
```

### Login example

```json
{
  "email": "user@example.com",
  "password": "A-strong-password-123"
}
```

The login response contains `access` and `refresh` tokens.

## Posts

| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| GET | `/api/blog/posts/` | Public | List visible posts; paginated |
| POST | `/api/blog/posts/` | Required | Create a post |
| GET | `/api/blog/posts/{id}/` | Public, subject to visibility | Retrieve a post |
| PUT, PATCH | `/api/blog/posts/{id}/` | Owner | Update own post |
| DELETE | `/api/blog/posts/{id}/` | Owner | Delete own post |
| GET | `/api/blog/posts/featured/` | Public | List featured posts visible to the caller |
| POST | `/api/blog/posts/{id}/like/` | Required | Like a post |
| DELETE | `/api/blog/posts/{id}/unlike/` | Required | Remove own like |
| POST | `/api/blog/posts/{id}/publish/` | `blog.can_publish_post` | Publish a post |
| POST | `/api/blog/posts/{id}/unpublish/` | `blog.can_publish_post` | Unpublish a post |
| POST | `/api/blog/posts/{id}/feature/` | `blog.can_feature_post` | Feature a post |
| POST | `/api/blog/posts/{id}/unfeature/` | `blog.can_feature_post` | Remove featured status |

Post creation example:

```json
{
  "title": "My first post",
  "content": "Post body goes here."
}
```

`author`, publication/featured flags, timestamps, and like/comment counts are read-only in the post serializer. The default page size is 5. List endpoints support:

- `?page=2` — page number
- `?search=django` — search title and content
- `?ordering=title` or `?ordering=-created_at` — ordering
- `?author=<user_id>` — filter by author ID

## Comments

| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| GET | `/api/blog/posts/{post_id}/comments/` | Required | List comments for a post |
| POST | `/api/blog/posts/{post_id}/comments/` | Required | Add a comment |
| GET | `/api/blog/posts/{post_id}/comments/{comment_id}/` | Required | Retrieve a comment |
| PUT, PATCH | `/api/blog/posts/{post_id}/comments/{comment_id}/` | Comment owner | Update own comment |
| DELETE | `/api/blog/posts/{post_id}/comments/{comment_id}/` | Comment owner | Delete own comment |

Create comment example:

```json
{
  "content": "Useful article."
}
```

The API schema at `/api/schema/` is the authoritative generated contract. Use Swagger UI or ReDoc to inspect exact response shapes and validation errors.
