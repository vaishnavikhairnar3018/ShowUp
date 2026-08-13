# Project Development Rules

## 1. Core Principles
* Build a secure, clean, maintainable, production-ready Django application.
* Security and correctness take priority over speed.
* Do not make destructive changes without explicit approval.
* Never delete files, directories, databases, migrations, or production data without confirmation.
* Never expose secrets, API keys, tokens, passwords, credentials, private keys, or signing credentials.
* Never hardcode secrets.
* Never disable security controls to make development easier.
* Never use insecure temporary workarounds.
* Never claim that the application is "100% secure."
* When uncertain about a security-sensitive decision, stop and explain the issue before proceeding.
* Prefer simple, maintainable solutions over unnecessary complexity.

---

## 2. Antigravity Workflow

### Before changing existing code
* Inspect the relevant existing code first.
* Understand the current architecture.
* Check existing tests.
* Check existing models and migrations.
* Check URL configuration.
* Check authentication/authorization.
* Check environment configuration.
* Check dependencies.
* Check Git status.
* Do not overwrite working functionality unnecessarily.

### Before major changes
Explain:
1. What will change.
2. Why it is necessary.
3. Which files will change.
4. Security implications.
5. Database/migration implications.
6. Testing required.
7. Git commit/checkpoint recommendation.

Do not make major architectural changes silently.

---

## 3. Git and GitHub

Git is used continuously during development.

### Before starting work
* Check `git status`.
* Never overwrite unrelated user changes.
* Never reset or clean the repository without explicit approval.
* Never force-push without explicit approval.

### After a logical feature
* Run tests.
* Run Django checks.
* Review changed files.
* Review the Git diff.
* Remove debugging code.
* Confirm no secrets are present.
* Create a focused Git commit.

Preferred commit style:
* `feat: add user authentication`
* `fix: validate book creation input`
* `security: prevent unauthorized resource access`
* `test: add authentication tests`
* `refactor: simplify book repository`

### Never commit
* `.env`
* passwords
* API keys
* private keys
* database credentials
* production credentials
* certificates
* secret configuration
* local databases containing sensitive data
* `__pycache__/`
* virtual environments
* unnecessary IDE files

Before every push:
* Check `git diff`.
* Check staged files.
* Check for secrets.
* Check `.gitignore`.
* Run tests.
* Run Django security checks where appropriate.

---

## 4. GitHub Safety
* Treat GitHub as potentially public unless the repository is explicitly private.
* Never assume a private repository is a safe place for secrets.
* Never upload credentials.
* Never upload production database dumps.
* Never upload user personal data.
* Never upload `.env`.
* Never upload private certificates or signing keys.
* Never paste secrets into commit messages.
* Never expose server configuration unnecessarily.

If a secret is accidentally committed:
STOP. Do not simply delete the file in a later commit. The secret must be considered compromised and rotated/revoked appropriately.

---

## 5. Environment Configuration
Maintain separate environments: Development, Testing, Staging, Production.
Never accidentally connect development code to production infrastructure.
Use environment variables for secrets (`SECRET_KEY`, Database credentials, API keys, etc.).
Provide a safe `.env.example`.

---

## 6. Django Security Settings
Production must use appropriate Django security settings.
Review `DEBUG`, `SECRET_KEY`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, `SESSION_COOKIE_HTTPONLY`, `SECURE_HSTS_SECONDS`, `SECURE_CONTENT_TYPE_NOSNIFF`, `X_FRAME_OPTIONS`.
Run `python manage.py check --deploy` before production deployment.

---

## 7. Django SECRET_KEY
* Never hardcode the production `SECRET_KEY` in Git.
* Never reuse a publicly exposed secret key.
* Never put the production secret in frontend code.
* Never print the secret or commit it to GitHub.

---

## 8. Django ORM / Database
* Use Django ORM instead of manually constructed SQL wherever practical.
* Never build SQL queries through string concatenation.
* Apply database constraints and unique constraints where appropriate.
* Use transactions for operations requiring atomicity.
* Avoid N+1 queries. Use `select_related()` and `prefetch_related()`.

---

