# Task Tracker — Flask CRUD project

A small web application where each user can register, log in, manage their own tasks, and log out. It uses Flask for HTTP routes and SQLite for storage.

For computer setup, a learning checklist, VS Code breakpoints, HTTP testing, and browser developer tools, read [SETUP_AND_LEARNING_GUIDE.md](SETUP_AND_LEARNING_GUIDE.md).

## Run it on Windows

Open PowerShell in this folder and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000> in a browser. If PowerShell blocks activation, use `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` and `.\.venv\Scripts\python.exe app.py` instead. Press **Ctrl+C** in the terminal to stop the server.

The SQLite database and a local secret key are created automatically in `instance/` on the first run. This folder is ignored by Git. To start with fresh data, stop the server and delete `instance/task_tracker.sqlite3`.

## What to click first

1. Visit `/`. Because you are not logged in, you are redirected to `/login`.
2. Click **Create an account**, enter a username (3–30 characters) and password (8+ characters).
3. Log in. You will see your personal task list.
4. Add a task, edit its text or mark it done, then delete it.
5. Click **Log out**. The task list is protected again until you log in.

## Which file runs first?

When you type `python app.py`, Python starts at the bottom of **`app.py`**:

```python
if __name__ == "__main__":
    create_app().run(debug=True)
```

`create_app()` creates the Flask application, loads configuration, registers the route groups, and creates the database tables if needed. Then `.run()` starts Flask's local development server.

When your browser asks for `/`, Flask finds the `index()` route in **`tasks.py`**. `login_required` checks whether a user was loaded from the session by **`auth.py`**. If there is no user, Flask redirects to the login page. Otherwise, `index()` reads that user's tasks from SQLite and renders **`templates/tasks.html`**, which extends **`templates/base.html`**. The browser separately requests **`static/style.css`**.

There is no single file that runs for every browser request. `app.py` sets up the application once; Flask then calls the function whose route matches each request.

## File map

| File | Job |
| --- | --- |
| `app.py` | Entry point, configuration, CSRF check, blueprint registration |
| `database.py` | SQLite connection and table creation |
| `auth.py` | Register, log in, log out, load current user |
| `tasks.py` | Task CRUD routes and ownership checks |
| `templates/` | HTML pages shown to the browser |
| `static/style.css` | Page appearance |
| `tests/test_app.py` | Automated checks for key flows |
| `requirements.txt` | Python package dependency |

## How a request moves through the code

Example: clicking **Add task** submits a `POST /tasks` request.

1. The browser sends the title, description, session cookie, and hidden CSRF token.
2. Flask receives the request. `app.py` checks the CSRF token. `auth.py` reads the user ID from the signed session cookie and loads the user.
3. `login_required` in `auth.py` rejects visitors who are not logged in.
4. `create()` in `tasks.py` validates the text and inserts a row with the current user's ID.
5. `database.py` supplies the SQLite connection. `create()` commits the change and redirects to `/`.
6. `index()` in `tasks.py` reads only rows with that user's ID. `tasks.html` displays them.

The four CRUD operations are **Create** (`POST /tasks`), **Read** (`GET /`), **Update** (`GET/POST /tasks/<id>/edit`), and **Delete** (`POST /tasks/<id>/delete`).

## How authentication works

- Registration stores a **password hash**, never the password itself. Werkzeug supplies the hash and verification functions.
- Login checks the submitted password against that hash, then saves only the user ID in Flask's signed session cookie.
- On later requests, `auth.py` loads that user from the database. Protected routes use `login_required`.
- Logout clears the session. It is a POST form so the CSRF check applies.
- Every task query includes `user_id`, and edit/delete return 404 for someone else's task. SQL values use `?` parameters to avoid SQL injection.
- Jinja templates escape task text by default. POST forms use a CSRF token.

For a real public deployment, set a strong `SECRET_KEY` environment variable, serve the app with HTTPS, set `SESSION_COOKIE_SECURE=True`, turn debug mode off, and use a production WSGI server. This project is configured for local learning.

## Test it

After installing dependencies:

```powershell
python -m unittest discover -s tests -v
```

## How to explain it in an interview

> “I built a task tracker in Flask. The app starts in `app.py`, which configures routes and SQLite. Users register with hashed passwords. Logging in stores their user ID in a signed session. The task routes implement create, read, update, and delete, and every database query is scoped to that user so accounts cannot access each other's tasks. I tested the main flow, ownership rules, and CSRF protection.”

Try explaining one request from browser to route to database to HTML in your own words. A good next improvement would be task filtering or pagination; describe how you would add it rather than claiming it already exists.
