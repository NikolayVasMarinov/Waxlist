# Waxlist

**Good music. Better on wax.**

Waxlist is a vinyl record marketplace built for collectors and independent sellers. Discover records across genres and decades, keep a list of favourites, and contact sellers directly about the records you want. Sellers can maintain their own listings and contribute artists to a shared music catalogue.

The project was developed as an individual project for the SoftUni Django Advanced course.

- Live application: [waxlist.onrender.com](https://waxlist.onrender.com)
- REST API: [waxlist.onrender.com/api/](https://waxlist.onrender.com/api/)

## Features

### For visitors and collectors

- Browse active vinyl listings and individual record details without signing in.
- Explore the live homepage: the eight newest active listings, one featured record and a six-record community chart ranked by favourite count.
- Search by title, artist and label; refine results by genre, release year, price and media or sleeve condition.
- Sort by creation date, title, popularity, condition or price.
- Register, sign in, sign out, edit a profile and change a password.
- Save active listings from other sellers to a personal favourites shelf.
- Send inquiries to sellers, view sent inquiries, and edit or withdraw unread inquiries.

### For sellers

- Upgrade a collector account to a seller account without losing collector permissions.
- Create, edit and delete owned listings; mark listings as sold or change their availability.
- Upload record cover images and provide separate media and sleeve grades.
- Create artists and manage artists created by the seller. Artists linked to listings are protected from deletion.
- View incoming inquiries, mark them as read, contact the sender by email and delete inquiries.

Waxlist connects buyers and sellers but does not process payments, shipping or orders. The inquiry system is asynchronous for notification processing, not a real-time chat service.

## Technology

| Layer | Implementation |
| --- | --- |
| Application | Python 3.12 (Docker), Django 6.1.3 as pinned in `requirements.txt` |
| API | Django REST Framework |
| Database | PostgreSQL in deployment; SQLite supported for local development |
| Templates | Django Template Engine, reusable HTML partials, custom CSS |
| Background jobs | Celery worker, embedded Celery Beat, Redis-compatible broker |
| Media | Cloudinary in deployment; local file storage when unconfigured |
| Static files | WhiteNoise and Django `collectstatic` |
| Deployment | Docker, Gunicorn and Render |
| Testing | Django test framework and reusable test helpers |

Install the pinned dependencies in `requirements.txt` rather than independently choosing package versions. Use a Python version compatible with those dependencies.

## Project structure

```text
Waxlist/
├── accounts/       # Extended user model, profiles, authentication, groups
├── api/            # DRF viewsets, serializers and permissions
├── catalog/        # Artists, genres, record labels and data migrations
├── core/           # Homepage, shared mixins, validators and maintenance task
├── inquiries/      # Inquiry views, forms, model, email task and template tag
├── listings/       # Listings, favourites, filtering, grading and template filters
├── waxlist/        # Settings, root URL configuration, Celery app, test settings
├── templates/      # Base template, pages and shared partials
├── static/         # CSS and local editorial photography
├── testutils/      # Reusable test fixture helpers
├── docs/           # Photography credits
├── Dockerfile      # Container build and static collection
├── entrypoint.py   # Migrations, admin setup, Celery and Gunicorn startup
├── manage.py
└── requirements.txt
```

## Database design

Waxlist has six project models:

| Model | Responsibility |
| --- | --- |
| `AppUser` | Extended Django user with unique email, avatar, bio and location |
| `Artist` | Shared artist catalogue, with creator ownership |
| `Genre` | Seeded musical genre reference data |
| `Label` | Seeded record label reference data |
| `Listing` | Vinyl record listing, price, condition, cover and availability |
| `Inquiry` | A message from a collector concerning a listing, with read status |

Relationships:

```mermaid
erDiagram
    APP_USER ||--o{ ARTIST : creates
    APP_USER ||--o{ LISTING : sells
    ARTIST ||--o{ LISTING : appears_on
    LABEL o|--o{ LISTING : releases
    LISTING }o--o{ GENRE : classified_as
    APP_USER }o--o{ LISTING : favourites
    LISTING ||--o{ INQUIRY : receives
    APP_USER ||--o{ INQUIRY : sends
```

Listings protect their associated artist from deletion. Removing a label leaves its associated listings intact with no label assigned. Deleting a listing also deletes its related inquiries. The listing price is protected by a positive-price database constraint, and the status/creation-date index supports common listing queries.

## Authentication and permissions

The application uses Django's extended user model and two groups: `Collector` and `Seller`. The groups and their permissions are initialized after migrations. Newly registered users join the Collector group; upgrading adds the Seller group.

Collectors manage their own inquiries. Sellers can additionally manage their own listings and artists, and process inquiries received on their listings. View-level permission checks, ownership mixins and filtered querysets enforce access independently of the visible frontend controls. Hidden listings are restricted to their owners. Public record discovery displays active listings; sold listings remain accessible through permitted detail and profile routes.

## Run locally

### 1. Clone and install

```powershell
git clone https://github.com/NikolayVasMarinov/Waxlist.git
cd Waxlist
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

On Linux/macOS, create the environment with `python3 -m venv .venv` and activate it with `source .venv/bin/activate`.

### 2. Configure the environment

Copy `.env.example` to `.env` in the project root.

Windows (PowerShell):

```powershell
Copy-Item .env.example .env
```

Linux/macOS:

```bash
cp .env.example .env
```

The default development configuration uses SQLite, local media storage and the console email backend. The example `DATABASE_URL` is commented out; leave it commented out unless you have configured a local PostgreSQL database. The sample secret key is for local development only. Never use it in production.

The essential development settings are:

```dotenv
SECRET_KEY=change_me
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=
# DATABASE_URL=postgres://user:pass@localhost:5432/vinyl
CELERY_BROKER_URL=redis://localhost:6379/0
MAILER_BACKEND=django.core.mail.backends.console.EmailBackend
DEFAULT_FROM_EMAIL=noreply@waxlist.local
CLOUDINARY_URL=
```

No PostgreSQL, Cloudinary account or Redis server is needed to start the development website. Redis and a running Celery worker are required for background notification processing; Beat is required for scheduled cleanup. If the broker is unavailable, an inquiry can still be saved, but its notification will not be queued.

For optional PostgreSQL development, create a database and set `DATABASE_URL` to your own connection URL, for example:

```dotenv
DATABASE_URL=postgresql://waxlist_user:your_password@localhost:5432/waxlist
```

Keep Cloudinary unconfigured to use local file storage, or supply your own `CLOUDINARY_URL` to use Cloudinary. The console email backend prints messages rather than delivering them. Production configuration is described in the deployment section below.

### 3. Apply migrations and start Django

```powershell
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. Migrations initialize the database structure and seed genres and labels. The account app creates groups and assigns permissions after migration. No real administrator credentials are included in this repository.

To access Django admin, optionally create a local administrator:

```powershell
python manage.py createsuperuser
```

Register a collector account, then use **Become a seller** to access seller functionality. Add an artist before creating a listing if the catalogue does not yet contain the artist. To exercise the buyer/seller workflow, register a second account and submit an inquiry or save a favourite from that account.

## Asynchronous processing

Celery uses `waxlist/celery.py` for app initialization and automatic task discovery. Settings are loaded with the `CELERY_` namespace.

| Task | Trigger and purpose |
| --- | --- |
| `inquiries.tasks.send_inquiry_notification` | Queued after an inquiry is successfully committed; loads the inquiry and generates a seller email. Missing inquiries are handled gracefully, and selected mail errors are retried. |
| `core.tasks.cleanup_expired_sessions` | Celery Beat schedules this task every five minutes (UTC). It calls Django's `clearsessions` command to remove expired sessions without deleting valid ones. |

Django publishes tasks to Redis; the worker consumes them. Beat is a scheduler and does not execute the tasks itself. The inquiry creation view handles broker-publishing failures so that an already saved inquiry remains accessible in the seller inbox.

### Local Redis, worker and Beat

If Docker Desktop is available, start Redis locally:

```powershell
docker run -d --name waxlist-redis -p 127.0.0.1:6379:6379 redis:7-alpine
```

For an existing container, run `docker start waxlist-redis`. Confirm the broker with `docker exec waxlist-redis redis-cli ping` (expected: `PONG`).

Use separate activated terminals from the project root:

```powershell
# Terminal 1: Django
python manage.py runserver
```

```powershell
# Terminal 2: Celery worker (solo pool for local Windows development)
python -m celery -A waxlist worker --loglevel=INFO --pool=solo
```

```powershell
# Terminal 3: Celery Beat
python -m celery -A waxlist beat --loglevel=INFO
```

Check for both registered task names and a successful broker connection. Submit a test inquiry from a collector account; the worker should receive the task and print the email if the console backend is in use. The periodic cleanup task should appear in the worker logs when the scheduler publishes it.

## REST API

The API uses DRF routers, serializers, viewsets, pagination, request throttling and custom permissions.

| Endpoint | Methods / access |
| --- | --- |
| `/api/` | GET — browsable API root |
| `/api/listings/` | GET — visible listings; POST — authenticated sellers |
| `/api/listings/{id}/` | GET — visible listing; PUT/PATCH/DELETE — seller who owns it |
| `/api/artists/` and `/api/artists/{id}/` | GET — read-only artist catalogue |
| `/api/genres/` and `/api/genres/{id}/` | GET — read-only genre catalogue |

Listings are created with the authenticated seller as their owner and an active status. The API uses the same visibility queryset as the application, allowing public active/sold listings and an authenticated owner's hidden listings. The browser's DRF session authentication can be used after signing in; unsafe session-authenticated requests require CSRF protection. Image uploads through the API should use multipart form data. The default API page size is ten results; configured throttle limits are 20 requests/minute for anonymous users and 100 requests/minute for authenticated users.

## Tests

Run the complete suite against a local test configuration, never the deployed database:

```powershell
python manage.py test --settings=waxlist.test_settings
```

For quicker repeat runs, use `--keepdb`. Always pass `--settings=waxlist.test_settings`: these settings use in-memory media storage, non-manifest static file storage and eager Celery execution, so tests do not require `collectstatic`, a Redis server or a worker. The test runner uses its local test database and in-memory email outbox. If running PostgreSQL-backed tests, use a development database account with permission to create a test database.

The project includes 66 test methods, covering accounts, catalog, listings, inquiries, API, validation and background tasks. Real broker connectivity and scheduled execution should also be checked separately through the deployed logs.

Check the application configuration and verify that model changes have corresponding migrations:

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
```

## Deployment on Render

The Dockerfile builds the application using Python 3.12, installs pinned dependencies and collects static assets. The entrypoint applies migrations, checks or creates an administrator using environment variables, launches one Celery worker with embedded Beat, then starts Gunicorn. The web service and the Key Value broker run in the same Render region.

Configure the web service with these environment variables (use actual values only in Render's environment settings):

| Variable | Purpose |
| --- | --- |
| `DEBUG` | `False` in deployment |
| `SECRET_KEY` | Strong, unique Django secret |
| `ALLOWED_HOSTS` | Deployed host, e.g. `waxlist.onrender.com` |
| `CSRF_TRUSTED_ORIGINS` | `https://waxlist.onrender.com` |
| `DATABASE_URL` | Production PostgreSQL connection URL |
| `CELERY_BROKER_URL` | Render Key Value internal Redis-compatible URL |
| `CLOUDINARY_URL` | Cloudinary credentials URL for persistent uploaded media |
| `MAILER_BACKEND` | Console backend for demonstration or an explicitly configured mail backend |
| `DEFAULT_FROM_EMAIL` | Sender address |
| `DJANGO_SUPERUSER_USERNAME` | Administrator username for entrypoint |
| `DJANGO_SUPERUSER_EMAIL` | Administrator email for entrypoint |
| `DJANGO_SUPERUSER_PASSWORD` | Secure administrator password for entrypoint |
| `PORT` | Provided by Render; entrypoint binds Gunicorn to this port |

If choosing the SMTP backend, configure `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_USE_TLS` and `SMTP_USE_SSL` as required by the provider. TLS and SSL cannot both be enabled. SMTP connectivity depends on the hosting plan. The console backend does not deliver email to external mailboxes.

After deployment, verify migrations, website startup, Celery broker connection, worker readiness, inquiry notification execution, and the periodic session-cleanup task in Render logs.

### Hosting limitations

The exam deployment uses a cost-saving combined-process approach: Gunicorn, a single Celery worker and embedded Beat run inside the same web service. On a free service, the background processes stop when the web instance sleeps. Scheduled tasks are therefore not guaranteed to execute while the service is asleep. The free broker may also lose queued messages on restart. The worker is not independently supervised by the entrypoint. A larger production installation should use independently supervised worker/scheduler services and a persistent broker. The inquiry itself remains stored in PostgreSQL even if notification publishing fails.

## Homepage and frontend

Waxlist takes visual inspiration from independent record shops and analogue music culture. The application uses a shared base template, a consistent navigation/footer, responsive layouts, reusable form and listing partials, custom error pages, and role-aware controls. Custom Django filters provide price formatting, release age and decade, status and condition classes, condition scores, and avatar initials. A custom inquiry tag provides the unread inbox count.

The homepage uses `HomeView.get_context_data()` to supply `latest_listings` (up to eight), `popular_listings` (up to six, ordered by favourite count and creation date), and `featured_listing` (one active record with a cover, or `None`). The template also accepts the earlier `featured_listings` context name for compatibility. The queryset uses the shared active-listing filter, favourite count aggregation and per-user `Exists` annotation, with related artist, seller, label and genre loading optimized. The latest arrivals reuse the same listing-card partial as the marketplace; the spotlight includes actual grading, cover, price and seller, while the community chart uses real save counts. An empty catalogue is handled without fabricated products or counts.

The frontend uses only HTML and CSS for motion: a rotating record, tonearm animation, genre ticker, sleeve reveals, scrollable live record shelves, photographic crates and artwork enlargement. The site uses reduced-motion fallbacks and manual pause controls for continuous homepage animations. The favourite buttons remain normal CSRF-protected POST forms. No JavaScript or additional frontend framework is required. The artwork viewer uses a CSS fragment target and explicit close links, not a JavaScript modal.

Eleven locally stored, resized WebP photographs from the project author’s supplied Unsplash and Pexels assets provide distinct editorial imagery for the home and account pages. See [photography credits](docs/PHOTOGRAPHY.md) for sources and licensing notes. User-provided listing covers and avatars are separate from these images.

## Security and development notes

The repository excludes `.env`, uploaded local media, virtual environments, generated static files and Celery schedule state from version control. Sensitive values should be supplied through environment variables. Production settings enable secure session and CSRF cookies, HTTPS redirection and related security options when `DEBUG=False`. Django forms, CSRF tokens, ORM querysets, role/ownership checks and validated redirects support application security. Do not expose production credentials, use production data for local tests, or commit a real `.env` file.

The HTML/CSS redesign and this documentation were AI-assisted.
