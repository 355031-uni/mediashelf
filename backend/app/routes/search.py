from flask import Blueprint, jsonify, request

from ..auth import require_login
from ..services import media_service
from ..services.providers.base import ProviderError

bp = Blueprint("search", __name__)
bp.before_request(require_login)


@bp.get("/search")
def search():
    media_type = request.args.get("type", "")
    q = request.args.get("q", "").strip()
    if len(q) < 2:
        return jsonify(error="Inserisci almeno 2 caratteri"), 400
    try:
        results, from_cache = media_service.search(media_type, q)
    except media_service.UnsupportedType:
        return jsonify(error="Ricerca non ancora disponibile per questo tipo"), 400
    except ProviderError as e:
        return jsonify(error=str(e)), 502  # 502: il guasto è del servizio esterno
    return jsonify(results=results, cached=from_cache)