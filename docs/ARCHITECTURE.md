# Architecture and Data Model

## Application layout

- `config/`: project settings, root routes, ASGI and WSGI entry points.
- `accounts/`: custom user model, manager, authentication serializers, token authentication, account endpoints, and OpenAPI auth scheme.
- `blog/`: post/like/comment models, serializers, object and action permissions, viewsets, routes, and API tests.

## Data model

- **User**: unique email and username; email is the login identifier. Extends Django's `AbstractBaseUser` and `PermissionsMixin`. `token_version` invalidates previously issued JWTs when incremented.
- **Post**: belongs to an author; stores title, content, publication/featured flags, and timestamps.
- **Like**: links a user to a post. A database unique constraint prevents duplicate likes by the same user on the same post.
- **Comment**: links a user to a post and stores comment text and timestamps.

## Authentication lifecycle

1. Login issues a SimpleJWT access/refresh pair containing the current `token_version` claim.
2. `CustomJWTAuthentication` compares the claim with the user's current database value.
3. Refresh requests perform the same version check before issuing refreshed tokens.
4. Logout increments `token_version` and blacklists the supplied refresh token inside a database transaction.
5. Password change and password reset also increment `token_version`, invalidating older access/refresh tokens.

## Authorization model

- `IsOwnerOrReadOnly` permits safe read methods and restricts write operations to the object's owner.
- `CanPublishPost` checks `blog.can_publish_post`.
- `CanFeaturePost` checks `blog.can_feature_post`.
- `PostViewSet.get_queryset()` limits anonymous users to published posts and ordinary authenticated users to published posts plus their own drafts. Users with publish permission can see all posts.
- Comment access for unpublished posts is limited to the author and users with publish permission.

## Important implementation boundaries

- The configured database is SQLite; production database migration/configuration is an operator task.
- CORS middleware/package is not installed or configured.
- The password reset URL is built from `FRONTEND_URL`; set it to the deployed frontend origin/path expected by your frontend.
- Password reset currently returns a validation error for an unknown email address. This is an account-enumeration risk and should be addressed before public production use.
