from flask import Blueprint, abort, jsonify, request

from ..auth import get_current_user, require_login
from ..extensions import db
from ..models import Comment, LibraryEntry
from ..serializers import comment_to_dict

bp = Blueprint("comments", __name__)
bp.before_request(require_login)


def get_own_entry_or_404(entry_id):
    entry = db.session.get(LibraryEntry, entry_id)
    if entry is None or entry.user_id != get_current_user().id:
        abort(404)
    return entry


def get_own_comment_or_404(comment_id):
    comment = db.session.get(Comment, comment_id)
    if comment is None or comment.entry.user_id != get_current_user().id:
        abort(404)
    return comment


def read_text():
    data = request.get_json(silent=True) or {}
    return (data.get("text") or "").strip()


@bp.get("/library/<int:entry_id>/comments")
def list_comments(entry_id):
    entry = get_own_entry_or_404(entry_id)
    return jsonify([comment_to_dict(c) for c in entry.comments])


@bp.post("/library/<int:entry_id>/comments")
def create_comment(entry_id):
    entry = get_own_entry_or_404(entry_id)
    text = read_text()
    if not text:
        return jsonify(error="text obbligatorio"), 400
    comment = Comment(entry=entry, text=text)
    db.session.add(comment)
    db.session.commit()
    return jsonify(comment_to_dict(comment)), 201


@bp.patch("/comments/<int:comment_id>")
def update_comment(comment_id):
    comment = get_own_comment_or_404(comment_id)
    text = read_text()
    if not text:
        return jsonify(error="text obbligatorio"), 400
    comment.text = text
    db.session.commit()
    return jsonify(comment_to_dict(comment))


@bp.delete("/comments/<int:comment_id>")
def delete_comment(comment_id):
    comment = get_own_comment_or_404(comment_id)
    db.session.delete(comment)
    db.session.commit()
    return "", 204