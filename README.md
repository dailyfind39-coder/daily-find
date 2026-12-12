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

### Vercel (GitHub)

Vercel detects this Django project from `manage.py`; `pyproject.toml` selects the WSGI entrypoint. Vercel runs `collectstatic` and serves static files through its CDN, so no custom API wrapper or static-file routing is needed. See the [Vercel Django deployment guide](https://vercel.com/docs/frameworks/full-stack/django).

1. In Vercel, import the GitHub repository `dailyfind39-coder/daily-find`, keep the repository root as the project root, and use `main` as the production branch. Vercel then deploys pushes to `main` and creates preview deployments for pull requests.
2. Add a PostgreSQL database integration, such as Neon, and make sure `DATABASE_URL` is available to the project. Use a separate database/branch for Preview deployments; production requires PostgreSQL with SSL.
3. Connect the Neon database and Vercel Blob store to the project from Vercel's Storage dashboard. The Neon integration supplies `DATABASE_URL`; the Blob connection supplies `BLOB_STORE_ID` and `BLOB_READ_WRITE_TOKEN`. Configure these additional Vercel environment variables for Production, and matching `DJANGO_SECRET_KEY`/`DJANGO_DEBUG` values for Preview if preview deployments are enabled:
   - `DJANGO_SECRET_KEY`: a unique, high-entropy secret.
   - `DJANGO_DEBUG=False`.
   - `DJANGO_ALLOWED_HOSTS`: any custom domain hostnames. The deployment's `VERCEL_URL` is added automatically.
   - `DJANGO_CSRF_TRUSTED_ORIGINS`: HTTPS origins for custom domains. The deployment's `https://VERCEL_URL` origin is added automatically.
   Vercel Blob is configured as public storage because site branding images are served to all visitors. Its Hobby allowance is limited; monitor Vercel usage and keep uploads within the included quota. Use a separate Neon branch for Preview so preview deployments do not share production data.
4. Leave Vercel's Build Command at its default so it runs the `pyproject.toml` build hook. Vercel runs `build.py` after installing dependencies; it applies database migrations only for Production deployments. Preview deployments skip migrations, so use a separately migrated preview database if you enable previews. Keep schema migrations backward-compatible with the currently running deployment.
5. After the first deployment, create an admin account by running `python manage.py createsuperuser` with the production environment variables and database connection in a secure, trusted environment. Do not store admin credentials in Git.
6. Test the deployment's `/healthz/`, homepage, `/admin/`, and uploaded-logo behavior. Add any custom domain in Vercel and set its hostname in `DJANGO_ALLOWED_HOSTS` and its HTTPS origin in `DJANGO_CSRF_TRUSTED_ORIGINS`.

The app uses Django security middleware, HTTPS redirects and secure session/CSRF cookies in production, environment-based secrets, PostgreSQL with SSL required by default, and WhiteNoise for static files. Mount persistent storage at `/app/media` (or the equivalent on your host) for user uploads and configure the host to serve media from that volume; WhiteNoise serves static files, not user uploads. The reverse proxy in front of Gunicorn must set and sanitize `X-Forwarded-Proto` for Django's trusted proxy setting to work correctly.

After adding your domain in the hosting dashboard, copy the exact DNS records it provides into your registrar's DNS settings, wait for DNS propagation, enable the host's TLS certificate, and set both the bare and `www` hostnames in `DJANGO_ALLOWED_HOSTS` and `DJANGO_CSRF_TRUSTED_ORIGINS` if both will be used. Do not guess DNS records or expose `/admin/` credentials. Never set `DJANGO_DEBUG=True` in production.

The `/healthz/` route returns a plain-text `ok` response and can be used for a host health check. `check --deploy` validates Django's production security settings; it does not verify DNS, database availability, media-volume mounts, or a provider's TLS setup.
