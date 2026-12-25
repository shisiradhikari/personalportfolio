# Full-Stack Website Architecture and File Structure
## FastAPI + Python + uv + Vue 3 + TypeScript + MongoDB

**Document type:** Technical architecture and implementation blueprint  
**Architecture style:** Modular monolith / layered backend + component-based frontend  
**Repository style:** Monorepo with independently runnable frontend and backend  
**Backend:** Python, FastAPI, Pydantic, uv  
**Frontend:** Vue 3, TypeScript, Vite, Vue Router, Pinia  
**Database:** MongoDB  
**API communication:** REST over HTTP/HTTPS with JSON

---

# 1. Project Objective

This document defines a proposed full-stack architecture for rebuilding the website as a dynamic application.

The target system uses FastAPI for APIs, Vue 3 for the frontend, MongoDB for persistence, and uv for Python environment and dependency management. The backend is divided into API, service, repository, schema, and database layers.

The goal is to keep the system modular, testable, and maintainable without introducing microservices before they are needed.

## 1.1 Architectural decisions

| Concern | Decision |
|---|---|
| Repository | Monorepo |
| Backend framework | FastAPI |
| Backend language | Python |
| Python environment/dependencies | uv |
| Frontend framework | Vue 3 |
| Frontend language | TypeScript |
| Frontend build tool | Vite |
| Client-side routing | Vue Router |
| Frontend shared state | Pinia, only where shared state is needed |
| Database | MongoDB |
| MongoDB driver | PyMongo Async API |
| API style | Versioned REST API |
| API payload format | JSON |
| Backend validation | Pydantic |
| Testing | pytest + HTTPX; Vitest + Vue Test Utils |
| Local infrastructure | Docker Compose |
| Deployment | Frontend and API can be deployed independently |

**MongoDB driver decision:** For a new asynchronous FastAPI application, use PyMongo's `AsyncMongoClient` API. MongoDB documents it as the async API intended for asyncio applications. Avoid starting a new project on Motor because MongoDB has deprecated Motor in favor of PyMongo Async.

---

# 2. High-Level System Architecture

```text
                         VISITOR
                            |
                            v
                    VUE 3 APPLICATION
                   TypeScript + Vite
                            |
                     Vue Router
                            |
                     View / Pages
                            |
                    Components / Stores
                            |
                       API Client
                            |
                      HTTPS / JSON
                            |
                            v
                    FASTAPI APPLICATION
                            |
                     API ROUTER LAYER
                     /api/v1/...
                            |
                  Request / Auth Dependencies
                            |
                            v
                     SERVICE LAYER
                  Application use cases
                            |
                            v
                    REPOSITORY LAYER
                   Data-access operations
                            |
                            v
                   PYMONGO ASYNC DRIVER
                            |
                            v
                        MONGODB
             +--------------+--------------+
             |              |              |
             v              v              v
          articles        users       subscriptions
```

## 2.1 Responsibility boundaries

### Vue frontend
- Displays pages and reusable UI components.
- Manages browser navigation.
- Collects user input.
- Performs client-side validation for usability.
- Calls backend endpoints.
- Displays loading, success, empty, and error states.
- Manages transient and shared client-side state.

The frontend must not connect directly to MongoDB or contain database credentials.

### FastAPI backend
- Exposes the API.
- Validates requests.
- Enforces authentication and authorization where required.
- Applies business rules.
- Calls repositories.
- Converts database documents into API response schemas.
- Handles errors consistently.
- Manages application startup and shutdown.

### MongoDB
Stores articles and metadata, and optionally users, categories, tags, and newsletter subscriptions.

### uv
Manages the backend virtual environment, Python dependencies, lockfile, and backend commands. uv is not the Python runtime or web server.

---

# 3. Recommended Monorepo Structure

