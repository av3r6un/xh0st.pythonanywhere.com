from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class Config:
  tmdb_key: str
  tmdb_base_url: str
  host: str
  port: int


def load_config() -> Config:
  _load_dotenv()
  return Config(
    tmdb_key=os.getenv('TMDB_KEY', ''),
    tmdb_base_url=os.getenv('TMDB_BASE_URL', 'https://api.themoviedb.org/3').rstrip('/'),
    host=os.getenv('APP_HOST', '127.0.0.1'),
    port=_parse_port(os.getenv('APP_PORT', '8080')),
  )


def _load_dotenv() -> None:
  env_path = Path('.env')
  if not env_path.exists(): return

  for raw_line in env_path.read_text(encoding='utf-8').splitlines():
    line = raw_line.strip()
    if not line or line.startswith('#') or '=' not in line: continue
    key, value = line.split('=', 1)
    os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def _parse_port(value: str) -> int:
  try:
    return int(value)
  except ValueError as exc:
    raise RuntimeError('APP_PORT must be a valid integer') from exc
