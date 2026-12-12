# Task Tracker: setup, learning, debugging, and testing guide

This guide is for the Flask project in this folder. Work through it in order. You do not need to understand every line before running the app.

## 1. Tools you need

| Tool | Required? | Why |
| --- | --- | --- |
| Python 3.10 or newer | Yes | Runs the application. Python 3.14 was used while creating this copy. |
| PowerShell or another terminal | Yes | Creates the virtual environment and starts the server. |
| A web browser | Yes | Opens the application and its developer tools. |
| VS Code + Microsoft Python extension | Recommended | Makes code navigation and breakpoints easier. Any editor works. |
| Git | Optional | Tracks changes and lets you show your work in an interview. |
| Postman or Insomnia | Optional | Sends HTTP requests. Browser developer tools are enough for this project. |
| SQLite viewer extension | Optional | Lets you inspect `instance/task_tracker.sqlite3`. The app works without one. |

You do **not** need to install a separate database server: Python includes SQLite support. Flask is the only direct package in `requirements.txt`.

To check Python in PowerShell:

```powershell
python --version
```

If `python` is not recognized, install Python from its official installer and enable **Add Python to PATH**. Then reopen PowerShell. On Windows, `py --version` may work even when `python --version` does not; you can use `py` in place of `python` below.

## 2. Set up on another Windows computer

Copy the whole `Backened_Python` folder to that computer. Do not copy `.venv/`; recreate it for that computer. Open PowerShell in the copied folder, then run:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open <http://127.0.0.1:5000> in your browser. Stop the server with **Ctrl+C**. Start it again later with only the last command.

The explicit `.venv\Scripts\python.exe` path avoids PowerShell activation-policy problems. If port 5000 is busy, stop the other process using it or run:

```powershell
.\.venv\Scripts\python.exe -m flask --app app:create_app run --port 5001
```

Then open <http://127.0.0.1:5001>.

The first run creates `instance/task_tracker.sqlite3` (data) and `instance/secret_key` (local session-signing key). Keep `instance/secret_key` private. The `instance/` and `.venv/` folders are excluded by `.gitignore`.

**First manual check:** Register a user, log in, add a task, edit it, mark it done, delete it, and log out. Register a second user to see that accounts have separate lists.

## 3. Basics to learn, in a useful order

1. **Python:** functions, imports, dictionaries, `if` statements, decorators (`@...`), and context managers. Read `app.py` and `tasks.py` while learning these.
2. **HTTP:** a browser sends a request to a URL; the server returns a response and status code. `GET` reads a page. `POST` sends a form. A redirect usually returns `302`, followed by another `GET`.
3. **HTML forms:** `name="title"` becomes `request.form.get("title")` in Python. `method="post"` determines the HTTP method. Templates turn Python values into HTML.
4. **Flask routes:** `@tasks_bp.get("/")` connects `GET /` to `index()`. A blueprint groups related routes.
5. **SQL and SQLite:** a table contains rows. `INSERT`, `SELECT`, `UPDATE`, and `DELETE` implement CRUD. `?` placeholders pass values safely into SQL.
6. **Sessions and authentication:** a password hash verifies a password. After login, a signed cookie carries session data containing the user ID. A signed cookie protects integrity; it is not secret storage.
7. **Authorization:** being logged in does not grant access to every task. Queries include `user_id`, and `get_owned_task()` rejects another user's task.
8. **Tests and debugging:** reproduce a behavior, set a breakpoint, inspect values, step through, then run the automated tests.

### The first file and the first request

`python app.py` executes the bottom of `app.py`. Its `create_app()` function configures Flask, registers the route groups, and initializes the database. Then Flask's development server waits for requests.

For a browser request to `/`:

```text
Browser GET /
  -> app.py: Flask setup and before-request CSRF hook
  -> auth.py: load_logged_in_user()
  -> tasks.py: index() (or login_required redirects to /login)
  -> database.py: get_db()
  -> templates/tasks.html and templates/base.html
  -> Browser displays HTML and loads static/style.css
```

`app.py` is the startup file. On each request, Flask chooses the route function for the requested URL and method.

## 4. Where to put breakpoints in VS Code