```text
website-platform/
│
├── backend/
│   ├── pyproject.toml
│   ├── uv.lock
│   ├── .python-version
│   ├── .env.example
│   ├── .gitignore
│   ├── README.md
│   │
│   ├── src/
│   │   └── app/
│   │       ├── __init__.py
│   │       ├── main.py
│   │       ├── lifespan.py
│   │       │
│   │       ├── api/
│   │       │   ├── __init__.py
│   │       │   ├── router.py
│   │       │   └── v1/
│   │       │       ├── __init__.py
│   │       │       ├── router.py
│   │       │       └── endpoints/
│   │       │           ├── __init__.py
│   │       │           ├── health.py
│   │       │           ├── articles.py
│   │       │           ├── categories.py
│   │       │           ├── tags.py
│   │       │           ├── search.py
│   │       │           ├── newsletter.py
│   │       │           ├── auth.py
│   │       │           └── admin.py
│   │       │
│   │       ├── core/
│   │       │   ├── __init__.py
│   │       │   ├── config.py
│   │       │   ├── logging.py
│   │       │   ├── security.py
│   │       │   ├── exceptions.py
│   │       │   └── constants.py
│   │       │
│   │       ├── db/
│   │       │   ├── __init__.py
│   │       │   ├── mongo.py
│   │       │   ├── collections.py
│   │       │   └── indexes.py
│   │       │
│   │       ├── models/
│   │       │   ├── __init__.py
│   │       │   ├── article.py
│   │       │   ├── user.py
│   │       │   ├── category.py
│   │       │   ├── tag.py
│   │       │   └── subscription.py
│   │       │
│   │       ├── schemas/
│   │       │   ├── __init__.py
│   │       │   ├── common.py
│   │       │   ├── article.py
│   │       │   ├── category.py
│   │       │   ├── tag.py
│   │       │   ├── user.py
│   │       │   ├── auth.py
│   │       │   ├── newsletter.py
│   │       │   └── pagination.py
│   │       │
│   │       ├── repositories/
│   │       │   ├── __init__.py
│   │       │   ├── article_repository.py
│   │       │   ├── category_repository.py
│   │       │   ├── tag_repository.py
│   │       │   ├── user_repository.py
│   │       │   └── subscription_repository.py
│   │       │
│   │       ├── services/
│   │       │   ├── __init__.py
│   │       │   ├── article_service.py
│   │       │   ├── category_service.py
│   │       │   ├── search_service.py
│   │       │   ├── newsletter_service.py
│   │       │   ├── auth_service.py
│   │       │   └── publishing_service.py
│   │       │
│   │       ├── dependencies/
│   │       │   ├── __init__.py
│   │       │   ├── database.py
│   │       │   ├── authentication.py
│   │       │   └── pagination.py
│   │       │
│   │       ├── middleware/
│   │       │   ├── __init__.py
│   │       │   ├── request_id.py
│   │       │   └── timing.py
│   │       │
│   │       └── utils/
│   │           ├── __init__.py
│   │           ├── slug.py
│   │           ├── datetime.py
│   │           └── serialization.py
│   │
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── unit/
│   │   │   ├── test_article_service.py
│   │   │   ├── test_auth_service.py
│   │   │   └── test_slug.py
│   │   ├── integration/
│   │   │   ├── test_article_repository.py
│   │   │   └── test_user_repository.py
│   │   └── api/
│   │       ├── test_health.py
│   │       ├── test_articles.py
│   │       └── test_auth.py
│   │
│   ├── scripts/
│   │   ├── create_indexes.py
│   │   └── seed_database.py
│   │
│   └── migrations/
│       └── README.md
│
├── frontend/
│   ├── package.json
│   ├── pnpm-lock.yaml
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── tsconfig.app.json
│   ├── tsconfig.node.json
│   ├── index.html
│   ├── .env.example
│   ├── .gitignore
│   ├── README.md
│   │
│   ├── public/
│   │   └── favicon.svg
│   │
│   └── src/
│       ├── main.ts
│       ├── App.vue
│       │
│       ├── api/
│       │   ├── client.ts
│       │   ├── articles.ts
│       │   ├── categories.ts
│       │   ├── tags.ts
│       │   ├── search.ts
│       │   ├── newsletter.ts
│       │   └── auth.ts
│       │
│       ├── assets/
│       │   ├── images/
│       │   ├── icons/
│       │   └── styles/
│       │       ├── main.css
│       │       ├── variables.css
│       │       └── typography.css
│       │
│       ├── components/
│       │   ├── common/
│       │   │   ├── AppHeader.vue
│       │   │   ├── AppFooter.vue
│       │   │   ├── AppButton.vue
│       │   │   ├── AppInput.vue
│       │   │   ├── LoadingState.vue
│       │   │   ├── ErrorState.vue
│       │   │   └── EmptyState.vue
│       │   ├── articles/
│       │   │   ├── ArticleCard.vue
│       │   │   ├── ArticleContent.vue
│       │   │   ├── ArticleMeta.vue
│       │   │   ├── ArticleList.vue
│       │   │   └── RelatedArticles.vue
│       │   ├── navigation/
│       │   │   ├── MainNavigation.vue
│       │   │   └── Breadcrumbs.vue
│       │   └── newsletter/
│       │       └── NewsletterForm.vue
│       │
│       ├── composables/
│       │   ├── useArticles.ts
│       │   ├── useSearch.ts
│       │   └── useNewsletter.ts
│       │
│       ├── layouts/
│       │   ├── DefaultLayout.vue
│       │   ├── ArticleLayout.vue
│       │   └── AdminLayout.vue
│       │
│       ├── router/
│       │   └── index.ts
│       │
│       ├── stores/
│       │   ├── auth.ts
│       │   └── ui.ts
│       │
│       ├── types/
│       │   ├── api.ts
│       │   ├── article.ts
│       │   ├── category.ts
│       │   ├── user.ts
│       │   └── newsletter.ts
│       │
│       ├── utils/
│       │   ├── date.ts
│       │   ├── format.ts
│       │   └── validation.ts
│       │
│       └── views/
│           ├── HomeView.vue
│           ├── ArticleView.vue
│           ├── CategoryView.vue
│           ├── TagView.vue
│           ├── SearchView.vue
│           ├── AboutView.vue
│           ├── NotFoundView.vue
│           └── admin/
│               ├── DashboardView.vue
│               ├── ArticlesView.vue
│               └── ArticleEditorView.vue
│
├── infra/
│   ├── docker/
│   │   ├── backend.Dockerfile
│   │   └── frontend.Dockerfile
│   └── nginx/
│       └── nginx.conf
│
├── docs/
│   ├── architecture.md
│   ├── api-contract.md
│   ├── database-schema.md
│   ├── data-flow.md
│   ├── deployment.md
│   └── development-setup.md
│
├── .github/
│   └── workflows/
│       ├── backend-ci.yml
│       └── frontend-ci.yml
│
├── docker-compose.yml
├── .gitignore
├── .editorconfig
├── Makefile
└── README.md
```

