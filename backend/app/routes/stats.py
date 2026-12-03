from flask import Blueprint, jsonify

from ..auth import get_current_user, require_login
from ..extensions import db
from ..models import LibraryEntry, Media

bp = Blueprint("stats", __name__)
bp.before_request(require_login)

TYPES = ("movie", "album", "book")
STATUSES = ("planned", "in_progress", "done")


@bp.get("/stats")
def stats():
    user = get_current_user()
    mine = LibraryEntry.user_id == user.id

    # 1. Elementi per tipo e stato
    rows = db.session.execute(
        db.select(Media.type, LibraryEntry.status, db.func.count())
        .select_from(LibraryEntry)
        .join(Media)
        .where(mine)
        .group_by(Media.type, LibraryEntry.status)
    ).all()
    by_type = {t: {s: 0 for s in STATUSES} for t in TYPES}
    for t, s, n in rows:
        by_type[t][s] = n
    total = sum(n for _, _, n in rows)

    # 2. Voto medio per tipo (solo elementi votati)
    rows = db.session.execute(
        db.select(Media.type, db.func.avg(LibraryEntry.rating), db.func.count(LibraryEntry.rating))
        .select_from(LibraryEntry)
        .join(Media)
        .where(mine, LibraryEntry.rating.is_not(None))
        .group_by(Media.type)
    ).all()
    avg_rating = {t: {"avg": round(float(a), 2), "rated": n} for t, a, n in rows}

    # 3. Distribuzione dei voti da 1 a 10
    rows = db.session.execute(
        db.select(LibraryEntry.rating, db.func.count())
        .where(mine, LibraryEntry.rating.is_not(None))
        .group_by(LibraryEntry.rating)
    ).all()
    counts = {r: n for r, n in rows}
    rating_distribution = [{"rating": r, "count": counts.get(r, 0)} for r in range(1, 11)]

    # 4. Elementi aggiunti per mese (ultimi 12)
    year = db.extract("year", LibraryEntry.added_at)
    month = db.extract("month", LibraryEntry.added_at)
    rows = db.session.execute(
        db.select(year, month, db.func.count())
        .where(mine)
        .group_by(year, month)
        .order_by(year.desc(), month.desc())
        .limit(12)
    ).all()
    added_by_month = [
        {"month": f"{int(y):04d}-{int(m):02d}", "count": n} for y, m, n in reversed(rows)
    ]

    # 5. I 5 autori/registi/artisti più presenti
    n = db.func.count().label("n")
    rows = db.session.execute(
        db.select(Media.creator, n)
        .select_from(LibraryEntry)
        .join(Media)
        .where(mine, Media.creator.is_not(None))
        .group_by(Media.creator)
        .order_by(n.desc(), Media.creator)
        .limit(5)
    ).all()
    top_creators = [{"creator": c, "count": k} for c, k in rows]

    return jsonify(
        total=total,
        by_type=by_type,
        avg_rating=avg_rating,
        rating_distribution=rating_distribution,
        added_by_month=added_by_month,
        top_creators=top_creators,
    )