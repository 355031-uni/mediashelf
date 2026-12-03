from flask import Blueprint, jsonify, request

from ..auth import get_current_user, require_login
from ..extensions import db
from ..models import Tag, entry_tags
from ..serializers import entry_to_dict
from .library import get_own_entry_or_404

bp = Blueprint("tags", __name__)
bp.before_request(require_login)

MAX_TAGS_PER_ENTRY = 20
MAX_TAG_LENGTH = 50


@bp.get("/tags")
def list_tags():
    """I tag dell'utente con il numero di elementi che li usano."""
    user = get_current_user()
    count = db.func.count(entry_tags.c.entry_id)
    rows = db.session.execute(
        db.select(Tag, count)
        .outerjoin(entry_tags, entry_tags.c.tag_id == Tag.id)
        .where(Tag.user_id == user.id)
        .group_by(Tag.id)
        .order_by(Tag.name)
    ).all()
    return jsonify([{"id": t.id, "name": t.name, "count": n} for t, n in rows])


@bp.put("/library/<int:entry_id>/tags")
def set_entry_tags(entry_id):
    """Sostituisce l'intero insieme di tag di un elemento."""
    user = get_current_user()
    entry = get_own_entry_or_404(entry_id)
    names = (request.get_json(silent=True) or {}).get("tags")
    if not isinstance(names, list):
        return jsonify(error="tags deve essere una lista"), 400

    clean = []
    for n in names:
        if not isinstance(n, str):
            return jsonify(error="ogni tag deve essere una stringa"), 400
        n = n.strip().lower()
        if not n:
            continue
        if len(n) > MAX_TAG_LENGTH:
            return jsonify(error=f"tag troppo lungo (max {MAX_TAG_LENGTH})"), 400
        if n not in clean:
            clean.append(n)
    if len(clean) > MAX_TAGS_PER_ENTRY:
        return jsonify(error=f"massimo {MAX_TAGS_PER_ENTRY} tag per elemento"), 400

    existing = {t.name: t for t in user.tags}
    tags = []
    for n in clean:
        tag = existing.get(n)
        if tag is None:
            tag = Tag(user=user, name=n)
            db.session.add(tag)
        tags.append(tag)
    entry.tags = tags

    # I tag non più usati da nessun elemento vengono eliminati
    for t in list(user.tags):
        if not t.entries:
            db.session.delete(t)

    db.session.commit()
    return jsonify(entry_to_dict(entry, with_comments=True))