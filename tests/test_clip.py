import hashlib
import json
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

import app as service
from clipfind_server import state


class ExportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture_dir = tempfile.TemporaryDirectory(prefix="clipfind-cut-test-")
        cls.addClassCleanup(cls.fixture_dir.cleanup)
        cls.dir = Path(cls.fixture_dir.name)
        cls.input = cls.dir / "original.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                "color=red:s=320x240:r=25:d=2",
                "-f",
                "lavfi",
                "-i",
                "color=blue:s=320x240:r=25:d=2",
                "-f",
                "lavfi",
                "-i",
                "sine=frequency=440:duration=4",
                "-filter_complex",
                "[0:v][1:v]concat=n=2:v=1:a=0[v]",
                "-map",
                "[v]",
                "-map",
                "2:a",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                str(cls.input),
            ],
            check=True,
        )
        cls.original = cls.input.read_bytes()

    def setUp(self):
        self.ctx = TestClient(service.app, base_url="http://127.0.0.1:8876")
        self.client = self.ctx.__enter__()
        self.addCleanup(self.ctx.__exit__, None, None, None)

        def finished(job):
            state.set_job(job, status="ready", duration=4.0, progress=100)

        with patch("clipfind_server.uploads.transcribe", side_effect=finished):
            reply = self.client.post(
                "/api/jobs",
                files={"video": ("original.mp4", self.original, "video/mp4")},
            )
            self.assertEqual(reply.status_code, 202)
            self.id = reply.json()["id"]
            for i in range(30):
                if self.client.get("/api/jobs/" + self.id).json()["status"] == "ready":
                    break
                time.sleep(0.01)
        self.endpoint = f"/api/jobs/{self.id}/clip"

    def request(self, start, end, headers=None):
        return self.client.get(
            self.endpoint, params={"start": start, "end": end}, headers=headers
        )

    def test_real_mp4_precise_duration_and_original(self):
        response = self.request(2.24, 3.52)
        self.assertEqual(
            response.status_code,
            200,
            response.text[:100] if response.status_code != 200 else "",
        )
        self.assertIn("attachment", response.headers["content-disposition"])
        self.assertIn("ClipFind-clip.mp4", response.headers["content-disposition"])
        original_hash = hashlib.sha256(self.original).hexdigest()
        self.assertEqual(
            hashlib.sha256(
                self.client.get(f"/api/jobs/{self.id}/video").content
            ).hexdigest(),
            original_hash,
        )
        self.assertEqual(
            hashlib.sha256(self.input.read_bytes()).hexdigest(), original_hash
        )
        output = service.app.state.storage / "verified.mp4"
        output.write_bytes(response.content)
        report = json.loads(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration:stream=codec_name,codec_type",
                    "-of",
                    "json",
                    str(output),
                ]
            )
        )
        self.assertAlmostEqual(float(report["format"]["duration"]), 1.28, delta=0.06)
        self.assertEqual({s["codec_name"] for s in report["streams"]}, {"h264", "aac"})
        frame = subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(output),
                "-frames:v",
                "1",
                "-vf",
                "scale=1:1",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-",
            ]
        )
        self.assertGreater(frame[2], 200)
        self.assertLess(frame[0], 30)
        self.assertEqual(
            sorted(x.name for x in output.parent.iterdir()),
            sorted([self.id, "verified.mp4"]),
        )

    def test_reversed(self):
        self.assertEqual(self.request(2, 1).status_code, 400)

    def test_negative(self):
        self.assertEqual(self.request(-0.1, 1).status_code, 400)

    def test_past_end(self):
        self.assertEqual(self.request(2, 4.1).status_code, 400)

    def test_too_short(self):
        self.assertEqual(self.request(2, 2.1).status_code, 400)

    def test_infinite(self):
        self.assertEqual(self.request("inf", 4).status_code, 400)

    def test_long_limit(self):
        state.set_job(state.get(self.id), duration=900)
        self.assertEqual(self.request(1, 302).status_code, 400)

    def test_during_asr(self):
        state.set_job(state.get(self.id), status="processing")
        self.assertEqual(self.request(1, 2).status_code, 409)

    def test_clip_busy(self):
        state.set_job(state.get(self.id), exporting=True)
        self.assertEqual(self.request(1, 2).status_code, 409)
        self.assertEqual(self.client.delete("/api/jobs/" + self.id).status_code, 409)

    def test_cross_site(self):
        self.assertEqual(
            self.request(1, 2, {"sec-fetch-site": "cross-site"}).status_code, 403
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
