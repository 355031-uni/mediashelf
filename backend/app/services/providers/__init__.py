from flask import current_app

from .musicbrainz import MusicBrainzProvider
from .openlibrary import OpenLibraryProvider
from .tmdb import TmdbProvider

# Per aggiungere un tipo di media basta una riga in questo dizionario
FACTORIES = {
    "movie": lambda c: TmdbProvider(c.get("TMDB_READ_TOKEN")),
    "book": lambda c: OpenLibraryProvider(c["APP_USER_AGENT"]),
    "album": lambda c: MusicBrainzProvider(c["APP_USER_AGENT"]),
}


def get_provider(media_type):
    """Restituisce il provider per un tipo di media, o None se non esiste."""
    factory = FACTORIES.get(media_type)
    return factory(current_app.config) if factory else None