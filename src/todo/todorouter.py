from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Response, status
from pymongo.asynchronous.database import AsyncDatabase

from src.model.database import getModel
from src.model.todomodel import TodoCreate, TodoResponse, TodoUpdate
from src.todo import todoservice


router = APIRouter(prefix="/todos", tags=["todos"])
TodoId = Annotated[str, Path(pattern=r"^[a-fA-F0-9]{24}$")]
DatabaseDep = Annotated[AsyncDatabase, Depends(getModel)]


@router.get("/", response_model=list[TodoResponse])
async def list_todos(database: DatabaseDep) -> list[TodoResponse]:
    return await todoservice.list_todos(database)
