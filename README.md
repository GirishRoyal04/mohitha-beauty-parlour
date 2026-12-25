# Mohitha Beauty Parlour

A Flask website for salon services, courses, and appointment booking. It uses SQLite locally and creates starter salon data automatically the first time it runs.

## Run in VS Code

1. Install Python 3.10+ and the **Python** extension in VS Code.
2. Open this repository folder in VS Code.
3. Open **View → Command Palette**, run **Python: Create Environment**, choose **Venv**, then select `requirements.txt` to install dependencies. Alternatively, use the terminal commands below.
4. Open **Run and Debug** and choose **Run Mohitha Beauty Parlour**, or run the `Run app` task from **Terminal → Run Task**.
5. Open <http://127.0.0.1:5000>.

The app and tests use the Python interpreter selected in VS Code. If you create the environment from a terminal instead:

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m flask --app app run --debug
```

## Starter data and local files

On the first run, the app creates `instance/app.db` and seeds example services, courses, one stylist, and opening hours. The database and uploaded images stay on your machine in the ignored `instance/` folder. Edit `seed.py` to customize the initial example data; changes there only apply to a new/empty database. Back up `instance/` to keep bookings and uploads.

To start over with a fresh local database, stop the app and remove only `instance/app.db`; the next run will seed it again. This deletes local bookings. Do not do this if you need to keep them.

Copy `.env.example` to `.env` for local configuration. Local development works with defaults, but setting `SECRET_KEY` is recommended. `ADMIN_EMAIL` and `ADMIN_PASSWORD` create a starter admin account when the initial seed runs; the current website does not yet include an admin dashboard.

## Checks

Run the app tests with:

```bash
python -m pytest -q
```

The test suite uses a temporary database and does not change your local salon data.

## Deployment

Set `PRODUCTION=1` and a strong `SECRET_KEY` in the deployment environment. SQLite and uploaded files need persistent storage on the hosting provider; the free Render plan configured in `render.yaml` may not preserve local files across restarts/deployments.