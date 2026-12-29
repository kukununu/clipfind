from pathlib import Path
from tempfile import TemporaryDirectory
from time import sleep
from unittest import TestCase, main
from unittest.mock import patch

from fastapi.testclient import TestClient

import app
from clipfind_server import state


class SavedProject(TestCase):
    def setUp(self):
        d = TemporaryDirectory(prefix="clipfind-storage-test-")
        self.addCleanup(d.cleanup)
        self.path = Path(d.name)
        env = patch.dict("os.environ", {"CLIPFIND_PROJECTS_DIR": str(self.path)})
        env.start()
        self.addCleanup(env.stop)

    def client(self):
        return TestClient(app.app, base_url="http://127.0.0.1:8876")

    def upload(self, c):
        def complete(j):
            state.set_job(
                j,
                status="ready",
                duration=8.2,
                segments=[{"start": 1.25, "end": 3.8, "text": "Бюджет"}],
            )

        with patch("clipfind_server.uploads.transcribe", side_effect=complete):
            r = c.post(
                "/api/jobs",
                data={"language": "kk"},
                files={"video": ("demo.mp4", b"localtest", "video/mp4")},
            )
            self.assertEqual(202, r.status_code)
            id = r.json()["id"]
            for i in range(50):
                if c.get("/api/jobs/" + id).json()["status"] == "ready":
                    break
                sleep(0.01)
        return id

    def edit(self, c, id, text, index=0):
        return c.patch(f"/api/jobs/{id}/segments/{index}", json={"text": text})

    def test_no_save_without_approval(self):
        with self.client() as c:
            id = self.upload(c)
            self.assertEqual(c.get("/api/projects").json(), {"projects": []})
            self.assertEqual(self.edit(c, id, "Жаңа бюджет").status_code, 200)
            self.assertEqual(list(self.path.iterdir()), [])
        with self.client() as c:
            self.assertEqual(c.get("/api/jobs/" + id).status_code, 404)

    def test_restart_reads_edited_saved_project(self):
        with self.client() as c:
            id = self.upload(c)
            r = c.post(f"/api/jobs/{id}/save")
            self.assertEqual(r.status_code, 200)
            self.assertTrue(r.json()["saved"])
            self.assertEqual(
                self.edit(c, id, "Аралас тілдегі жоба").json()["segments"][0],
                {"start": 1.25, "end": 3.8, "text": "Аралас тілдегі жоба"},
            )
            self.assertEqual(
                c.get("/api/projects").json()["projects"][0]["filename"], "demo.mp4"
            )
        with self.client() as c:
            data = c.get("/api/jobs/" + id).json()
            self.assertEqual(data["segments"][0]["text"], "Аралас тілдегі жоба")
            self.assertEqual(c.get(f"/api/jobs/{id}/video").content, b"localtest")
            self.assertEqual(c.get("/api/projects").json()["projects"][0]["id"], id)
            self.assertEqual(c.delete("/api/jobs/" + id).status_code, 200)
            self.assertFalse((self.path / id).exists())

    def test_file_fields_never_returned(self):
        with self.client() as c:
            id = self.upload(c)
            data = c.post(f"/api/jobs/{id}/save").json()
            for x in ("path", "directory", "_transient_directory"):
                self.assertNotIn(x, data)

    def test_empty_edit_and_invalid_index(self):
        with self.client() as c:
            id = self.upload(c)
            self.assertEqual(self.edit(c, id, "   ").status_code, 400)
            self.assertEqual(self.edit(c, id, "edit", 1).status_code, 404)
            self.assertEqual(self.edit(c, id, "f" * 4001).status_code, 422)

    def test_save_idempotent_and_no_saving_face_data(self):
        with self.client() as c:
            id = self.upload(c)
            state.jobs[id]["face_times"] = [1.3]
            a = c.post(f"/api/jobs/{id}/save").json()
            b = c.post(f"/api/jobs/{id}/save").json()
            self.assertEqual(a["saved_at"], b["saved_at"])
            data = (self.path / id / "project.json").read_text(encoding="utf-8")
            self.assertNotIn("face_times", data)

    def test_preexisting_staging_not_deleted(self):
        with self.client() as c:
            id = self.upload(c)
            stale = self.path / (id + ".pending")
            stale.mkdir()
            (stale / "marker").write_text("unexpected existing content")
            self.assertEqual(c.post(f"/api/jobs/{id}/save").status_code, 500)
            self.assertTrue((stale / "marker").exists())

    def test_corrupt_manifest_not_loaded(self):
        d = self.path / ("abcde" * 6 + "12")
        d.mkdir()
        (d / "project.json").write_text("invalid")
        with self.client() as c:
            self.assertEqual(c.get("/api/projects").json(), {"projects": []})


if __name__ == "__main__":
    main(verbosity=2)
