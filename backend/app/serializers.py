
#Trasforma gli oggetti del database in dizionari JSON
def _iso(dt):
    return dt.isoformat() if dt else None


def media_to_dict(m):
    return {
        "id": m.id,
        "type": m.type,
        "title": m.title,
        "creator": m.creator,
        "year": m.year,
        "cover_url": m.cover_url,
        "description": m.description,
        "external_source": m.external_source,
    }


def comment_to_dict(c):
    return {
        "id": c.id,
        "entry_id": c.entry_id,
        "text": c.text,
        "created_at": _iso(c.created_at),
        "updated_at": _iso(c.updated_at),
    }


def entry_to_dict(e, with_comments=False):
    data = {
        "id": e.id,
        "status": e.status,
        "rating": e.rating,
        "added_at": _iso(e.added_at),
        "media": media_to_dict(e.media),
        "comments_count": len(e.comments),
        "tags": sorted(t.name for t in e.tags),
    }
    if with_comments:
        data["comments"] = [comment_to_dict(c) for c in e.comments]
    return data

def user_to_dict(u):
    return {"id": u.id, "email": u.email, "name": u.name, "avatar_url": u.avatar_url}