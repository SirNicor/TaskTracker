from __future__ import annotations

from datetime import datetime, timezone

from peewee import AutoField, CharField, DateTimeField, Model


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(Model):
    id = AutoField()
    username = CharField(max_length=32, unique=True)
    password_hash = CharField(max_length=255)
    created_at = DateTimeField(default=utc_now)
    updated_at = DateTimeField(default=utc_now)

    class Meta:
        table_name = "users"
        database = None

    def __repr__(self) -> str:
        return f"<User id={self.id} username={self.username!r}>"