Open **the `Backened_Python` folder** in VS Code. Install the Microsoft Python extension. Select the interpreter at `.venv\Scripts\python.exe` using **Python: Select Interpreter** from the Command Palette. A ready-to-use debug configuration is in `.vscode/launch.json`. In **Run and Debug**, choose **Flask: Task Tracker**, then press **F5**. The configuration disables Flask's reloader so each breakpoint is hit in one process.

Click in the left gutter beside a line number to make a red breakpoint dot. Then perform the browser action in the right column:

| Breakpoint | Browser action | What to inspect |
| --- | --- | --- |
| `app.py`, inside `create_app()` | Press F5 | `app.config`, database path, blueprint registration. This runs at startup. |
| `app.py`, inside `check_csrf_token()` | Submit any form | `request.method`, `received`, `expected`. Do not copy real tokens into reports. |
| `auth.py`, first line of `register()` | Submit Register | `request.form`, `username`; step to password hashing and SQL insert. |
| `auth.py`, first line of `login()` | Submit Log in | `user`, whether the hash check passes, and `session["user_id"]` after login. |
| `auth.py`, inside `load_logged_in_user()` | Load any page | `session.get("user_id")` and `g.user`. This runs on every request. |
| `tasks.py`, first line of `create()` | Submit Add task | `title`, `description`, `g.user["id"]`; step to `db.commit()`. |
| `tasks.py`, inside `get_owned_task()` | Open Edit | `task_id`, `g.user["id"]`, and whether SQL finds a row. |
| `tasks.py`, first line of `edit()` or `delete()` | Save or delete | Request method, form values, SQL parameters, and redirect. |
| `database.py`, inside `get_db()` | Any database action | Database filename and `g.db` connection. |

When paused, use **Variables** to inspect local values, **Watch** for expressions such as `g.user['id']`, **F10** to step over, **F11** to step into, and **F5** to continue. Avoid placing a breakpoint on every line at once: start with the route for the action you are testing. Never share a screenshot showing passwords, secret keys, or session tokens.

If a breakpoint does not hit, confirm that VS Code is using this folder and its `.venv` interpreter, that you started the **debug** configuration rather than a separate terminal server, and that the browser is using the same port shown in VS Code.

## 5. How to test the HTTP endpoints

This application uses **HTML form endpoints**, not a JSON REST API. That distinction is useful to say in an interview. You can still test its HTTP routes with a browser, Postman, PowerShell, or Flask's test client. POST requests need both the session cookie and a CSRF token from a page form.

| Action | Method and path | Expected result |
| --- | --- | --- |
| Registration form / submit | `GET /register`, `POST /register` | HTML form / redirect to login |
| Login form / submit | `GET /login`, `POST /login` | HTML form / redirect to tasks |
| List own tasks | `GET /` | HTML list; visitor redirects to login |
| Add task | `POST /tasks` | Redirect to list |
| Edit form / save | `GET /tasks/<id>/edit`, `POST /tasks/<id>/edit` | HTML form / redirect to list |
| Delete task | `POST /tasks/<id>/delete` | Redirect to list |
| Log out | `POST /logout` | Redirect to login |

### Easiest manual method: browser Network tab

1. Start the server and open the site.
2. Press **F12** and select **Network**. Turn on **Preserve log** so redirects remain visible.
3. Submit a form. Filter to **Fetch/XHR** only if needed; these are ordinary document/form requests, so **All** or **Doc** is more useful.
4. Click the `POST` request. In **Headers**, inspect Request URL, Request Method, status, and `Location` on a redirect. In **Payload**, inspect submitted form fields. In **Cookies**, inspect that a `session` cookie is sent. In **Response**, inspect the returned HTML or redirect.
5. Look for the following `GET` after a successful `POST`. The app uses the **POST → redirect → GET** pattern so refreshing the page does not resubmit the form.

Do not paste cookie values or CSRF tokens into an interview slide or public repository.

### Postman or Insomnia

Use one cookie jar for all requests. First send `GET /register` and read the hidden `<input name="csrf_token" ...>` value from its HTML response. Send `POST /register` as **x-www-form-urlencoded** with `username`, `password`, and `csrf_token`. Then send `GET /login` and submit `POST /login` with the current token. After login, get `/` again and use its hidden token for `POST /tasks` with `title` and `description`. For edit, also send `is_done=on` to mark the task done. For delete and logout, send `csrf_token`. If the tool hides redirects, inspect the first `302` response or turn on follow redirects.

