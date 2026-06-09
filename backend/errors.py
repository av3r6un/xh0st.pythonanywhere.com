from __future__ import annotations

from flask import jsonify


class JSRError(Exception):

  def __init__(self, code: str = 'bad_request', message: str = 'Bad request', status: int = 400) -> None:
    self.code = code
    self.message = message
    self.status = status
    super().__init__(message)

  @property
  def json(self) -> dict:
    return dict(error=self.code, message=self.message)


def error_response(error: JSRError):
  return jsonify(error.json), error.status
