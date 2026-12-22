"""Pruebas de API aisladas: no necesitan PostgreSQL ni Docker."""
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app


class InventoryTests(unittest.TestCase):
    def setUp(self):
        # No se crea la tabla durante las pruebas aisladas.
        init = patch("app.db.initialize")
        init.start()
        self.addCleanup(init.stop)
        self.client = TestClient(app)
        self.client.__enter__()
        self.addCleanup(self.client.__exit__, None, None, None)

    def test_home(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Inventario", response.json()["mensaje"])
        self.assertIn("version", response.json())

    @patch("app.db.ready", return_value=True)
    def test_status_ok(self, mock_ready):
        self.assertEqual(
            self.client.get("/status").json(),
            {"status": "ok", "database": "ok"},
        )
        mock_ready.assert_called_once()

    @patch("app.db.ready", return_value=False)
    def test_status_unavailable(self, _mock_ready):
        self.assertEqual(self.client.get("/status").status_code, 503)

    @patch("app.db.list_products", return_value=[
        {"id": 1, "nombre": "Teclado", "stock": 8},
    ])
    def test_products(self, mock_list):
        response = self.client.get("/productos")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]["nombre"], "Teclado")
        mock_list.assert_called_once()

    @patch("app.db.find_product", return_value=None)
    def test_missing_product(self, mock_find):
        self.assertEqual(
            self.client.get("/productos/999").status_code, 404
        )
        mock_find.assert_called_once_with(999)

    @patch("app.db.find_product", return_value={
        "id": 1, "nombre": "Teclado", "stock": 8,
    })
    def test_existing_product(self, mock_find):
        response = self.client.get("/productos/1")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["stock"], 8)
        mock_find.assert_called_once_with(1)


if __name__ == "__main__":
    unittest.main()
