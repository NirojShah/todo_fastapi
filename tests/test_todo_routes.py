import unittest
from unittest.mock import AsyncMock, patch

from fastapi.routing import APIRoute

import main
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


if __name__ == "__main__":
    unittest.main()
