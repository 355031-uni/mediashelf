from .extensions import db
from .models import User

DEMO_EMAIL = "demo@mediashelf.local"


def get_current_user():
    """Temporaneo: sarà sostituito dall'utente autenticato con Google."""
    user = db.session.execute(
        db.select(User).filter_by(email=DEMO_EMAIL)
    ).scalar_one_or_none()
    if user is None:
        user = User(email=DEMO_EMAIL, name="Demo")
        db.session.add(user)
        db.session.commit()
    return user