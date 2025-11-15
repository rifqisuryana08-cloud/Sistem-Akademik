# akademik

Django project created in this workspace.

Setup (Windows PowerShell):

1. Create virtual environment (already created in this workspace):

   python -m venv .venv

2. Activate the virtual environment:

   .\.venv\Scripts\Activate.ps1

3. Upgrade pip and install dependencies:

   python -m pip install --upgrade pip setuptools wheel
   pip install django

4. Run checks:

   python manage.py check

5. Run development server:

   python manage.py runserver

Run development (recommended helper)
----------------------------------

I included a small helper script `run-dev.ps1` that starts the Django dev server and the PMB FastAPI (uvicorn) in separate PowerShell windows and opens the browser to the app and API docs.

Usage (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1    # activate virtualenv if not already
.\run-dev.ps1
```

What the script does:
- Launches `python manage.py runserver 127.0.0.1:8000` in a new PowerShell window
- Launches `python -m uvicorn pmb.api:app --host 127.0.0.1 --port 8001 --reload` in a new PowerShell window
- Opens your default browser to http://127.0.0.1:8000 and http://127.0.0.1:8001/docs

Static files (production):

When DEBUG=False you should collect static files and serve them via a web server. Example:

```powershell

python manage.py collectstatic
```

Notes:
- The `core` app has been created and added to `INSTALLED_APPS` in `akademik/settings.py`.
- Django version installed: 5.2.7
