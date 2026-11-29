from typing import Any

from bson import ObjectId
from pymongo.asynchronous.database import AsyncDatabase


async def list_todos(database: AsyncDatabase) -> list[dict[str, Any]]:
    return await database["todos"].find({}).to_list(length=None)


async def get_todo(
    database: AsyncDatabase, todo_id: ObjectId
) -> dict[str, Any] | None:
    return await database["todos"].find_one({"_id": todo_id})


async def create_todo(
    database: AsyncDatabase, todo: dict[str, Any]
) -> dict[str, Any]:
    result = await database["todos"].insert_one(todo)
    return {"_id": result.inserted_id, **todo}


async def update_todo(
    database: AsyncDatabase, todo_id: ObjectId, changes: dict[str, Any]
) -> dict[str, Any] | None:
    result = await database["todos"].update_one(
        {"_id": todo_id}, {"$set": changes}
    )
    if result.matched_count == 0:
        return None
    return await database["todos"].find_one({"_id": todo_id})


async def delete_todo(database: AsyncDatabase, todo_id: ObjectId) -> bool:
    result = await database["todos"].delete_one({"_id": todo_id})
    return result.deleted_count == 1
