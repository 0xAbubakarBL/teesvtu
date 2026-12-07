# Cynox VTU

Cynox VTU is a Django web application for Nigerian virtual top-up and bill-payment services. Customers can create accounts, manage a wallet, review transactions, and purchase airtime, mobile data, internet subscriptions, cable TV, and electricity. The application uses Paystack for wallet funding and CPS.ng for VTU and biller services; the Django apps are `users` (accounts and profiles) and `app` (wallet, purchases, and transaction history).

## Project layout

```text
main/
├── app/                 # Wallet, VTU services, payment views, and templates
├── users/               # Authentication, profiles, and account email flows
├── main/                # Django settings, URLs, ASGI/WSGI, and Celery config
├── static/              # Source static assets
├── media/               # User-uploaded and default media
├── manage.py
├── functions.py         # Imports/updates provider service catalog data
├── requirements.txt
└── .env                 # Local secrets and configuration (do not commit)
```

## Local setup

Use the `main` directory as the working directory. Install a Python version supported by the pinned Django release.

```bash
cd main
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
cp .env.example .env               # Windows PowerShell: Copy-Item .env.example .env
```

Edit `.env` before running the application:

- Set `DJANGO_SECRET_KEY` to a new random value. Do not reuse the example value.
- Set `CPS_API_KEY` and `PAYSTACK_SECRET_KEY` to credentials for the correct provider environment. Use test credentials during development; do not put live credentials in source control.
- For local development, keep `DJANGO_DEBUG=True` and `DB_ENGINE=django.db.backends.sqlite3`.
- The `.env` file is loaded by Django from this directory and is excluded by `.gitignore`.

Initialize the database and create an administrator:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The site is available at `http://127.0.0.1:8000/`. Email is printed to the console in local development by default. To populate or refresh service catalogs from CPS.ng, configure `CPS_API_KEY`, then run:

```bash
python functions.py
```

This command makes requests to the configured provider and updates the local catalog; it is not required just to start Django. Run it only when the provider API is available.

## Configuration reference

See [`main/.env.example`](main/.env.example) for the full template. In production, set environment variables through the hosting platform's secret manager rather than uploading `.env`.

| Variable | Purpose |
| --- | --- |
| `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS` | Django core and host/security configuration |
| `CPS_API_KEY`, `CPS_API_BASE_URL` | CPS.ng API authentication and endpoint |
| `PAYSTACK_SECRET_KEY`, `PAYSTACK_API_BASE_URL` | Paystack authentication and endpoint |
| `DB_ENGINE`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | Database connection; configure PostgreSQL for production |
| `EMAIL_*`, `DEFAULT_FROM_EMAIL` | SMTP email delivery; configure a verified sender for production |
| `REDIS_URL` or `CELERY_BROKER_URL` | Redis/Celery connection |
| `DJANGO_SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, `SECURE_HSTS_*` | HTTPS-only browser and transport protections |

For PostgreSQL, set `DB_ENGINE=django.db.backends.postgresql` and provide the database connection values. The PostgreSQL driver is included in `requirements.txt`. Keep SQLite for local development only.

## Checks and static files

Before deploying, run Django's checks with production-like environment values:

```bash
python manage.py check
python manage.py check --deploy
python manage.py collectstatic --noinput
```

Serve the application with a production WSGI/ASGI server behind a correctly configured HTTPS reverse proxy; do not use `runserver` in production.

## Production launch blockers and checklist

**Do not accept real payments yet.** The current `payment_success` view credits a wallet based on an amount in the callback URL and does not verify the transaction with Paystack or bind the callback to a pending payment. Replace this with server-side transaction verification (or a signed webhook), verify amount, currency, status, and ownership, and make processing idempotent before launch. The current withdrawal path also simulates success in debug mode and does not implement a production payout workflow.

Before going live:

1. **Rotate credentials.** A Paystack test secret and a CPS API credential were embedded in source files. Revoke/rotate them with the providers; never use those values again. Put only new keys in the host's secret manager.
2. **Finish and test payment flows.** Verify deposits with Paystack, process webhook retries idempotently, reconcile provider status, and implement or disable withdrawals until real payout handling and fraud controls are ready.
3. **Use production infrastructure.** Configure PostgreSQL, Redis if Celery tasks are required, durable media storage, HTTPS, a production app server, and a static-file/CDN strategy. Back up the database and uploaded media and test restoration.
4. **Harden deployment configuration.** Set `DJANGO_DEBUG=False`, exact production hosts and CSRF origins, HTTPS/cookie settings, HSTS only after HTTPS is confirmed, SMTP credentials, and provider live keys. Keep `.env`, databases, and uploads out of version control.
5. **Validate operations and compliance.** Run migrations and `check --deploy`, test registration/password-reset and all transaction failure paths, add monitoring/alerting and audit logs, review dependency vulnerabilities, and confirm applicable payment-provider, privacy, and financial regulations.
