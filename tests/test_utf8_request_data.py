import ast
import importlib.util
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]


class Utf8PostDataEncodingTests(unittest.TestCase):
    def _run_script_and_capture_post_data(self, script_rel: str, paper_id: str = "中文题库123"):
        captured = []

        class FakeResp:
            text = '{"code": 0, "rows": []}'

        def fake_post(url, headers=None, data=None, **kwargs):
            captured.append(data)
            if isinstance(data, str):
                data.encode("latin-1")
            return FakeResp()

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "config").mkdir()
            (root / "qingqiu").mkdir()
            script_src = (REPO_ROOT / script_rel).read_text(encoding="utf-8")
            script_copy = root / script_rel
            script_copy.write_text(script_src, encoding="utf-8")
            (root / "config" / "fetch.txt").write_text("headers = {'User-Agent': 'test'}\n", encoding="utf-8")
            (root / "config" / "list.txt").write_text("headers = {'User-Agent': 'test'}\n", encoding="utf-8")
            (root / "config" / "config.ini").write_text(f"tiku-id = {paper_id}\n", encoding="utf-8")

            fake_requests = types.SimpleNamespace(post=fake_post)
            spec = importlib.util.spec_from_file_location("test_ksb_mod", script_copy)
            mod = importlib.util.module_from_spec(spec)
            with mock.patch.dict(sys.modules, {"requests": fake_requests}):
                spec.loader.exec_module(mod)
        return captured

    def test_fetch_encodes_post_data_as_utf8_bytes(self):
        captured = self._run_script_and_capture_post_data("qingqiu/fetch.py", paper_id="中文题库ID")
        self.assertEqual(len(captured), 1)
        self.assertIsInstance(captured[0], bytes)
        self.assertEqual(captured[0].decode("utf-8"), '{"paperid":"中文题库ID"}')

    def test_list_encodes_post_data_as_utf8_bytes(self):
        captured = self._run_script_and_capture_post_data("qingqiu/list.py")
        self.assertEqual(len(captured), 1)
        self.assertIsInstance(captured[0], bytes)
        self.assertEqual(captured[0].decode("utf-8"), '{"size":"20","page":"1"}')


if __name__ == "__main__":
    unittest.main()
