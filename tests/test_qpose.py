"""Offline regression tests. No external API, gallery download or GPU required."""
import base64
import io
import json
import os
import tempfile
import threading
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

from PIL import Image
import qpose


def png(color):
    buf = io.BytesIO()
    Image.new("RGB", (32, 32), color).save(buf, "PNG")
    return buf.getvalue()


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
                       base64.b64encode(png("red")).decode()}
            self.assertTrue(qpose._save_pose_image(capture)["poseImage"])
            select("b")
            with self.assertRaises(ValueError):
                qpose._save_pose_image(capture)
            self.assertIsNone(qpose._load_workbench_state()["poseImage"])


class CloudTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name) / "sub" / "image.png"
        self.pose = Path(tmp.name) / "pose.png"
        self.char = Path(tmp.name) / "char.png"
        self.pose.write_bytes(png("red"))
        self.char.write_bytes(png("blue"))
        env = patch.dict(os.environ, {"DASHSCOPE_API_KEY": "test-secret",
                                     "DASHSCOPE_WORKSPACE_ID": "ws-test"}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        mock = patch("scripts.qwen_image.urlopen")
        self.http = mock.start()
        self.addCleanup(mock.stop)
        self.reply(png("green"))

    def reply(self, raw):
        data = {"data": [{"b64_json": base64.b64encode(raw).decode()}]}
        self.http.return_value = io.BytesIO(json.dumps(data).encode())

    def run_cli(self, route, *args, ok=True):
        with redirect_stdout(io.StringIO()) as buf:
            rc = qpose.main(["generate", route, *map(str, args), "--out", str(self.out), "--json"])
        self.assertNotIn("test-secret", buf.getvalue())
        result = json.loads(buf.getvalue())
        self.assertEqual(result["command"], "generate." + route)
        self.assertEqual(result["ok"], ok, result)
        self.assertEqual(rc, 0 if ok else 1)
        return result

    def test_text(self):
        self.run_cli("t2i", "--prompt", "paper crane", "--seed", 0,
                     "--size", "1024x1536", "--negative", "blur")
        req = self.http.call_args.args[0]
        self.assertEqual(req.full_url, "https://ws-test.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/images/generations")
        self.assertEqual(req.get_header("Authorization"), "Bearer test-secret")
        self.assertEqual(json.loads(req.data), dict(model="qwen-image-3.0-pro", prompt="paper crane",
                         seed=0, size="1024x1536", negative_prompt="blur", response_format="b64_json", n=1))
        self.assertEqual(self.out.read_bytes(), png("green"))

    def test_edit(self):
        self.run_cli("edit", "--input", self.char, self.pose, self.char, "--prompt", "edit")
        self.assertEqual(len(json.loads(self.http.call_args.args[0].data)["image"]), 3)

    def test_transfer(self):
        with patch("scripts.gallery_poses.resolve_pose", return_value=self.pose):
            self.run_cli("transfer", "--gallery-pose", "upper80v2_P001_front", "--char", self.char)
        body = json.loads(self.http.call_args.args[0].data)
        self.assertEqual([base64.b64decode(s.split(",")[1]) for s in body["image"]],
                         [self.pose.read_bytes(), self.char.read_bytes()])
        self.assertIn("图2", body["prompt"])

    def test_dry_run(self):
        os.environ.clear()
        with patch("scripts.gallery_poses.resolve_pose") as resolve:
            self.run_cli("transfer", "--gallery-pose", "upper80v2_P001_front",
                         "--char", self.char, "--dry-run")
            resolve.assert_not_called()
        self.http.assert_not_called()
        self.assertFalse(self.out.exists())

    def test_invalid(self):
        for args in (["--seed", -1], ["--seed", 2147483648], ["--size", "1x1"],
                     ["--size", "1024*1024"], ["--size", "5000x100"]):
            self.run_cli("t2i", "--prompt", "test", *args, ok=False)
        self.run_cli("edit", "--input", *([self.char] * 4), "--prompt", "edit", ok=False)
        self.run_cli("transfer", "--char", self.char, "--pose-ref", self.out, ok=False)
        os.environ.clear()
        self.run_cli("t2i", "--prompt", "test", ok=False)
        self.http.assert_not_called()

    def test_local_does_not_use_cloud(self):
        with patch("qpose.delegate", return_value=0) as delegate:
            self.assertEqual(qpose.main(["local", "t2i", "--name", "demo", "--prompt", "tree",
                                        "--out", str(self.out)]), 0)
            self.assertEqual(delegate.call_args.args[:2], ("local.t2i", "qwen_pose_test.py"))
        self.http.assert_not_called()

    def test_provider_error(self):
        self.http.side_effect = HTTPError("url", 401, "test-secret", {}, io.BytesIO(b"test-secret"))
        self.run_cli("t2i", "--prompt", "test", ok=False)
        self.assertFalse(self.out.exists())

    def test_bad_output(self):
        self.out.parent.mkdir()
        self.out.write_bytes(b"previous")
        self.reply(b"not a png")
        self.run_cli("t2i", "--prompt", "test", ok=False)
        self.assertEqual(self.out.read_bytes(), b"previous")
