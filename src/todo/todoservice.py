from datetime import datetime, timezone
from typing import Any

from bson import ObjectId
from pymongo.asynchronous.database import AsyncDatabase

from src.model.todomodel import TodoCreate, TodoUpdate
from src.todo import todorepository


async def list_todos(database: AsyncDatabase) -> list[dict[str, Any]]:
    return await todorepository.list_todos(database)


async def create_todo(
    database: AsyncDatabase, payload: TodoCreate
) -> dict[str, Any]:
    todo = payload.model_dump(mode="json", exclude={"user_id"})
    todo["user_id"] = ObjectId(payload.user_id)
    todo["created_at"] = datetime.now(timezone.utc)
    return await todorepository.create_todo(database, todo)


async def get_todo(
    database: AsyncDatabase, todo_id: str
) -> dict[str, Any] | None:
    return await todorepository.get_todo(database, ObjectId(todo_id))


async def update_todo(
    database: AsyncDatabase, todo_id: str, payload: TodoUpdate
) -> dict[str, Any] | None:
    changes = payload.model_dump(mode="json", exclude_unset=True)
    return await todorepository.update_todo(
        database, ObjectId(todo_id), changes
    )


async def delete_todo(database: AsyncDatabase, todo_id: str) -> bool:
    return await todorepository.delete_todo(database, ObjectId(todo_id))
