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


@router.post(
    "/", response_model=TodoResponse, status_code=status.HTTP_201_CREATED
)
async def create_todo(
    payload: TodoCreate, database: DatabaseDep
) -> TodoResponse:
    return await todoservice.create_todo(database, payload)


@router.get("/{todo_id}", response_model=TodoResponse)
async def read_todo(
    todo_id: TodoId, database: DatabaseDep
) -> TodoResponse:
    todo = await todoservice.get_todo(database, todo_id)
    if todo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found"
        )
    return todo


@router.patch("/{todo_id}", response_model=TodoResponse)
async def update_todo(
    todo_id: TodoId, payload: TodoUpdate, database: DatabaseDep
) -> TodoResponse:
    if not payload.model_fields_set:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one field must be provided",
        )
    todo = await todoservice.update_todo(database, todo_id, payload)
    if todo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found"
        )
    return todo


@router.delete(
    "/{todo_id}", status_code=status.HTTP_204_NO_CONTENT, response_model=None
)
async def delete_todo(todo_id: TodoId, database: DatabaseDep) -> Response:
    deleted = await todoservice.delete_todo(database, todo_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found"
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
