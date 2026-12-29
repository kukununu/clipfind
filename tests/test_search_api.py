import uuid
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch

from fastapi.testclient import TestClient

import app
from clip_search import semantic_ready
from clipfind_server import state


class SearchAPI(TestCase):
    def setUp(self):
        self.data = TemporaryDirectory(prefix="clipfind-search-test-")
        self.addCleanup(self.data.cleanup)
        env = patch.dict("os.environ", {"CLIPFIND_PROJECTS_DIR": self.data.name})
        env.start()
        self.addCleanup(env.stop)
        ui = TestClient(app.app, base_url="http://127.0.0.1:8876")
        self.c = ui.__enter__()
        self.addCleanup(ui.__exit__, None, None, None)
        self.id = uuid.uuid4().hex
        state.jobs[self.id] = dict(
            status="ready",
            language="kk-ru",
            segments=[
                dict(start=2, end=5, text="В школе открыли выставку."),
                dict(start=6, end=10, text="Бүгін мектепте жиналыс болды."),
                dict(start=14, end=18, text="Из-за доставки стало дороже."),
                dict(start=22, end=28, text="В этом месяце мы открыли новые филиалы."),
            ],
        )
        self.url = f"/api/jobs/{self.id}/search"

    def query(self, q, mode="forms", limit=3):
        return self.c.post(self.url, json=dict(query=q, mode=mode, limit=limit))

    def test_form_kk(self):
        x = self.query("мектеп")
        self.assertEqual(x.status_code, 200)
        self.assertEqual(x.json()["matches"][0]["index"], 1)

    def test_form_ru(self):
        x = self.query("школа")
        self.assertEqual(x.status_code, 200)
        self.assertEqual(x.json()["matches"][0]["index"], 0)

    def test_no_exact_match(self):
        self.assertEqual(self.query("мектеп", "exact").json()["matches"], [])

    def test_empty_or_unknown_mode(self):
        self.assertEqual(self.query("   ").status_code, 400)
        self.assertEqual(self.query("школа", "unsupported").status_code, 400)

    def test_related_meaning(self):
        if not semantic_ready():
            self.skipTest("Optional model not installed")
        self.assertEqual(
            self.query("почему выросла цена", "semantic").json()["matches"][0]["index"],
            2,
        )

    def test_semantic_index_survives_memory_clear(self):
        if not semantic_ready():
            self.skipTest("Optional model not installed")
        from clip_search import clear_search_cache, search

        rows = state.jobs[self.id]["segments"]
        index = Path(self.data.name) / "my-index.npz"
        first = search(
            rows, "почему выросла цена", "semantic", "ru", 3, index_file=index
        )
        self.assertTrue(index.exists())
        clear_search_cache()
        with patch(
            "clip_search._passages",
            side_effect=AssertionError("Unexpected recomputation"),
        ):
            second = search(
                rows, "почему выросла цена", "semantic", "ru", 3, index_file=index
            )
        self.assertEqual(first, second)

    def test_query_budget(self):
        self.assertEqual(self.query("слово", limit=51).status_code, 422)


if __name__ == "__main__":
    main(verbosity=2)