## 9. Database Migrations
* Every model schema change must have an appropriate migration.
* Never manually edit existing migration history unless there is a documented reason.
* Review migration SQL when a change could be destructive.
* Run `python manage.py makemigrations --check` before committing.

---

## 10. Database Constraints
Enforce important rules at both application and database level (unique values, required relationships, appropriate indexes, constraints).

---

## 11. Authentication
* Passwords must never be stored in plaintext. Use Django's password hashing mechanisms.
* Implement secure login/logout and session handling.
* Do not log passwords or tokens.

---

## 12. Authorization
Always enforce authorization server-side.
* Never trust client-supplied role information, user IDs, ownership, prices, or permissions.
* Verify ownership, roles, and permissions server-side.
* Test for IDOR, privilege escalation, and admin bypass.

---

## 13. Django Views
Every view must consider Authentication, Authorization, Input validation, Error handling, Rate limiting, CSRF, and Sensitive information exposure. Keep business logic modular.

---

## 14. Django Forms / Serializers
Server-side validation is mandatory for type, required fields, length, format, relationships, ranges, ownership, and permissions.

---

## 15. Django REST API
If using DRF: Use serializers, authentication classes, permission classes, pagination, rate limiting, and safe error messages without stack traces.

---

## 16. API Security
Verify Authentication, Authorization, Input validation, and Resource ownership. Test access as unauthenticated, normal user, different user, and admin.

---

## 17. CSRF
Keep Django CSRF protection enabled. Never use `@csrf_exempt` without a documented, reviewed security reason.

---

## 18. CORS
Configure CORS explicitly allowing only required origins. CORS is not a substitute for backend authorization.

---

## 19. XSS
Treat user content as untrusted. Escape output appropriately. Sanitise any HTML if required.

---

## 20. SQL Injection
Prefer Django ORM and parameterized queries. Never concatenate user input into SQL strings.

---

## 21. File Uploads
Validate file size, extension, MIME type, generate safe filenames, and apply access controls.

---

## 22. Sensitive Data
Minimize personal data collection. Encrypt sensitive data where appropriate. Avoid putting sensitive data in URLs or logs.

---

## 23. API Responses
Return only necessary fields. Use explicit serializers/response schemas.

---

## 24. Error Handling
Production responses must not expose stack traces, SQL queries, file paths, or secrets. Provide safe user messages and log diagnostic info server-side.

---

## 25. Logging
Never log passwords, API keys, tokens, session secrets, or private keys.

---

## 26. Rate Limiting / Abuse Prevention
Implement rate limiting for login, registration, search, and expensive API operations.

---

## 27. Business Logic Security
Server must determine authoritative prices, discounts, stock, permissions, and roles. Never trust client values for business rules.

---

## 28. Transactions
Use database transactions (`transaction.atomic()`) for operations that must succeed or fail together (orders, stock updates, payments).

---

## 29. Concurrency / Race Conditions
Use database constraints, transactions, locking (`select_for_update()`), or atomic operations to prevent race conditions on stock, bookings, and counters.

---

## 30. Performance
Avoid N+1 queries, use indexes, pagination, and keep API responses reasonably sized.

---

## 31. Dependencies
Explain why packages are needed, check compatibility/vulnerabilities, keep dependencies pinned.

---

## 32. Python Code Quality
Follow PEP 8, meaningful names, focused functions/classes, handle exceptions intentionally.

---

## 33. Testing
Test authentication, authorization, models, business logic, validation, and permissions. Include security test cases (unauthorized access, invalid data, race conditions).

---

## 34. Django Test Commands
Run `python manage.py check`, `python manage.py test`, `python manage.py makemigrations --check`.

---

## 35. Git Workflow & Safety
Inspect $\rightarrow$ Plan $\rightarrow$ Implement small feature $\rightarrow$ Test $\rightarrow$ Security review $\rightarrow$ Review diff $\rightarrow$ Commit $\rightarrow$ Push.
Never run destructive git commands (`reset --hard`, `clean -fd`, `push --force`) without explicit user approval.

---

## 36. Before Every Push Checklist
Verify status, diff, staged files, secrets, `.env`, run tests & checks before pushing.

---

## 37. Final Quality Gate & Definition of Done
A feature is done when backend validation, authorization, error handling, tests, security considerations, and clean git commits are complete.
