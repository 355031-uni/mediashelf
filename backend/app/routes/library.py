from ..services import media_service
from ..services.providers.base import ProviderError, ProviderNotFound

from flask import Blueprint, abort, jsonify, request

from ..auth import get_current_user, require_login
from ..extensions import db
from ..models import LibraryEntry, Media, Tag
from ..serializers import entry_to_dict

bp = Blueprint("library", __name__)
bp.before_request(require_login)

MEDIA_TYPES = {"movie", "album", "book"}
STATUSES = {"planned", "in_progress", "done"}
EDITABLE_MEDIA_FIELDS = ("title", "creator", "year", "cover_url", "description")


def check_fields(data):
    """Restituisce un messaggio d'errore, oppure None se i dati sono validi."""
    if "status" in data and data["status"] not in STATUSES:
        return "status non valido"
    if "rating" in data:
        r = data["rating"]
        if r is not None and (
            not isinstance(r, int) or isinstance(r, bool) or not 1 <= r <= 10
        ):
            return "rating deve essere un intero tra 1 e 10"
    if "title" in data and not str(data["title"] or "").strip():
        return "title obbligatorio"
    return None


def get_own_entry_or_404(entry_id):
    entry = db.session.get(LibraryEntry, entry_id)
    if entry is None or entry.user_id != get_current_user().id:
        abort(404)
    return entry


@bp.get("/library")
def list_entries():
    user = get_current_user()
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 20, type=int), 100)

    query = (
        db.select(LibraryEntry)
        .join(Media)
        .where(LibraryEntry.user_id == user.id)
    )
    if media_type := request.args.get("type"):
        query = query.where(Media.type == media_type)
    if status := request.args.get("status"):
        query = query.where(LibraryEntry.status == status)
    if q := request.args.get("q"):
        query = query.where(Media.title.ilike(f"%{q}%"))
    if tag := request.args.get("tag"):
        query = query.where(LibraryEntry.tags.any(Tag.name == tag.strip().lower()))
    query = query.order_by(LibraryEntry.added_at.desc())

    result = db.paginate(query, page=page, per_page=per_page, error_out=False)
    return jsonify(
        items=[entry_to_dict(e) for e in result.items],
        page=result.page,
        pages=result.pages,
        total=result.total,
    )

@bp.post("/library")
def create_entry():
    user = get_current_user()
    data = request.get_json(silent=True) or {}

    if data.get("type") not in MEDIA_TYPES:
        return jsonify(error="type deve essere movie, album o book"), 400
    if error := check_fields(data):
        return jsonify(error=error), 400

    if data.get("external_id"):
        # Elemento trovato con la ricerca: metadati dal provider (o dalla cache)
        try:
            media = media_service.get_or_fetch(data["type"], data["external_id"])
        except media_service.UnsupportedType:
            return jsonify(error="Ricerca non disponibile per questo tipo"), 400
        except ProviderNotFound:  # va prima di ProviderError, di cui è sottoclasse
            return jsonify(error="Elemento non trovato sul provider"), 404
        except ProviderError as e:
            return jsonify(error=str(e)), 502
        db.session.commit()  # salva comunque la cache

        already = db.session.execute(
            db.select(LibraryEntry).filter_by(user_id=user.id, media_id=media.id)
        ).scalar_one_or_none()
        if already:
            return jsonify(error="Questo elemento è già nella tua libreria"), 409
    else:
        # Inserimento manuale
        if "title" not in data:
            return jsonify(error="title obbligatorio"), 400
        media = Media(
            type=data["type"],
            title=data["title"].strip(),
            creator=data.get("creator"),
            year=data.get("year"),
            cover_url=data.get("cover_url"),
            description=data.get("description"),
            external_source="manual",
        )

    entry = LibraryEntry(
        user=user,
        media=media,
        status=data.get("status", "planned"),
        rating=data.get("rating"),
    )
    db.session.add(entry)
    db.session.commit()
    return jsonify(entry_to_dict(entry)), 201


@bp.get("/library/<int:entry_id>")
def get_entry(entry_id):
    entry = get_own_entry_or_404(entry_id)
    return jsonify(entry_to_dict(entry, with_comments=True))


@bp.patch("/library/<int:entry_id>")
def update_entry(entry_id):
    entry = get_own_entry_or_404(entry_id)
    data = request.get_json(silent=True) or {}

    if error := check_fields(data):
        return jsonify(error=error), 400

    if "status" in data:
        entry.status = data["status"]
    if "rating" in data:
        entry.rating = data["rating"]

    # I metadati sono modificabili solo se inseriti a mano:
    # quelli provenienti da API esterne restano fedeli alla fonte.
    if entry.media.external_source == "manual":
        for field in EDITABLE_MEDIA_FIELDS:
            if field in data:
                setattr(entry.media, field, data[field])

    db.session.commit()
    return jsonify(entry_to_dict(entry, with_comments=True))


@bp.delete("/library/<int:entry_id>")
def delete_entry(entry_id):
    entry = get_own_entry_or_404(entry_id)
    db.session.delete(entry)
    db.session.commit()
    return "", 204