For a quick negative check, omit `csrf_token` from `POST /tasks`: the server should return **400**. After logging out, `GET /` should redirect to login. A second user trying to edit the first user's task should get **404**.

### Automated checks

From this folder:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

`tests/test_app.py` uses Flask's test client and a temporary SQLite database. It covers registration, login, all four CRUD operations, logout, CSRF rejection, and task ownership. It does not require a running web server. The tests passed when this project was created.

## 6. Developer tools: what each panel tells you

| Panel | Try this | What you learn |
| --- | --- | --- |
| **Elements** | Inspect the Add task form and hidden CSRF input | Which HTML the Jinja templates generated. |
| **Network** | Submit Add task and inspect `POST /tasks` and the following `GET /` | HTTP method, status, payload, redirect, and timing. |
| **Application/Storage → Cookies** | Inspect the `session` cookie before and after login/logout | How the browser sends session state. The cookie is signed, not encrypted; do not treat its contents as secret. |
| **Application/Storage → Local Storage** | Check whether task data is there | It is stored in SQLite on the server, not local storage. |
| **Console** | Look for JavaScript errors | This app uses very little JavaScript; most behavior is server-side. |
| **Sources** | View loaded CSS and HTML | Useful for browser-side display issues; Python breakpoints belong in VS Code. |

The browser cannot inspect the SQLite database directly. Use a SQLite viewer, or open a Python shell from the project folder and run:

```powershell
.\.venv\Scripts\python.exe -c "import sqlite3; db=sqlite3.connect('instance/task_tracker.sqlite3'); print(db.execute('SELECT id, user_id, title, is_done FROM tasks').fetchall()); db.close()"
```

This prints task rows without exposing password hashes.

## 7. What a senior developer will notice

- **Security boundaries:** Authentication answers “who are you?” Authorization answers “may you access this task?” The `user_id` condition in SQL enforces the second rule. A user-supplied task ID alone is never trusted.
- **Password handling:** `generate_password_hash()` stores a salted hash; `check_password_hash()` verifies it. Plain passwords are not saved.
- **Sessions and CSRF:** Flask signs its session cookie with `SECRET_KEY`. Every POST form carries a CSRF token checked in `app.py`. A signed cookie is not encrypted, so only a user ID and token belong in it.
- **SQL injection and output escaping:** SQL uses parameters (`?`) instead of string building. Jinja escapes task text in HTML by default.
- **Data model:** `tasks.user_id` is a foreign key to `users.id`; `is_done` is constrained to 0 or 1. `database.py` enables foreign-key checks on each connection.
- **Request lifecycle:** Flask creates a request context, loads the user, runs the route, renders or redirects, then closes the database connection.
- **Input validation:** HTML limits improve user experience; the Python routes also validate because clients can bypass the browser form.
- **Test isolation:** Tests use a temporary database, so they do not alter your real tasks. Ownership and CSRF tests check security behavior, not just happy paths.
- **Production differences:** `app.py` currently starts Flask with `debug=True` for local learning. A public deployment needs debug off, HTTPS, `SESSION_COOKIE_SECURE=True`, a production server, and a strong environment `SECRET_KEY`.
- **Next improvements:** Add database migrations instead of relying only on `CREATE TABLE IF NOT EXISTS`; handle duplicate-username races using the database's unique constraint; add rate limiting for repeated login attempts; add pagination when task lists grow; consider a separate JSON API if mobile or other clients need one.

### A short interview explanation

> “`app.py` creates the Flask application and registers the routes. `auth.py` registers users with hashed passwords and loads the logged-in user from the session. `tasks.py` implements CRUD using SQLite queries from `database.py`. Every task lookup includes the logged-in user's ID, so one account cannot edit another account's task. I used form CSRF tokens, parameterized SQL, and tests for the main flow and access rules. This is a server-rendered web app, so its endpoints return HTML or redirects rather than JSON.”

Be ready to demonstrate one request in the Network tab while stepping through its route in VS Code. That shows you understand the full path from browser to database and back.