This is a proposed structure. Empty folders should only be created when their responsibility is needed. Admin, authentication, newsletter persistence, and deployment-specific directories can be added incrementally.

---

# 4. Backend Architecture in Detail

The backend uses a layered structure:

```text
HTTP request
    |
    v
API endpoint / router
    |
    v
Pydantic request validation
    |
    v
Service / use case
    |
    v
Repository
    |
    v
MongoDB collection
```

The response travels back through the same layers:

```text
MongoDB result
    |
    v
Repository returns data
    |
    v
Service applies business rules
    |
    v
Pydantic response schema
    |
    v
FastAPI serializes JSON
    |
    v
Vue API client receives response
```

## 4.1 `main.py`
Creates the FastAPI application, registers routers, middleware, exception handlers, metadata, and lifespan. It should not contain article business logic or MongoDB queries.

## 4.2 `lifespan.py`
Manages startup and shutdown.

Startup:
1. Load configuration.
2. Create the MongoDB async client.
3. Ping the database.
4. Store the client/database in application state.
5. Ensure indexes exist if this is part of the deployment process.

Shutdown:
1. Close the MongoDB client.
2. Release application resources.

Reuse one application-scoped client. Do not create a new MongoDB client for every HTTP request.

## 4.3 `api/`
Contains HTTP-facing route definitions. Endpoints receive parameters, use dependencies, call services, and return response schemas. They should not contain long MongoDB queries or complex business rules.

## 4.4 `core/`
Cross-cutting configuration:
- `config.py`: environment settings and validation.
- `logging.py`: structured logging.
- `security.py`: password hashing and token utilities.
- `exceptions.py`: application exception types.
- `constants.py`: shared constants.

## 4.5 `db/`
MongoDB infrastructure:
- `mongo.py`: create and expose `AsyncMongoClient` and database.
- `collections.py`: central collection names/accessors.
- `indexes.py`: index definitions and creation.

