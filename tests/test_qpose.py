"""Offline regression tests. No external API, gallery download or GPU required."""
import base64
import io
import json
import tempfile
import threading
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

import qpose


class PoseTests(unittest.TestCase):
    def test_catalog_paths(self):
        parser = qpose.build_parser()
        for pose in qpose._load_pose_catalog():
            args = parser.parse_args(["pose", "show", pose["id"], "--json"])
            with self.subTest(name=pose["name"]), redirect_stdout(io.StringIO()) as buf:
                self.assertEqual(args.func(args), 0)
                data = json.loads(buf.getvalue())["data"]
                self.assertTrue(Path(data["preview"]).is_file())
                self.assertTrue(Path(data["json"]).is_file())

    def test_workbench_private_files(self):
        from urllib.request import urlopen
        private = tempfile.TemporaryDirectory(dir=qpose.ROOT, prefix=".private-")
        self.addCleanup(private.cleanup)
        folder = Path(private.name)
        (folder / "test.txt").write_text("private")
        with qpose.http.server.ThreadingHTTPServer(("127.0.0.1", 0), qpose._WorkbenchHandler) as server:
            base = f"http://127.0.0.1:{server.server_port}"
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                with urlopen(base + "/studio/pose3d/") as response:
                    self.assertEqual(response.status, 200)
                with self.assertRaises(HTTPError) as error:
                    urlopen(base + "/%2e" + folder.name[1:] + "/test.txt")
                self.assertEqual(error.exception.code, 404)
            finally:
                server.shutdown()

    def test_stale_capture(self):
        with tempfile.TemporaryDirectory(dir=qpose.ROOT) as folder, \
                patch.object(qpose, "WORKBENCH_STATE", Path(folder) / "state.json"), \
                patch.object(qpose, "WORKBENCH_OUTPUT", Path(folder)):
            def select(name):
                qpose._merge_workbench_state({"pose": {"id": name, "source": "bundled"}})
            select("a")
            capture = {"poseId": "a", "dataUrl": "data:image/png;base64," +
                       base64.b64encode((qpose.ROOT / "references/src_standing.png").read_bytes()).decode()}
            self.assertTrue(qpose._save_pose_image(capture)["poseImage"])
            select("b")
            with self.assertRaises(ValueError):
                qpose._save_pose_image(capture)
            self.assertIsNone(qpose._load_workbench_state()["poseImage"])


class LocalTests(unittest.TestCase):
    def test_default_routes(self):
        cases = [
            ("t2i", ["--name", "sample", "--prompt", "tree"], "qwen_pose_test.py"),
            ("edit", ["--name", "test", "--prompt", "tree", "--input", "a.png"], "qwen_pose_test.py"),
            ("transfer", ["--char", "a.png", "--pose-ref", "b.png"], "run_pose_transfer.py"),
        ]
        for route, flags, script in cases:
            with self.subTest(route=route), patch("qpose.delegate", return_value=0) as delegate:
                self.assertEqual(qpose.main(["generate", route, *flags, "--out", "result.png", "--json"]), 0)
                command, target, argv, as_json = delegate.call_args.args
                self.assertEqual((command, target), ("generate." + route, script))
                self.assertTrue(as_json)
                self.assertIn("--lora" if route == "transfer" else "--mode", argv)

    def test_workflow_weights(self):
        files = (qpose.ROOT / "install/SHA256SUMS").read_text().splitlines()
        names = [Path(line.split()[1]).name for line in files]
        self.assertEqual(names[0], qpose.CAPABILITIES["model"])
        for path in (qpose.ROOT / "workflows").glob("*.json"):
            with self.subTest(path=path):
                content = path.read_text()
                for name in names:
                    self.assertIn(name, content)

    def test_local_doctor(self):
        with patch("qpose.delegate", return_value=0) as delegate:
            self.assertEqual(qpose.main(["doctor", "--json"]), 0)
            self.assertEqual(delegate.call_args.args[:2], ("doctor", "doctor.py"))
