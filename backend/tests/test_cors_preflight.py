import unittest

from fastapi.testclient import TestClient

from api.index import app


class CorsPreflightTests(unittest.TestCase):
    def test_login_endpoint_accepts_cors_preflight(self) -> None:
        client = TestClient(app)
        response = client.options(
            "/api/auth/login",
            headers={
                "Origin": "http://localhost:5173",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers.get("access-control-allow-origin"), "http://localhost:5173")


if __name__ == "__main__":
    unittest.main()
