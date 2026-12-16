from __future__ import annotations

from peewee import AutoField, CharField, DateTimeField, ForeignKeyField, Model, TextField

from app.models.user import User, utc_now


class Task(Model):
    id = AutoField()
    user = ForeignKeyField(User, column_name="user_id", backref="tasks", on_delete="CASCADE")
    title = CharField(max_length=200)
    description = TextField(null=True)
    status = CharField(max_length=20, default="todo")
    created_at = DateTimeField(default=utc_now)
    updated_at = DateTimeField(default=utc_now)

    class Meta:
        table_name = "tasks"
        database = None

    def __repr__(self) -> str:
        return f"<Task id={self.id} user_id={self.user_id} status={self.status!r}>"