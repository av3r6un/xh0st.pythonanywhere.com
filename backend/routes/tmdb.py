import asyncio

from flask import Blueprint, current_app, jsonify, request

from backend.errors import JSRError, error_response
from backend.services.tmdb import TMDBService


tmdb = Blueprint('tmdb', __name__)


@tmdb.get('/api/search')
def search_media():
  query = (request.args.get('query') or '').strip()
  page = request.args.get('page', '1')

  try:
    result = asyncio.run(TMDBService.search(current_app.config['APP_CONFIG'], query, page))
    return jsonify(result)
  except JSRError as error:
    return error_response(error)


@tmdb.get('/api/media/<media_type>/<tmdb_id>')
def get_media(media_type: str, tmdb_id: str):
  media_type = media_type.strip()
  tmdb_id = tmdb_id.strip()

  try:
    result = asyncio.run(TMDBService.get_media(current_app.config['APP_CONFIG'], media_type, tmdb_id))
    return jsonify(result)
  except JSRError as error:
    return error_response(error)


@tmdb.get('/api/media/<imdb_id>')
def get_media_by_imdb(imdb_id: str):
  imdb_id = imdb_id.strip()

  try:
    result = asyncio.run(TMDBService.get_media_by_imdb(current_app.config['APP_CONFIG'], imdb_id))
    return jsonify(result)
  except JSRError as error:
    return error_response(error)


@tmdb.get('/api/tv/<tmdb_id>/seasons/<season_number>/episodes/<episode_number>')
def get_episode(tmdb_id: str, season_number: str, episode_number: str):
  tmdb_id = tmdb_id.strip()
  season_number = season_number.strip()
  episode_number = episode_number.strip()

  try:
    result = asyncio.run(
      TMDBService.get_episode(current_app.config['APP_CONFIG'], tmdb_id, season_number, episode_number)
    )
    return jsonify(result)
  except JSRError as error:
    return error_response(error)
