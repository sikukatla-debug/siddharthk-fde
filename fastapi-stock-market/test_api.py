"""Run with python -m unittest -v inside the course directory."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app import app


class QuoteTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.enterContext(patch.dict(os.environ, {
            "MARKET_DB": str(Path(temp.name) / "test.sqlite3"),
            "QUOTE_EDITOR_TOKEN": "local-test-only",
        }))
        self.client = self.enterContext(TestClient(app))
        self.auth = {"Authorization": "Bearer local-test-only"}

    def test_dashboard_filter_and_trace(self):
        self.assertIn("Paper quote desk", self.client.get("/").text)
        rows = self.client.get("/api/quotes?exchange=NSE&limit=1").json()
        self.assertEqual([q["symbol"] for q in rows], ["HAL"])
        reply = self.client.get("/api/quotes/HAL", headers={"X-Request-ID": "desk-7"})
        self.assertEqual(reply.headers["X-Request-ID"], "desk-7")
        self.assertEqual(reply.json()["price_paise"], 420000)

    def test_crud_and_restart(self):
        url = "/api/quotes/BEL"
        body = {"symbol": "BEL", "exchange": "NSE", "price_paise": 30000}
        created = self.client.post("/api/quotes", json=body, headers=self.auth)
        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.headers["Location"], url)
        self.assertEqual(self.client.post("/api/quotes", json=body, headers=self.auth).status_code, 409)
        for _ in range(2):
            updated = self.client.put(url, json={"price_paise": 31000, "exchange": "BSE"}, headers=self.auth)
            self.assertEqual(updated.status_code, 200)
        change = self.client.patch(url, json={"price_paise": 31500}, headers=self.auth)
        self.assertEqual(change.json(), {"symbol": "BEL", "exchange": "BSE", "price_paise": 31500})
        with TestClient(app) as restarted:
            self.assertEqual(restarted.get(url).json(), change.json())
        removed = self.client.delete(url, headers=self.auth)
        self.assertEqual((removed.status_code, removed.content), (204, b""))
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.delete("/api/quotes/HAL", headers=self.auth)
        with TestClient(app) as restarted:
            self.assertEqual(restarted.get("/api/quotes/HAL").status_code, 404)

    def test_validation_and_auth(self):
        url = "/api/quotes/HAL"
        for headers in ({}, {"Authorization": "Bearer wrong"}):
            self.assertEqual(self.client.delete(url, headers=headers).status_code, 401)
        self.assertEqual(self.client.get("/api/quotes?limit=0").status_code, 422)
        self.assertEqual(self.client.put(url, json={"price_paise": 100}, headers=self.auth).status_code, 422)
        self.assertEqual(self.client.patch(url, json={"price_paise": -1}, headers=self.auth).status_code, 422)
        with patch.dict(os.environ, {"QUOTE_EDITOR_TOKEN": ""}):
            self.assertEqual(self.client.delete(url, headers=self.auth).status_code, 503)
        self.assertEqual(self.client.get(url).json()["price_paise"], 420000)


if __name__ == "__main__":
    unittest.main()
