import tempfile
import unittest
from pathlib import Path
from audit import snapshot, compare

class Tests(unittest.TestCase):
    def test_changes(self):
        self.assertEqual(compare({"a":"1","b":"2"},{"a":"3","c":"4"}),
                         {"missing":["b"],"extra":["c"],"changed":["a"]})
    def test_nested(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            (p/"sub").mkdir()
            (p/"sub"/"a").write_text("abc")
            self.assertEqual(snapshot(p)["sub/a"],"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
    def test_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            (p/"link").symlink_to("/nonexistent")
            with self.assertRaises(ValueError): snapshot(p)
    def test_empty(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(snapshot(d), {})
    def test_missing_root(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): snapshot(Path(d)/"missing")
