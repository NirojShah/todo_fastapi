import unittest
from unittest.mock import AsyncMock, patch

from fastapi import HTTPException
from fastapi.routing import APIRoute

import main
from src.model.todomodel import TodoCreate
from src.todo import todorouter


class TodoRouteTests(unittest.IsolatedAsyncioTestCase):
    def assert_route_registered(
        self,
        endpoint: object,
        path: str,
        method: str,
        status_code: int = 200,
    ) -> None:
        routes = [
            route
            for route in main.todo_router.routes
            if isinstance(route, APIRoute) and route.endpoint is endpoint
        ]

        self.assertEqual(len(routes), 1)
        self.assertEqual(routes[0].path, path)
        self.assertEqual(routes[0].methods, {method})
        self.assertEqual(routes[0].status_code or 200, status_code)

    async def test_list_todos_returns_service_result(self) -> None:
        database = object()
        expected = [{"title": "First todo"}]

        with patch(
            "src.todo.todorouter.todoservice.list_todos",
            new_callable=AsyncMock,
            return_value=expected,
        ) as list_todos:
            result = await todorouter.list_todos(database)

        self.assertEqual(result, expected)
        list_todos.assert_awaited_once_with(database)
        self.assert_route_registered(
            todorouter.list_todos, "/todos/", "GET"
        )

    async def test_create_todo_returns_service_result(self) -> None:
        database = object()
        payload = TodoCreate(
            title="New todo",
            user_id="0123456789abcdef01234567",
        )
        expected = {"title": payload.title}

        with patch(
            "src.todo.todorouter.todoservice.create_todo",
            new_callable=AsyncMock,
            return_value=expected,
        ) as create_todo:
            result = await todorouter.create_todo(payload, database)

        self.assertEqual(result, expected)
        create_todo.assert_awaited_once_with(database, payload)
        self.assert_route_registered(
            todorouter.create_todo, "/todos/", "POST", status_code=201
        )

    async def test_read_todo_returns_service_result(self) -> None:
        database = object()
        todo_id = "0123456789abcdef01234567"
        expected = {"title": "Found todo"}

        with patch(
            "src.todo.todorouter.todoservice.get_todo",
            new_callable=AsyncMock,
            return_value=expected,
        ) as get_todo:
            result = await todorouter.read_todo(todo_id, database)

        self.assertEqual(result, expected)
        get_todo.assert_awaited_once_with(database, todo_id)
        self.assert_route_registered(
            todorouter.read_todo, "/todos/{todo_id}", "GET"
        )

    async def test_read_todo_raises_404_when_missing(self) -> None:
        database = object()
        todo_id = "0123456789abcdef01234567"

        with patch(
            "src.todo.todorouter.todoservice.get_todo",
            new_callable=AsyncMock,
            return_value=None,
        ):
            with self.assertRaises(HTTPException) as raised:
                await todorouter.read_todo(todo_id, database)

        self.assertEqual(raised.exception.status_code, 404)
        self.assertEqual(raised.exception.detail, "Todo not found")


if __name__ == "__main__":
    unittest.main()
