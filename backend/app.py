from flask import Flask

from .config import load_config
from .routes import setup_routes


def create_app() -> Flask:
  app = Flask(__name__)
  app.config['APP_CONFIG'] = load_config()
  setup_routes(app)
  return app
