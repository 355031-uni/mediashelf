from flask import current_app

from .tmdb import TmdbProvider


def get_provider(media_type):
    """Restituisce il provider per un tipo di media, o None se non esiste."""
    if media_type == "movie":
        return TmdbProvider(current_app.config.get("TMDB_READ_TOKEN"))
    return None  # album e libri arriveranno nella fase 5