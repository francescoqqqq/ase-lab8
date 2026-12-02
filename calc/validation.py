"""Input hardening shared by every service (each service has its own copy)."""
import json
import math

from flask import jsonify
from flask.json.provider import DefaultJSONProvider

MAX_BODY = 10_000   # bytes: a bigger body gets 413
MAX_TEXT = 1_000    # characters for each string argument


def _reject_constant(name):
    raise ValueError(f"{name} is not allowed")


def _finite_float(text):
    value = float(text)
    if not math.isfinite(value):
        raise ValueError("number out of range")
    return value


class StrictJSON(DefaultJSONProvider):
    def loads(self, s, **kwargs):
        return json.loads(s, parse_constant=_reject_constant,
                          parse_float=_finite_float, **kwargs)


def harden(app):
    app.json = StrictJSON(app)
    app.config["MAX_CONTENT_LENGTH"] = MAX_BODY

    @app.errorhandler(413)
    def too_large(_error):
        body = {"error": "payload_too_large",
                "message": f"The request body is larger than {MAX_BODY} bytes"}
        return jsonify(body), 413


def is_clean_text(value):
    return (isinstance(value, str)
            and len(value) <= MAX_TEXT
            and value.isprintable())


def is_finite_number(value):
    """True for int and finite float; False for inf/nan (bool excluded)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    return not isinstance(value, float) or math.isfinite(value)
