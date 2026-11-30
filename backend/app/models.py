from datetime import datetime, timezone
from .extensions import db


def utcnow():
    return datetime.now(timezone.utc)


entry_tags = db.Table(
    "entry_tags",
    db.Column("entry_id", db.ForeignKey("library_entry.id"), primary_key=True),
    db.Column("tag_id", db.ForeignKey("tag.id"), primary_key=True),
)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    name = db.Column(db.String(120))
    google_id = db.Column(db.String(64), unique=True)
    avatar_url = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=utcnow)

    entries = db.relationship(
        "LibraryEntry", back_populates="user", cascade="all, delete-orphan"
    )
    tags = db.relationship("Tag", back_populates="user", cascade="all, delete-orphan")


class Media(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(10), nullable=False)  # movie / album / book
    title = db.Column(db.String(300), nullable=False)
    creator = db.Column(db.String(300))
    year = db.Column(db.Integer)
    cover_url = db.Column(db.String(500))
    description = db.Column(db.Text)
    external_source = db.Column(db.String(30), nullable=False, default="manual")
    external_id = db.Column(db.String(100))
    raw_json = db.Column(db.Text)
    fetched_at = db.Column(db.DateTime)

    __table_args__ = (
        db.UniqueConstraint("external_source", "external_id", name="uq_media_external"),
    )


class LibraryEntry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.ForeignKey("user.id"), nullable=False)
    media_id = db.Column(db.ForeignKey("media.id"), nullable=False)
    status = db.Column(db.String(15), nullable=False, default="planned")
    rating = db.Column(db.Integer)  # 1-10, opzionale
    added_at = db.Column(db.DateTime, default=utcnow)

    user = db.relationship("User", back_populates="entries")
    media = db.relationship("Media")
    comments = db.relationship(
        "Comment", back_populates="entry", cascade="all, delete-orphan"
    )
    tags = db.relationship("Tag", secondary=entry_tags, back_populates="entries")

    __table_args__ = (
        db.UniqueConstraint("user_id", "media_id", name="uq_entry_user_media"),
    )


class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    entry_id = db.Column(db.ForeignKey("library_entry.id"), nullable=False)
    text = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow)

    entry = db.relationship("LibraryEntry", back_populates="comments")


class Tag(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.ForeignKey("user.id"), nullable=False)
    name = db.Column(db.String(50), nullable=False)

    user = db.relationship("User", back_populates="tags")
    entries = db.relationship("LibraryEntry", secondary=entry_tags, back_populates="tags")

    __table_args__ = (db.UniqueConstraint("user_id", "name", name="uq_tag_user_name"),)