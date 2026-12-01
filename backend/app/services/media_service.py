import json
from datetime import datetime, timedelta, timezone

from flask import current_app

from ..extensions import db
from ..models import Media
from .providers import get_provider
from .providers.base import ProviderError


class UnsupportedType(Exception):
    pass


def _now():
    # SQLite restituisce datetime "naive": usiamo UTC senza fuso, in modo coerente
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _is_fresh(media):
    if media.fetched_at is None:
        return False
    max_age = timedelta(days=current_app.config["MEDIA_CACHE_DAYS"])
    return _now() - media.fetched_at < max_age


def _cached_to_result(m):
    return {
        "type": m.type,
        "source": m.external_source,
        "external_id": m.external_id,
        "title": m.title,
        "creator": m.creator,
        "year": m.year,
        "cover_url": m.cover_url,
        "description": m.description,
    }


def search(media_type, query):
    """Cerca sul provider. Se è giù, ripiega sugli elementi già in cache.

    Restituisce (risultati, from_cache).
    """
    provider = get_provider(media_type)
    if provider is None:
        raise UnsupportedType(media_type)
    try:
        return [r.public() for r in provider.search(query)], False
    except ProviderError:
        cached = db.session.scalars(
            db.select(Media)
            .where(
                Media.type == media_type,
                Media.external_source == provider.source,
                Media.title.ilike(f"%{query}%"),
            )
            .limit(10)
        ).all()
        if not cached:
            raise
        return [_cached_to_result(m) for m in cached], True


def get_or_fetch(media_type, external_id):
    """Restituisce il Media dalla cache se fresco, altrimenti lo scarica dal provider."""
    provider = get_provider(media_type)
    if provider is None:
        raise UnsupportedType(media_type)
    external_id = str(external_id)

    media = db.session.execute(
        db.select(Media).filter_by(
            external_source=provider.source, external_id=external_id
        )
    ).scalar_one_or_none()

    if media and _is_fresh(media):
        return media

    try:
        data = provider.get_details(external_id)
    except ProviderError:
        if media:  # cache scaduta ma meglio di niente se il provider è giù
            return media
        raise

    if media is None:
        media = Media(external_source=data.source, external_id=data.external_id)
        db.session.add(media)
    media.type = data.type
    media.title = data.title
    media.creator = data.creator
    media.year = data.year
    media.cover_url = data.cover_url
    media.description = data.description
    media.raw_json = json.dumps(data.raw) if data.raw else None
    media.fetched_at = _now()
    db.session.flush()
    return media