from backend.app import create_app


app = create_app()


if __name__ == '__main__':
  app.run(host=app.config['APP_CONFIG'].host, port=app.config['APP_CONFIG'].port, debug=True)
