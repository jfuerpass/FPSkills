"""Tests for check_figures.py and diagram_text.py (run: python test_check_figures.py)."""
import json
import os
import tempfile
import unittest

import check_figures as cf
import diagram_text as dt

FIG = {"id": "f", "title": "T", "layout": "grid",
       "nodes": [{"id": "a", "title": "A", "source": "src/app"}, {"id": "b", "title": "B"}],
       "edges": [{"from": "a", "to": "b", "label": "calls"}]}


def make_repo(spec_extra=None, with_outputs=True, source_exists=True):
    root = tempfile.mkdtemp()
    os.makedirs(os.path.join(root, ".git"))
    if source_exists:
        os.makedirs(os.path.join(root, "src", "app"))
    docs = os.path.join(root, "docs")
    os.makedirs(docs)
    fig = json.loads(json.dumps(FIG))
    spec = {"figures": [fig]}
    spec.update(spec_extra or {})
    path = os.path.join(docs, "spec.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(spec, fh)
    if with_outputs:
        open(os.path.join(docs, "1-f.png"), "wb").close()
        with open(os.path.join(docs, "1-f.md"), "w", encoding="utf-8") as fh:
            fh.write(dt.describe(fig, 1, "spec.json", dt.spec_hash(fig)))
    return path


class Check(unittest.TestCase):
    def test_in_sync(self):
        self.assertEqual(cf.check(make_repo()), [])

    def test_missing_png(self):
        path = make_repo()
        os.remove(os.path.join(os.path.dirname(path), "1-f.png"))
        self.assertTrue(any("PNG missing" in p for p in cf.check(path)))

    def test_missing_twin(self):
        path = make_repo(with_outputs=False)
        self.assertTrue(any("text twin missing" in p for p in cf.check(path)))

    def test_stale_after_spec_change(self):
        path = make_repo()
        with open(path, encoding="utf-8") as fh:
            spec = json.load(fh)
        spec["figures"][0]["edges"][0]["label"] = "changed"
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(spec, fh)
        self.assertTrue(any("stale" in p for p in cf.check(path)))

    def test_vanished_source_is_reported(self):
        path = make_repo(source_exists=False)
        problems = cf.check(path)
        self.assertTrue(any("f/a" in p and "src/app" in p for p in problems), problems)

    def test_glob_and_list_sources(self):
        path = make_repo()
        with open(path, encoding="utf-8") as fh:
            spec = json.load(fh)
        spec["figures"][0]["nodes"][1]["source"] = ["src/*", "src/app"]
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(spec, fh)
        self.assertEqual(cf.check_sources(cf.load_spec(path), path), [])

    def test_explicit_root(self):
        path = make_repo(spec_extra={"root": ".."})
        self.assertEqual(cf.check_sources(cf.load_spec(path), path), [])

    def test_drawio_required_once_used(self):
        path = make_repo()
        open(os.path.join(os.path.dirname(path), "other.drawio"), "w").close()
        self.assertTrue(any(".drawio missing" in p for p in cf.check(path)))


class Twin(unittest.TestCase):
    def test_contains_elements_relations_and_sources(self):
        md = dt.describe(FIG, 1, "spec.json", "abc")
        self.assertIn("spec-hash: abc", md)
        self.assertIn("`src/app`", md)
        self.assertIn("A (`a`) -> B (`b`): calls", md)

    def test_sequence_figure(self):
        fig = {"id": "s", "title": "S", "type": "sequence",
               "participants": [{"id": "u", "title": "User"}, {"id": "s", "title": "Svc"}],
               "messages": [["u", "s", "login"]]}
        self.assertIn("1. User (`u`) -> Svc (`s`): login", dt.describe(fig, 2, "x.json", "h"))


if __name__ == "__main__":
    unittest.main()
