from typing import Any

from pymongo.asynchronous.database import AsyncDatabase


async def list_todos(database: AsyncDatabase) -> list[dict[str, Any]]:
    return await database["todos"].find({}).to_list(length=None)
