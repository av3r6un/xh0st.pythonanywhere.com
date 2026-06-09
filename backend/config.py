from __future__ import annotations
from dotenv import load_dotenv
import os
from dataclasses import dataclass

@dataclass(slots=True)
class Config:
  tmdb_token: str
  tmdb_base_url: str
  host: str
  port: int


def load_config() -> Config:
  load_dotenv('.env')
  return Config(
    tmdb_token=os.getenv('TMDB_TOKEN', os.getenv('TMDB_KEY', '')).strip(),
    tmdb_base_url=os.getenv('TMDB_BASE_URL', 'https://api.themoviedb.org/3').rstrip('/'),
    host=os.getenv('APP_HOST', '127.0.0.1'),
    port=_parse_port(os.getenv('APP_PORT', '8080')),
  )

def _parse_port(value: str) -> int:
  try:
    return int(value)
  except ValueError as exc:
    raise RuntimeError('APP_PORT must be a valid integer') from exc