## 4.6 `models/`
Contains database document representations and internal domain structures. Keep MongoDB-specific details such as `_id` and BSON `ObjectId` conversion out of the public API contract.

## 4.7 `schemas/`
Contains API request and response schemas. Separate create, update, and response schemas. A public response must not expose password hashes, internal secrets, or private fields.

## 4.8 `repositories/`
Contains database access:
- Find article by slug.
- List published articles.
- Insert or update an article.
- Find user by email.
- Insert a subscription.
- Apply pagination and sorting.

A repository should not decide whether an article is allowed to be published. That rule belongs in a service.

## 4.9 `services/`
Contains application use cases and business rules:
- Create and update articles.
- Generate or validate slugs.
- Check slug uniqueness.
- Enforce publication rules.
- Coordinate repository operations.
- Prepare response data.

## 4.10 `dependencies/`
Contains FastAPI dependencies such as database handles, current authenticated user, authorization checks, and pagination parameters.

## 4.11 `middleware/`
Contains request-wide processing such as request IDs, request timing, and logging context. Normal business logic does not belong here.

---

# 5. Frontend Architecture in Detail

```text
Browser URL
    |
    v
Vue Router
    |
    v
View component
    |
    v
Composable / Store
    |
    v
API module
    |
    v
HTTP client
    |
    v
FastAPI
```

- `main.ts`: bootstraps Vue and registers router, Pinia if used, and global styles.
- `App.vue`: root component and route outlet.
- `views/`: route-level pages such as homepage, article, category, search, and optional admin pages.
- `components/`: reusable interface elements such as article cards, header, footer, forms, and loading states.
- `api/`: backend communication modules and shared HTTP client.
- `composables/`: reusable Composition API logic such as `useArticles()` and `useSearch()`.
- `stores/`: shared state that genuinely needs to be available across multiple parts of the application.
- `types/`: TypeScript types that match the API contract.
- `layouts/`: shared page shells.

Do not put raw `fetch()` calls throughout unrelated Vue components. Centralize API communication in `api/`.

---

# 6. MongoDB Database Design

Use one application database initially:

```text
website_db
├── articles
├── users
├── categories
├── tags
└── subscriptions
```

Not every collection is mandatory for the first release. Categories and tags can initially be embedded in article documents if they do not need independent management.

## 6.1 `articles`

Illustrative document:

```json
{
  "_id": "ObjectId",
  "title": "Example Article",
  "slug": "example-article",
  "description": "Short article description",
  "content": "# Article content",
  "status": "published",
  "author_id": "ObjectId",
  "category_ids": [],
  "tags": ["engineering", "software"],
  "cover_image": null,
  "published_at": "2026-12-25T10:00:00Z",
  "created_at": "2026-12-20T10:00:00Z",
  "updated_at": "2026-12-25T10:00:00Z"
}
```

The `content` field could store Markdown or structured rich text. Choose one format and define safe rendering. Do not render arbitrary untrusted HTML without sanitization.

## 6.2 `users`

```json
{
  "_id": "ObjectId",
  "email": "author@example.com",
  "password_hash": "hashed-value",
  "display_name": "Author",
  "role": "admin",
  "is_active": true,
  "created_at": "2026-12-20T10:00:00Z"
}
```

Only add user accounts if the website needs protected administration or reader accounts.

## 6.3 `categories`

```json
{
  "_id": "ObjectId",
  "name": "Engineering",
  "slug": "engineering",
  "description": "Engineering articles"
}
```

## 6.4 `subscriptions`

```json
{
  "_id": "ObjectId",
  "email": "reader@example.com",
  "name": "Reader",
  "status": "pending",
  "confirmation_token_hash": null,
  "subscribed_at": "2026-12-25T10:00:00Z",
  "confirmed_at": null
}
```

If an external newsletter provider is selected, the local database may only need provider identifiers and synchronization status, or may not need a subscription collection.

## 6.5 Recommended indexes

