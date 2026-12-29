import json
import time
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient

import app as service
from clipfind_server import state


class Api(TestCase):
    def setUp(self):
        self.ctx = TestClient(service.app, base_url="http://127.0.0.1:8876")
        self.client = self.ctx.__enter__()
        self.addCleanup(self.ctx.__exit__, None, None, None)

    def new(self, name="sample.mp4", data=b"0123456789", lang="ru", **opts):
        return self.client.post(
            "/api/jobs",
            data={"language": lang},
            files={"video": (name, data, "video/mp4")},
            **opts,
        )

    def wait(self, id, key, want):
        for _ in range(100):
            out = self.client.get("/api/jobs/" + id).json()
            if out[key] == want:
                return out
            time.sleep(0.015)
        self.fail(f"{key} did not reach {want}")

    def mark_ready(self, job):
        state.set_job(
            job,
            status="ready",
            progress=100,
            segments=[{"start": 1.5, "end": 3.0, "text": "Бюджет проекта"}],
        )

    def test_ui(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/app.js").status_code, 200)

    def test_health(self):
        self.assertIsInstance(self.client.get("/api/status").json()["asr"], bool)

    def test_benchmark(self):
        data = self.client.get("/api/benchmark").json()
        self.assertGreater(data["face"]["overall"]["positive"], 0)

    def test_404(self):
        self.assertEqual(self.client.get("/api/jobs/unknown").status_code, 404)

    def test_reject_extension(self):
        self.assertEqual(self.new(name="wrong.avi").status_code, 415)

    def test_reject_unknown_language(self):
        self.assertEqual(self.new(lang="xx").status_code, 400)

    def test_reject_empty_file(self):
        self.assertEqual(self.new(data=b"").status_code, 400)
        self.assertFalse(state.jobs)

    def test_body_limit(self):
        self.assertEqual(
            self.new(
                headers={"Content-Length": str(service.limit + 65537)}
            ).status_code,
            413,
        )

    def test_cross_site(self):
        self.assertEqual(
            self.new(headers={"Origin": "https://example.org"}).status_code, 403
        )

    def test_expected_host(self):
        self.assertEqual(
            self.client.get(
                "/api/status", headers={"Host": "other.example.org"}
            ).status_code,
            400,
        )

    @patch("clipfind_server.uploads.transcribe")
    def test_explicit_market_languages(self, handler):
        handler.side_effect = self.mark_ready
        for lang in ("kk", "ru", "en", "auto"):
            r = self.new(lang=lang)
            self.assertEqual(r.status_code, 202, lang)
            id = r.json()["id"]
            self.assertEqual(self.wait(id, "status", "ready")["language"], lang)
            self.assertEqual(self.client.delete("/api/jobs/" + id).status_code, 200)

    @patch("clipfind_server.uploads.transcribe")
    def test_queued_prevents_overlap_and_removal(self, pending):
        id = self.new().json()["id"]
        self.assertEqual(self.new().status_code, 409)
        self.assertEqual(self.client.delete("/api/jobs/" + id).status_code, 409)

    @patch("clipfind_server.uploads.transcribe")
    def test_complete_flow_and_ranges(self, async_task):
        async_task.side_effect = self.mark_ready
        id = self.new().json()["id"]
        self.assertEqual(self.wait(id, "status", "ready")["segments"][0]["start"], 1.5)
        self.assertNotIn("path", self.client.get("/api/jobs/" + id).json())
        r = self.client.get(
            "/api/jobs/" + id + "/video", headers={"Range": "bytes=1-3"}
        )
        self.assertEqual((r.status_code, r.content), (206, b"123"))
        directory = state.jobs[id]["directory"]
        self.assertEqual(self.client.delete("/api/jobs/" + id).status_code, 200)
        self.assertFalse(directory.exists())

    @patch("clipfind_server.uploads.transcribe")
    @patch("face_scan.scan", return_value=[1.0, 3.0])
    def test_face_not_linked_to_speaker_and_reference_deleted(self, scan, asr):
        asr.side_effect = self.mark_ready
        id = self.new().json()["id"]
        before = self.wait(id, "status", "ready")["segments"]
        with patch("clipfind_server.media.face_ready", return_value=True):
            r = self.client.post(
                "/api/jobs/" + id + "/face",
                files={"image": ("portrait.png", b"test", "image/png")},
            )
        self.assertEqual(r.status_code, 202)
        out = self.wait(id, "face_status", "ready")
        self.assertEqual(out["segments"], before)
        self.assertEqual(out["face_times"], [1.0, 3.0])
        for _ in range(20):
            if not (state.jobs[id]["directory"] / "reference.png").exists():
                break
            time.sleep(0.02)
        self.assertFalse((state.jobs[id]["directory"] / "reference.png").exists())


if __name__ == "__main__":
    import unittest

    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(Api)
    )
    (
        Path(__file__).resolve().parent.parent / "benchmarks" / "benchmark_app.json"
    ).write_text(
        json.dumps(
            {
                "total": result.testsRun,
                "passed": result.testsRun - len(result.failures) - len(result.errors),
                "scope": "API regression tests; model calls mocked where indicated.",
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    raise SystemExit(not result.wasSuccessful())
