from __future__ import annotations

from aiohttp import ClientError, ClientSession

from backend.config import Config
from backend.errors import JSRError


class TMDBService:
  allowed_media_types = {'movie', 'tv'}
  image_base_url = 'https://image.tmdb.org/t/p/w780'

  @classmethod
  async def search(cls, config: Config, query: str, page: str) -> dict:
    if not config.tmdb_key:
      raise JSRError(message='TMDB_KEY is not configured', status=500)
    if not query:
      raise JSRError(message='query is required')

    page_number = cls._parse_positive_int(page, field='page')
    payload = await cls._request(
      config,
      '/search/multi',
      params=dict(query=query, page=page_number, include_adult='false'),
    )

    items = []
    for item in payload.get('results', []):
      media_type = item.get('media_type')
      if media_type not in cls.allowed_media_types: continue
      items.append(cls._search_item_json(item))

    return dict(
      page=payload.get('page', page_number),
      total_pages=payload.get('total_pages', 0),
      total_results=payload.get('total_results', len(items)),
      results=items,
    )

  @classmethod
  async def get_media(cls, config: Config, media_type: str, tmdb_id: str) -> dict:
    if not config.tmdb_key:
      raise JSRError(message='TMDB_KEY is not configured', status=500)
    if media_type not in cls.allowed_media_types:
      raise JSRError(message='media_type must be movie or tv')

    media_uid = cls._parse_positive_int(tmdb_id, field='tmdb_id')
    return await cls._request(config, f'/{media_type}/{media_uid}')

  @classmethod
  async def get_episode(cls, config: Config, tmdb_id: str, season_number: str, episode_number: str) -> dict:
    if not config.tmdb_key:
      raise JSRError(message='TMDB_KEY is not configured', status=500)

    media_uid = cls._parse_positive_int(tmdb_id, field='tmdb_id')
    season = cls._parse_positive_int(season_number, field='season_number')
    episode = cls._parse_positive_int(episode_number, field='episode_number')
    return await cls._request(config, f'/tv/{media_uid}/season/{season}/episode/{episode}')

  @classmethod
  async def _request(cls, config: Config, path: str, params: dict | None = None) -> dict:
    request_params = dict(params or {})
    request_params['api_key'] = config.tmdb_key

    timeout = 20
    try:
      async with ClientSession() as session:
        async with session.get(f'{config.tmdb_base_url}{path}', params=request_params, timeout=timeout) as resp:
          payload = await resp.json()
          if resp.status >= 400:
            message = payload.get('status_message') or payload.get('message') or 'TMDB request failed'
            status = 404 if resp.status == 404 else 502
            code = 'not_found' if resp.status == 404 else 'tmdb_error'
            raise JSRError(code, message=message, status=status)
          return payload
    except JSRError:
      raise
    except ClientError as exc:
      raise JSRError('tmdb_unavailable', message='Unable to reach TMDB', status=502) from exc

  @staticmethod
  def _parse_positive_int(value: str, field: str) -> int:
    try:
      parsed = int(value)
    except ValueError as exc:
      raise JSRError(message=f'{field} must be a valid integer') from exc

    if parsed <= 0:
      raise JSRError(message=f'{field} must be greater than 0')
    return parsed

  @staticmethod
  def _search_item_json(item: dict) -> dict:
    release_date = item.get('release_date') or item.get('first_air_date') or ''
    year = release_date[:4] or None
    return dict(
      tmdb_id=item.get('id'),
      poster=TMDBService._image_url(item.get('poster_path')),
      media_type=item.get('media_type'),
      backdrop=TMDBService._image_url(item.get('backdrop_path')),
      year=year,
      overview=item.get('overview') or '',
    )

  @classmethod
  def _image_url(cls, path: str | None) -> str | None:
    if not path: return None
    return f'{cls.image_base_url}{path}'
