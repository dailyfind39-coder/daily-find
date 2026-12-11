# Daily Find

Daily Find is a Django website with the existing responsive design, a shared database for homepage videos and channel statistics, and a login-protected Django Admin for editors.

## Local development (Windows)

1. Install Python 3.12.
2. Create and activate a virtual environment:

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Install dependencies and create your local environment file:

   ```powershell
   pip install -r requirements.txt
   Copy-Item .env.example .env
   ```

4. Generate a secret with `python -c "import secrets; print(secrets.token_urlsafe(50))"` and put it in `.env` as `DJANGO_SECRET_KEY`. Then initialize the database and create an admin login:

   ```powershell
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py runserver
   ```

5. Open <http://127.0.0.1:8000/>. Manage featured video, the three homepage video cards, channel statistics, and site branding at <http://127.0.0.1:8000/admin/>.

The database is seeded with the current featured video and homepage video-card content. New video thumbnails are generated from the YouTube video link.

## Production

Deploy to a Django-capable host that provides PostgreSQL, HTTPS termination, and persistent storage for media uploads. A domain is purchased separately from a domain registrar and connected to the host after it assigns the app a public address. Configure these variables in the host's secret/settings panel:

- `DJANGO_SECRET_KEY`: a unique, high-entropy secret; never reuse the example value.
- `DJANGO_DEBUG=False`
- `DJANGO_ALLOWED_HOSTS`: comma-separated production hostnames, without schemes, e.g. `dailyfind.example.com,www.dailyfind.example.com`.
- `DJANGO_CSRF_TRUSTED_ORIGINS`: comma-separated HTTPS origins, including every public hostname, e.g. `https://dailyfind.example.com,https://www.dailyfind.example.com`.
- `DATABASE_URL`: PostgreSQL connection URL supplied by the host. Production requires PostgreSQL; SSL is required by default.
- `DJANGO_DATABASE_SSL_REQUIRE`: optional `true`/`false` override for PostgreSQL SSL. Keep the default unless the host's private database connection does not support SSL; only disable it for a trusted private service network.
- `PORT`: supplied by the host/container runtime.

### Railway

1. Create a Railway project and deploy this folder/repository as a service. Railway should build with the included `Dockerfile`; it collects static files into the image and starts Gunicorn on Railway's `PORT`.
2. Add a PostgreSQL service. Set the web service's `DATABASE_URL` to a Railway variable reference to that PostgreSQL service's `DATABASE_URL` (select the reference from Railway's variable picker). Keep the database and app in the same project/private network.
3. Set `DJANGO_DEBUG=False`, generate and set a unique `DJANGO_SECRET_KEY`, and set `DJANGO_ALLOWED_HOSTS` to the Railway-provided hostname initially. Set `DJANGO_CSRF_TRUSTED_ORIGINS` to the matching `https://` origin.
4. Configure the web service's pre-deploy command as `python manage.py migrate --noinput`. The database must be available to this command. Do not use the Procfile release command with the Docker deployment; the image already runs `collectstatic` during its build.
5. Add a Railway volume mounted at `/app/media` before relying on uploaded logos. This persists user uploads across deployments.
6. Generate a Railway public domain and test the site and `/healthz/`. Add your purchased domain in the service's custom-domain settings, then copy the exact DNS records Railway shows into your registrar. After Railway enables HTTPS, update `DJANGO_ALLOWED_HOSTS` and `DJANGO_CSRF_TRUSTED_ORIGINS` to include the custom hostname(s), redeploy, and test again.
7. Create the first admin user using a one-off command or shell that runs inside the deployed service: `python manage.py createsuperuser`.

The project uses Django security middleware, secure session/CSRF cookies and HTTPS redirect in production, environment-based secrets, PostgreSQL, and WhiteNoise for collected static files. Mount persistent storage at `/app/media`; configure the host's web server to serve `/media/` from that directory. WhiteNoise serves static files, not user uploads. The reverse proxy in front of Gunicorn must set and sanitize `X-Forwarded-Proto` for the configured HTTPS proxy header to be trusted.

The project uses Django security middleware, secure session/CSRF cookies and HTTPS redirect in production, environment-based secrets, SSL PostgreSQL, and WhiteNoise for collected static files. Mount persistent storage at `/app/media` (or configure the equivalent persistent media volume on your host) and configure the host's web server to serve `/media/` from that directory; WhiteNoise serves static files, not user uploads. The reverse proxy in front of Gunicorn must set and sanitize `X-Forwarded-Proto` for the configured HTTPS proxy header to be trusted.

After adding your domain in the hosting dashboard, copy the exact DNS records it provides into your registrar's DNS settings, wait for DNS propagation, enable the host's TLS certificate, and set both the bare and `www` hostnames in `DJANGO_ALLOWED_HOSTS` and `DJANGO_CSRF_TRUSTED_ORIGINS` if both will be used. Do not guess DNS records or expose `/admin/` credentials. Never set `DJANGO_DEBUG=True` in production.

The `/healthz/` route returns a plain-text `ok` response and can be used for a host health check. `check --deploy` validates Django's production security settings; it does not verify DNS, database availability, media-volume mounts, or a provider's TLS setup.
