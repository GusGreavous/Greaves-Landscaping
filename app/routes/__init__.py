"""Route blueprints: one module per section of the site map."""
from flask import current_app


def get_repo():
    """Shortcut used by every blueprint to reach the data layer."""
    return current_app.extensions["repo"]
