import unittest
from unittest.mock import AsyncMock, patch

from fastapi import HTTPException
from fastapi.routing import APIRoute

import main
from src.model.todomodel import TodoCreate, TodoUpdate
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

    async def test_update_todo_returns_service_result(self) -> None:
        database = object()
        todo_id = "0123456789abcdef01234567"
        payload = TodoUpdate(title="Updated todo")
        expected = {"title": payload.title}

        with patch(
            "src.todo.todorouter.todoservice.update_todo",
            new_callable=AsyncMock,
            return_value=expected,
        ) as update_todo:
            result = await todorouter.update_todo(
                todo_id, payload, database
            )

        self.assertEqual(result, expected)
        update_todo.assert_awaited_once_with(database, todo_id, payload)
        self.assert_route_registered(
            todorouter.update_todo, "/todos/{todo_id}", "PATCH"
        )

    async def test_update_todo_rejects_empty_payload(self) -> None:
        database = object()
        todo_id = "0123456789abcdef01234567"

        with patch(
            "src.todo.todorouter.todoservice.update_todo",
            new_callable=AsyncMock,
        ) as update_todo:
            with self.assertRaises(HTTPException) as raised:
                await todorouter.update_todo(
                    todo_id, TodoUpdate(), database
                )

        self.assertEqual(raised.exception.status_code, 400)
        self.assertEqual(
            raised.exception.detail,
            "At least one field must be provided",
        )
        update_todo.assert_not_awaited()

    async def test_update_todo_raises_404_when_missing(self) -> None:
        database = object()
        todo_id = "0123456789abcdef01234567"
        payload = TodoUpdate(title="Updated todo")

        with patch(
            "src.todo.todorouter.todoservice.update_todo",
            new_callable=AsyncMock,
            return_value=None,
        ):
            with self.assertRaises(HTTPException) as raised:
                await todorouter.update_todo(
                    todo_id, payload, database
                )

        self.assertEqual(raised.exception.status_code, 404)
        self.assertEqual(raised.exception.detail, "Todo not found")

    async def test_delete_todo_returns_no_content_response(self) -> None:
        database = object()
        todo_id = "0123456789abcdef01234567"

        with patch(
            "src.todo.todorouter.todoservice.delete_todo",
            new_callable=AsyncMock,
            return_value=True,
        ) as delete_todo:
            response = await todorouter.delete_todo(todo_id, database)

        self.assertEqual(response.status_code, 204)
        delete_todo.assert_awaited_once_with(database, todo_id)
        self.assert_route_registered(
            todorouter.delete_todo,
            "/todos/{todo_id}",
            "DELETE",
            status_code=204,
        )

    async def test_delete_todo_raises_404_when_missing(self) -> None:
        database = object()
        todo_id = "0123456789abcdef01234567"

        with patch(
            "src.todo.todorouter.todoservice.delete_todo",
            new_callable=AsyncMock,
            return_value=False,
        ):
            with self.assertRaises(HTTPException) as raised:
                await todorouter.delete_todo(todo_id, database)

        self.assertEqual(raised.exception.status_code, 404)
        self.assertEqual(raised.exception.detail, "Todo not found")


if __name__ == "__main__":
    unittest.main()