| Collection | Index | Purpose |
|---|---|---|
| `articles` | Unique `slug` | Prevent duplicate article URLs |
| `articles` | `status`, `published_at` | Efficient published listing |
| `articles` | `category_ids` | Category filtering |
| `articles` | `tags` | Tag filtering |
| `users` | Unique normalized `email` | Prevent duplicate accounts |
| `categories` | Unique `slug` | Stable category URLs |
| `subscriptions` | Unique normalized `email` | Prevent duplicate subscriptions |

Index choices must be validated against actual query patterns.

---

# 7. API Design

Use a versioned API prefix: `/api/v1`.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/health` | Health check |
| GET | `/api/v1/articles` | List published articles |
| GET | `/api/v1/articles/{slug}` | Get article by slug |
| GET | `/api/v1/categories` | List categories |
| GET | `/api/v1/categories/{slug}/articles` | List category articles |
| GET | `/api/v1/tags/{tag}/articles` | List articles by tag |
| GET | `/api/v1/search?q=...` | Search articles |
| POST | `/api/v1/newsletter/subscriptions` | Subscribe to newsletter |

Optional protected admin endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/auth/login` | Admin login |
| POST | `/api/v1/auth/refresh` | Refresh access token |
| POST | `/api/v1/admin/articles` | Create article |
| PATCH | `/api/v1/admin/articles/{id}` | Update article |
| DELETE | `/api/v1/admin/articles/{id}` | Delete article |
| POST | `/api/v1/admin/articles/{id}/publish` | Publish article |

Use pagination for article lists, for example:

```text
GET /api/v1/articles?page=1&page_size=10
```

For larger collections, cursor-based pagination can be introduced. Define stable sorting so results do not jump between pages.

---

# 8. End-to-End Data Flow

## 8.1 Homepage article list

```text
Visitor opens homepage
        |
        v
Vue Router loads HomeView
        |
        v
HomeView calls useArticles()
        |
        v
useArticles calls api/articles.ts
        |
        v
API client sends GET /api/v1/articles
        |
        v
FastAPI article router
        |
        v
ArticleService.list_published()
        |
        v
ArticleRepository.list_published()
        |
        v
MongoDB articles collection
        |
        v
Repository returns documents
        |
        v
Service maps data to response
        |
        v
FastAPI returns JSON
        |
        v
Vue updates reactive state
        |
        v
ArticleCard components render list
```

## 8.2 Article detail

```text
Visitor selects an article
        |
        v
Vue Router navigates to /articles/:slug
        |
        v
ArticleView reads slug from route
        |
        v
API client sends GET /api/v1/articles/:slug
        |
        v
FastAPI validates route parameter
        |
        v
ArticleService.get_by_slug()
        |
        v
ArticleRepository.find_by_slug()
        |
        v
MongoDB query
        |
        v
Article response schema
        |
        v
JSON response
        |
        v
ArticleView renders content
```

## 8.3 Admin creates an article

```text
Admin opens editor
       |
       v
Vue form collects fields
       |
       v
Frontend validates required fields
       |
       v
API client sends POST request + token
       |
       v
FastAPI authentication dependency
       |
       v
Pydantic validates request body
       |
       v
ArticleService checks permissions and slug
       |
       v
ArticleRepository inserts document
       |
       v
MongoDB returns inserted ID
       |
       v
API returns created article
       |
       v
Vue shows success state
```

The backend must repeat all security and validation checks. Frontend validation is not a security boundary.

---

# 9. Environment and Configuration

## 9.1 Backend `.env.example`

```env
APP_NAME=Website API
APP_ENV=development
DEBUG=true
API_V1_PREFIX=/api/v1

HOST=127.0.0.1
PORT=8000

MONGODB_URI=mongodb://localhost:27017
MONGODB_DATABASE=website_db

CORS_ORIGINS=http://localhost:5173

JWT_SECRET=replace-with-a-long-random-secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

This is a template. Real secrets belong in an ignored `.env` file or deployment secret manager.

## 9.2 Frontend `.env.example`

```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

Only public configuration should use the `VITE_` prefix. Never put MongoDB credentials, JWT signing secrets, or private API keys in frontend environment variables because Vite exposes these values to browser code.

## 9.3 Configuration flow

```text
Environment variables
        |
        v
Pydantic Settings
        |
        v
Validated application configuration
        |
        +------> MongoDB connection
        +------> CORS settings
        +------> JWT configuration
        +------> Logging / runtime mode
```

