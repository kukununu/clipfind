from tempfile import TemporaryDirectory
from threading import Event
from time import monotonic, sleep
from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient

import app as service
from clipfind_server import state


class LargeUploads(TestCase):
    def setUp(self):
        td = self.enterContext(TemporaryDirectory())
        self.enterContext(patch.dict("os.environ", CLIPFIND_PROJECTS_DIR=td))
        self.client = self.enterContext(
            TestClient(service.app, base_url="http://127.0.0.1:8876")
        )

    def upload(self, data=b"sample", size=None, key=None, **headers):
        query = {"filename": "қазақ.mp4", "language": "kk"}
        if key:
            query["upload_id"] = key
        headers = {
            "content-type": "application/octet-stream",
            "x-file-size": str(size if size is not None else len(data)),
            **headers,
        }
        return self.client.post(
            "/api/uploads", params=query, content=data, headers=headers
        )

    def wait(self, id, want):
        deadline = monotonic() + 5
        while monotonic() < deadline:
            row = self.client.get("/api/jobs/" + id).json()
            if row.get("status") == want:
                return row
            sleep(0.03)
        self.fail(f"not {want}: {row}")

    def assert_empty(self):
        self.assertFalse(list(service.app.state.storage.iterdir()))

    def test_config_exposed_and_old_cap_extended(self):
        health = self.client.get("/api/status").json()
        self.assertEqual(health["upload_limit_bytes"], service.limit)
        self.assertGreaterEqual(service.limit, 786432001)

    def test_refuse_large_and_insufficient(self):
        self.assertEqual(self.upload(size=service.limit + 1).status_code, 413)
        with patch(
            "clipfind_server.state.shutil.disk_usage",
            return_value=type("Disk", (), {"free": 1})(),
        ):
            self.assertEqual(self.upload().status_code, 507)
        self.assert_empty()

    def test_false_length_and_cross_origin(self):
        self.assertEqual(self.upload(size=20).status_code, 400)
        self.assertEqual(
            self.upload(size=1, **{"content-length": "1"}).status_code, 413
        )
        self.assertEqual(self.upload(origin="https://site.invalid").status_code, 403)
        self.assert_empty()

    def test_invalid_video_releases_disk_and_next_upload(self):
        for _ in range(2):
            r = self.upload()
            self.assertEqual(r.status_code, 202)
            self.wait(r.json()["id"], "error")
            self.assert_empty()
            self.assertEqual(
                self.client.delete("/api/jobs/" + r.json()["id"]).status_code, 200
            )

    def test_cancel_current_and_serial_next(self):
        entered, release = Event(), Event()

        def slow(job, args, timeout):
            entered.set()
            if not release.wait(5):
                raise AssertionError("test did not release worker")
            state.check_cancel(job)
            return "invalid"

        with patch("clipfind_server.asr.run_cancellable", side_effect=slow):
            try:
                first = "1" * 32
                second = "2" * 32
                self.assertEqual(self.upload(key=first).json()["id"], first)
                self.assertTrue(entered.wait(2))
                self.assertEqual(self.upload(key=second).json()["id"], second)
                self.wait(second, "queued")
                self.assertEqual(self.upload(key="3" * 32).status_code, 409)
                self.assertEqual(
                    self.client.post("/api/jobs/" + second + "/cancel").status_code, 202
                )
                self.assertEqual(
                    self.client.post("/api/jobs/" + first + "/cancel").status_code, 202
                )
            finally:
                release.set()
            self.wait(first, "cancelled")
            self.wait(second, "cancelled")
            self.assert_empty()
