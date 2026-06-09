from __future__ import annotations

from aiohttp import ClientError, ClientSession, ContentTypeError

from backend.config import Config
from backend.errors import JSRError


class TMDBService:
  allowed_media_types = {'movie', 'tv'}
  image_base_url = 'https://image.tmdb.org/t/p/w1280'

  @classmethod
  async def search(cls, config: Config, query: str, page: str) -> dict:
    if not config.tmdb_token:
      raise JSRError(message='TMDB bearer token is not configured', status=500)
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
    if not config.tmdb_token:
      raise JSRError(message='TMDB bearer token is not configured', status=500)
    if media_type not in cls.allowed_media_types:
      raise JSRError(message='media_type must be movie or tv')

    media_uid = cls._parse_positive_int(tmdb_id, field='tmdb_id')
    return await cls._request(config, f'/{media_type}/{media_uid}')

  @classmethod
  async def get_media_by_imdb(cls, config: Config, imdb_id: str) -> dict:
    if not config.tmdb_token:
      raise JSRError(message='TMDB bearer token is not configured', status=500)
    if not imdb_id:
      raise JSRError(message='imdb_id is required')

    payload = await cls._request(
      config,
      f'/find/{imdb_id}',
      params=dict(external_source='imdb_id'),
    )

    movie_results = payload.get('movie_results') or []
    if movie_results:
      tmdb_id = movie_results[0].get('id')
      if not tmdb_id: raise JSRError('not_found', message=f'IMDB ID [{imdb_id}] did not return a TMDB movie id', status=404)
      details = await cls.get_media(config, 'movie', str(tmdb_id))
      return dict(media_type='movie', tmdb_id=tmdb_id, data=details)

    tv_results = payload.get('tv_results') or []
    if tv_results:
      tmdb_id = tv_results[0].get('id')
      if not tmdb_id: raise JSRError('not_found', message=f'IMDB ID [{imdb_id}] did not return a TMDB tv id', status=404)
      details = await cls.get_media(config, 'tv', str(tmdb_id))
      return dict(media_type='tv', tmdb_id=tmdb_id, data=details)

    season_results = payload.get('tv_season_results') or []
    if season_results:
      season = season_results[0]
      return dict(
        media_type='tv_season',
        tmdb_id=season.get('id'),
        data=season,
      )

    episode_results = payload.get('tv_episode_results') or []
    if episode_results:
      episode = episode_results[0]
      show_id = episode.get('show_id')
      season_number = episode.get('season_number')
      episode_number = episode.get('episode_number')
      if show_id and season_number and episode_number:
        details = await cls.get_episode(config, str(show_id), str(season_number), str(episode_number))
        return dict(media_type='tv_episode', tmdb_id=episode.get('id'), data=details)
      return dict(media_type='tv_episode', tmdb_id=episode.get('id'), data=episode)

    raise JSRError('not_found', message=f'Media not found for IMDB ID [{imdb_id}]', status=404)

  @classmethod
  async def get_episode(cls, config: Config, tmdb_id: str, season_number: str, episode_number: str) -> dict:
    if not config.tmdb_token:
      raise JSRError(message='TMDB bearer token is not configured', status=500)

    media_uid = cls._parse_positive_int(tmdb_id, field='tmdb_id')
    season = cls._parse_positive_int(season_number, field='season_number')
    episode = cls._parse_positive_int(episode_number, field='episode_number')
    return await cls._request(config, f'/tv/{media_uid}/season/{season}/episode/{episode}')

  @classmethod
  async def _request(cls, config: Config, path: str, params: dict | None = None) -> dict:
    request_params = dict(params or {})
    headers = dict(
      Authorization=f'Bearer {config.tmdb_token}',
      Accept='application/json',
      **{'User-Agent': 'xh0st-tmdb-proxy/1.0'},
    )

    timeout = 20
    try:
      async with ClientSession() as session:
        async with session.get(
          f'{config.tmdb_base_url}{path}',
          params=request_params,
          headers=headers,
          timeout=timeout,
        ) as resp:
          try:
            payload = await resp.json()
          except ContentTypeError:
            text = await resp.text()
            payload = dict(message=text[:500] or 'TMDB returned a non-JSON response')

          if resp.status >= 400:
            message = payload.get('status_message') or payload.get('message') or 'TMDB request failed'
            status = 404 if resp.status == 404 else 502
            code = 'not_found' if resp.status == 404 else 'tmdb_error'
            raise JSRError(code, message=message, status=status)
          return payload
    except JSRError:
      raise
    except ClientError as exc:
      raise JSRError(
        'tmdb_unavailable',
        message=f'Unable to reach TMDB: {exc.__class__.__name__}: {exc}',
        status=502,
      ) from exc
    except TimeoutError as exc:
      raise JSRError('tmdb_timeout', message='TMDB request timed out', status=504) from exc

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
