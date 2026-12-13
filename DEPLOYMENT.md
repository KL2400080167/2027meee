# Zaarah Journal Deployment

## Storage model

Journal entries, photos, the vision board and savings/expense records are stored
in the signed-in browser with `localStorage`. They are device-specific and
browser-specific. Refreshing or reopening the same browser preserves the data;
clearing browser storage or using a private window removes it. There is no
PostgreSQL, SQLite, Supabase or other application database.

Flask only:

- renders the existing pages;
- protects the pages with server-side sessions;
- verifies the username and password; and
- keeps CSRF protection on the login and logout forms.

The browser JavaScript handles create, edit, delete and search operations.

## Local setup

1. Install Python 3.10 or newer.
2. In the project directory, create and activate a virtual environment.
3. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Set the environment variables in PowerShell:

   ```powershell
   $env:ZAARAH_ENV="development"
   $env:ZAARAH_USERNAME="your-private-username"
   $env:ZAARAH_PASSWORD="your-private-password"
   $env:ZAARAH_SECRET_KEY="a-long-random-local-secret"
   python app.py
   ```

5. Open `http://127.0.0.1:5000/login`.

`ZAARAH_ENV=production` requires `ZAARAH_SECRET_KEY`, `ZAARAH_USERNAME` and
`ZAARAH_PASSWORD`. Missing credentials cause a clear startup error. Never
commit real values. `.env.example` contains placeholders only.

## Vercel

Vercel supports Flask through its Python runtime and the top-level `app` variable
in `app.py`. No database or static frontend configuration is required.

1. Commit and push the project to a GitHub repository.
2. Import the repository into Vercel.
3. Set the project Root Directory to the repository root.
4. Do not select a static-site preset and do not set an output directory.
5. In Project Settings, add these Environment Variables for Production:

   | Variable | Value |
   | --- | --- |
   | `ZAARAH_USERNAME` | Your private username |
   | `ZAARAH_PASSWORD` | Your private password |
   | `ZAARAH_SECRET_KEY` | A fixed, long, random secret |
   | `ZAARAH_ENV` | `production` |

6. Redeploy the project after adding or changing variables.
7. Open `/`, verify redirect to `/login`, then test `/calendar`, `/gallery`,
   `/money`, journal edits and logout.

No `vercel.json` is currently necessary. Vercel automatically detects `app.py`
and Flask when `requirements.txt` contains Flask. Use a Vercel Framework Preset
of Flask/Python if the dashboard asks; do not use a static HTML preset.

A 404 is most likely caused by selecting a static output preset, setting the wrong
root directory, deploying a different repository/branch, or not exposing the
top-level `app` variable. The correct entry point is `app.py`:

```python
app = Flask(__name__)
```

## Netlify

Do not deploy this Flask application as a static Netlify site. Netlify does not
run this Flask WSGI application as-is in a static configuration, and the
currently relevant Netlify server approach is Node.js-oriented. Do not add fake
redirects or JavaScript wrappers that claim to run Flask.

The simplest supported deployment for this project is Vercel or another Python
web host such as PythonAnywhere/Render. If Netlify is mandatory, it can only
host a genuine separately built frontend, while Flask must remain on a
Python-compatible backend. That conversion would require replacing or adapting
all server-rendered Flask templates and adding API/CORS/session configuration;
it is unnecessary for this localStorage design.

## Browser behavior

- Entries are created on each 2027 calendar date.
- Existing entries are edited through the same daily form.
- The entry delete button removes the complete entry after confirmation.
- Photo deletion removes only the photo.
- Gallery search searches dates and journal text.
- Saving and expense forms use LocalStorage and the piggy-bank animation.
- Money and journal data persist across refreshes only in the same browser profile.
- Clearing site data or browser storage deletes LocalStorage data.
- Incognito/private browser data may disappear when the private session closes.
- LocalStorage capacity varies by browser and is unsuitable for large photo libraries.

## Existing JSON file

`zaarah_journal.json` is not loaded by the application and is not a database.
It may remain as an ignored local backup. There is no automatic server-to-browser
migration because browser storage cannot be accessed before a user opens the site.
If existing journal data was saved previously, it must be manually transferred
through the UI or imported by browser-side code added specifically for that data.
