from datetime import datetime, timezone
from typing import Any

from bson import ObjectId
from pymongo.asynchronous.database import AsyncDatabase

from src.model.todomodel import TodoCreate, TodoUpdate
from src.todo import todorepository


async def list_todos(database: AsyncDatabase) -> list[dict[str, Any]]:
    return await todorepository.list_todos(database)
