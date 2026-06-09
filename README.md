# TMDB Proxy

Small WSGI-friendly TMDB proxy app for PythonAnywhere.

## Setup

1. Create `.env` from `.env.example`
2. Fill `TMDB_TOKEN`
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Run locally:

```bash
python app.py
```

For PythonAnywhere WSGI, use `wsgi.py`.

## Endpoints

- `GET /api/health`
- `GET /api/search?query=dark&page=1`
- `GET /api/media/movie/603`
- `GET /api/media/tv/1399`
- `GET /api/media/tt0133093`
- `GET /api/tv/1399/seasons/1/episodes/1`

## Notes

- Search returns compact items with `tmdb_id`, `poster`, `media_type`, `backdrop`, `year`, and `overview`
- Media and episode endpoints return TMDB detailed payloads as-is
- IMDB lookup resolves through TMDB's official `find/{external_id}` API using `external_source=imdb_id`
- This app does not include accounts or authentication
- TMDB requests are performed with `requests`
- TMDB authentication uses `Authorization: Bearer <API Read Access Token>`
