"""Peewee-модель задачи."""
from __future__ import annotations

from datetime import datetime

from peewee import (
    CharField,
    DateTimeField,
    Model,
    TextField,
)


class TaskModel(Model):
    """Модель задачи в базе данных.

    Соответствует таблице tasks, созданной через init.sql.
    """

    title = CharField(max_length=200, null=False)
    description = TextField(null=True)
    status = CharField(max_length=20, null=False, default="todo")
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)

    class Meta:
        table_name = "tasks"

    def __repr__(self) -> str:
        return f"<TaskModel id={self.id} title='{self.title}' status='{self.status}'>"