---

# 10. uv and Backend Environment

The backend should be an independent uv project.

Example setup:

```bash
cd backend

uv init --package

uv add "fastapi[standard]"
uv add pydantic-settings
uv add pymongo
uv add email-validator

uv add --dev pytest pytest-asyncio httpx ruff mypy

uv lock
```

Example `pyproject.toml`:

```toml
[project]
name = "website-api"
version = "0.1.0"
description = "FastAPI backend for the website"
readme = "README.md"
requires-python = ">=3.11"
dependencies = [
    "fastapi[standard]",
    "pydantic-settings",
    "pymongo",
    "email-validator",
]

[dependency-groups]
dev = [
    "pytest",
    "pytest-asyncio",
    "httpx",
    "ruff",
    "mypy",
]

[tool.fastapi]
entrypoint = "app.main:app"

[tool.ruff]
line-length = 100
target-version = "py311"

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]
```

For a `src/` layout, configure the build backend and package discovery in `pyproject.toml`. Verify the package can be imported from the environment rather than relying on the working directory.

Run the backend:

```bash
uv sync --dev
uv run fastapi dev
```

Run tests and lint:

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

Commit `uv.lock` so developers and CI use reproducible dependency resolution.

---

# 11. Frontend Environment

Create the Vue application with Vite:

```bash
cd frontend

pnpm create vite . --template vue-ts
pnpm install
pnpm add vue-router pinia
```

Recommended frontend scripts should include:
- `dev`
- `build`
- `preview`
- `type-check`
- `test`

The exact scripts depend on the generated Vite template and installed tooling.

Run the frontend:

```bash
pnpm run dev
```

The default Vite development port is commonly `5173`.

---

# 12. Local Development with Docker Compose

A basic local environment can run MongoDB in Docker while the backend and frontend run directly on the developer machine.

Example `docker-compose.yml`:

```yaml
services:
  mongodb:
    image: mongo:8
    container_name: website-mongodb
    restart: unless-stopped
    ports:
      - "27017:27017"
    volumes:
      - mongodb_data:/data/db

volumes:
  mongodb_data:
```

Start MongoDB:

```bash
docker compose up -d mongodb
```

Run the backend and frontend in separate terminals:

```bash
cd backend
uv sync
uv run fastapi dev
```

```bash
cd frontend
pnpm install
pnpm run dev
```

For production, use MongoDB authentication, private networking, persistent storage, backups, and managed secrets. Do not expose a production database port publicly.

---

# 13. Testing Strategy

## Backend

**Unit tests:** Test service rules without a live MongoDB instance by mocking repository boundaries. Cover slug generation, publication rules, duplicate slug behavior, authorization decisions, and input normalization.

**Repository integration tests:** Run against a dedicated test MongoDB database. Cover inserts, retrieval, unique indexes, pagination, sorting, and index creation.

**API tests:** Use FastAPI's test client or HTTPX to test status codes, request validation, response shapes, error handling, and authentication.

## Frontend

**Component tests:** Test article card rendering, newsletter validation, loading/error states, and navigation components.

**Composable/API tests:** Mock API responses and test successful loading, empty results, network errors, and search state.

**End-to-end tests:** Test homepage-to-article navigation, search, admin article creation, and newsletter submission.

---

# 14. Security Requirements

1. Keep MongoDB accessible only to the backend and trusted infrastructure.
2. Never expose MongoDB URI or server secrets to Vue.
3. Validate every request on the backend.
4. Hash passwords using a suitable password-hashing algorithm.
5. Apply authorization to admin endpoints.
6. Use secure, short-lived access tokens and a deliberate refresh-token strategy if JWT authentication is chosen.
7. Configure CORS with explicit allowed origins.
8. Rate-limit login and public subscription endpoints.
9. Normalize and uniquely index email addresses.
10. Sanitize or safely render user-authored rich content.
11. Avoid logging passwords, tokens, or private subscription data.
12. Use HTTPS in production.
13. Keep dependencies and the lockfile updated.
14. Back up MongoDB and test restoration.

---

# 15. Implementation Phases

Build the smallest vertical slice first. Do not implement every folder and feature at once.

