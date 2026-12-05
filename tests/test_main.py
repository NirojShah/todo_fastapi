import unittest

from fastapi.routing import APIRoute

import main


class ServerStatusTests(unittest.TestCase):
    def test_server_status_returns_healthy_response(self) -> None:
        self.assertEqual(
            main.serverStatus(),
            {"server": "running", "message": "healthy"},
        )

    def test_server_status_is_registered_as_root_get_route(self) -> None:
        root_routes = [
            route
            for route in main.app.routes
            if isinstance(route, APIRoute) and route.path == "/"
        ]

        self.assertEqual(len(root_routes), 1)
        self.assertIn("GET", root_routes[0].methods)
        self.assertIs(root_routes[0].endpoint, main.serverStatus)


if __name__ == "__main__":
    unittest.main()
