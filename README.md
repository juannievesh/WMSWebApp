WMS Web App (Django)

Warehouse Management System inspired by the structure of ISIS2503-MonitoringApp. Django project with multiple domain apps, REST API, simple Tailwind templates, and EC2-friendly deployment.

Stack
- Python 3.11, Django 4.2, DRF, django-filter, drf-spectacular
- Gunicorn + Whitenoise
- PostgreSQL (prod), SQLite (dev fallback)
- Pytest + pytest-django + factory-boy
- Tailwind via CDN + HTMX

Structure
- `manage.py`, `requirements.txt`, `Procfile`, `.env.example`, `Makefile`
- `scripts/` bootstrap and systemd unit
- `wms_project/` project settings and URLs
- Apps: `accounts/`, `warehouse/`, `inventory/`, `orders/`
- `templates/`, `static/`, `tests/`, `loadtest/`

Quick Start (Local)
1) Create virtualenv and install
   - Windows (CMD):
     - python -m venv .venv
     - .venv\\Scripts\\activate
     - pip install -r requirements.txt
   - Windows (PowerShell):
     - python -m venv .venv
     - .venv\\Scripts\\Activate.ps1
     - pip install -r requirements.txt
   - macOS/Linux:
     - python3 -m venv .venv
     - source .venv/bin/activate
     - pip install -r requirements.txt
2) Configure environment
   - Windows (CMD): copy .env.example .env
   - PowerShell: Copy-Item .env.example .env
   - macOS/Linux: cp .env.example .env
   - Para desarrollo local, deja `DB_NAME` vacío en `.env` para usar SQLite.
3) Migrate and seed
   - make migrate
   - make seed
4) Run
   - make run
Open: http://localhost:8080 and http://localhost:8080/api/docs/

EC2 Deployment
1) SSH into your instance and clone
   - sudo apt-get update -y || sudo yum update -y
   - sudo apt-get install -y git || sudo yum install -y git
   - git clone <your-repo-url> wms && cd wms
   - cp .env.example .env  (Edit creds for Postgres)
2) Bootstrap (idempotent)
   - sudo bash scripts/bootstrap_ec2.sh
3) Healthcheck
   - curl http://<EC2-IP>:8080/healthz  (expect 'ok')
Systemd service name: wms

API
- Base path: /api/v1/
- Resources: warehouses, locations, items, inventory, movements, orders, orderlines
- Filtering: django-filter, pagination enabled
- OpenAPI: /api/schema/, Swagger UI: /api/docs/

Health/Observability
- /healthz: 200 OK if app is running
- /readyz: DB connectivity (SELECT 1), 200 OK or 503 if failing
- Request ID middleware: X-Request-ID

Makefile
- make migrate, make superuser, make collectstatic, make seed, make test
- make start|restart|status (systemd)

Seed Data
- python manage.py seed_demo
- Creates warehouse MAIN, locations (STOCK/PICKING/RECEIVING/SHIPPING), items, inventory
- Creates an OUTBOUND order and reserves stock

Docker (optional)
- cd docker && docker compose up --build

Notes
- Default port: 8080 (configurable via PORT)
- For production, use Postgres (RDS) and configure ALB/ASG. CSRF trusted origins set via env.
- Media storage is not configured; plan to use S3.
 - Dev: si ves un error de conexión a Postgres al migrar, borra o vacía `DB_NAME` en `.env` para forzar SQLite.

Windows notes
- psycopg drivers are set conditionally: Windows installs psycopg (v3) binary, Linux/macOS install psycopg2-binary. Django 4.2 works with either.
- If execution policy blocks Activate.ps1 in PowerShell, run: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
