from flask import Flask

from .health import health
from .tmdb import tmdb


def setup_routes(app: Flask) -> None:
  app.register_blueprint(health)
  app.register_blueprint(tmdb)
