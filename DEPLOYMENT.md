# PythonAnywhere Deployment

This project is now WSGI-friendly and can be deployed directly as a normal PythonAnywhere web app.

## 1. Upload the project

Put the project in your home directory, for example:

```bash
/home/yourusername/xh0st.pythonanywhere.com
```

Required files:

- `app.py`
- `wsgi.py`
- `requirements.txt`
- `backend/`
- `.env`

## 2. Create `.env`

In the project root create `.env`:

```env
TMDB_TOKEN=your_real_tmdb_read_access_token
TMDB_BASE_URL=https://api.themoviedb.org/3
APP_HOST=127.0.0.1
APP_PORT=8080
```

For PythonAnywhere web deployment, `APP_HOST` and `APP_PORT` are mostly used only for local manual testing.

## 3. Create virtualenv and install dependencies

Open a Bash console on PythonAnywhere and run:

```bash
cd /home/yourusername/xh0st.pythonanywhere.com
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

If `python3.13` is not available in your account, use the newest version PythonAnywhere offers, for example `python3.12`.

## 4. Test locally in console

Run:

```bash
cd /home/yourusername/xh0st.pythonanywhere.com
source .venv/bin/activate
python app.py
```

Then in the same console or another one:

```bash
curl http://127.0.0.1:8080/api/health
curl "http://127.0.0.1:8080/api/search?query=dark"
```

Stop the dev server with `Ctrl+C`.

## 5. Create the web app

In PythonAnywhere:

1. Open the `Web` tab.
2. Click `Add a new web app`.
3. Choose your domain.
4. Choose `Manual configuration`.
5. Select the same Python version you used for the virtualenv.

## 6. Configure the virtualenv

In the `Web` tab set the virtualenv path to:

```bash
/home/yourusername/xh0st.pythonanywhere.com/.venv
```

## 7. Configure the WSGI file

Open the generated PythonAnywhere WSGI configuration file and replace its contents with:

```python
import sys
from pathlib import Path

project_home = Path('/home/yourusername/xh0st.pythonanywhere.com')
if str(project_home) not in sys.path:
  sys.path.insert(0, str(project_home))

from wsgi import application
```

Replace `yourusername` with your real PythonAnywhere username.

## 8. Reload the web app

Back in the `Web` tab, click `Reload`.

After reload, your app should be available at:

```text
https://yourusername.pythonanywhere.com/api/health
```

## 9. Verify endpoints

Test:

- `/api/health`
- `/api/search?query=dark`
- `/api/media/movie/603`
- `/api/media/tv/1399`
- `/api/media/tt0133093`
- `/api/tv/1399/seasons/1/episodes/1`

## 10. When you change code

After editing or uploading changes:

1. Save the files
2. Reload the web app in the `Web` tab

You do not need an always-on task for this WSGI version.

## 11. Troubleshooting

If the app does not start, check:

- Web app `Error log`
- Web app `Server log`
- `.env` exists in the project root
- `TMDB_TOKEN` is valid
- the virtualenv path is correct
- dependencies were installed into that virtualenv

## 12. Important note about architecture

This app is served through WSGI, which is what PythonAnywhere expects.

TMDB requests still use `aiohttp` internally, but the public web app itself now runs as a standard WSGI app.