## Phase 1 — Project foundation
- Create monorepo.
- Initialize backend with uv.
- Initialize Vue frontend with Vite.
- Add environment examples.
- Add Docker Compose for MongoDB.
- Add health endpoint.
- Verify frontend-to-backend communication.

## Phase 2 — Content API
- Define article schema.
- Create MongoDB connection lifecycle.
- Create article repository and service.
- Create article endpoints.
- Add indexes.
- Test create/list/detail operations.

## Phase 3 — Public frontend
- Create header and footer.
- Build homepage and article list.
- Build article detail page.
- Connect API modules.
- Add loading, empty, and error states.

## Phase 4 — Discovery
- Add categories and tags.
- Add search endpoint and interface.
- Add pagination and related article behavior.

## Phase 5 — Administration
Only if content needs to be managed through a browser:
- Add user model and authentication.
- Add admin authorization.
- Add article editor.
- Add draft and publish workflows.

## Phase 6 — Newsletter
- Choose an external newsletter provider or local subscription workflow.
- Implement backend integration.
- Add confirmation and unsubscribe behavior.
- Add rate limiting and abuse protection.

## Phase 7 — Production readiness
- Add CI for backend and frontend.
- Add production Docker images if needed.
- Configure HTTPS and CORS.
- Configure MongoDB backups.
- Add logs and health monitoring.
- Test deployment and recovery.

---

# 16. Important Architecture Rules

| Rule | Reason |
|---|---|
| Vue never connects to MongoDB | Protect database credentials and access |
| Endpoints do not contain database queries | Keep HTTP layer thin |
| Services do not depend on Vue | Keep business logic reusable |
| Repositories do not return HTTP responses | Separate persistence from transport |
| Schemas are separate from database documents | Avoid leaking internal fields |
| API paths are versioned | Allow controlled API evolution |
| MongoDB client is application-scoped | Avoid creating connections per request |
| Frontend API calls live in `api/` | Centralize communication |
| Shared frontend logic lives in composables | Avoid duplicated state logic |
| Secrets never enter Git | Prevent credential exposure |
| Add complexity only when needed | Avoid premature abstractions |

---

# 17. Final Architecture Summary

The proposed application is a **modular full-stack monolith** with two separately runnable applications:

1. A Vue frontend responsible for the user experience.
2. A FastAPI backend responsible for APIs, validation, business logic, security, and database access.

MongoDB stores application data. The backend uses PyMongo Async for asynchronous database operations. uv manages the Python project and locked dependencies. Vite builds and serves the Vue application.

The central request flow is:

```text
USER
 |
 v
VUE PAGE
 |
 v
COMPOSABLE / API MODULE
 |
 v
HTTP JSON REQUEST
 |
 v
FASTAPI ROUTER
 |
 v
PYDANTIC VALIDATION
 |
 v
SERVICE
 |
 v
REPOSITORY
 |
 v
PYMONGO ASYNC
 |
 v
MONGODB
 |
 v
JSON RESPONSE
 |
 v
VUE REACTIVE STATE
 |
 v
UPDATED UI
```

This structure provides a clear starting point without requiring microservices, a message broker, or unnecessary infrastructure. Those can be introduced later only when actual workload or product requirements justify them.

---

# 18. Official Technical References

- FastAPI — Bigger Applications / Multiple Files: https://fastapi.tiangolo.com/tutorial/bigger-applications/
- FastAPI — Settings and Environment Variables: https://fastapi.tiangolo.com/advanced/settings/
- FastAPI — Project setup with uv: https://fastapi.tiangolo.com/tutorial/
- MongoDB — Python Driver: https://www.mongodb.com/docs/languages/python/
- MongoDB — Migrate to PyMongo Async: https://www.mongodb.com/docs/languages/python/pymongo-driver/current/reference/migration/
- Vue — Guide: https://vuejs.org/guide/introduction.html
- Vue — TypeScript: https://vuejs.org/guide/typescript/overview.html
- Vite — Guide: https://vite.dev/guide/
- uv — Projects: https://docs.astral.sh/uv/concepts/projects/

**Implementation note:** This document defines a recommended target architecture, not an assertion that these files or features already exist. Create modules as the corresponding feature is implemented, and keep the API contract and database schema documented as they evolve.
