# SoleMate — Shoe Store (Django)

Online shoe shop: catalog, search, cart, safe checkout, order receipt and admin panel.
Built with Python, Django, SQLite and Tailwind CSS.

## Run it on your computer (Windows PowerShell)
```powershell
py -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
copy .env.example .env
& ".\.venv\Scripts\python.exe" manage.py migrate
& ".\.venv\Scripts\python.exe" manage.py createsuperuser
& ".\.venv\Scripts\python.exe" manage.py seed_shoes
& ".\.venv\Scripts\python.exe" manage.py runserver
```
- Store: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/

## Tests
```powershell
& ".\.venv\Scripts\python.exe" manage.py test store
```
