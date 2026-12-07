"""Regression tests for the diagram engine and the draw.io export (standard library only, plus Pillow
for the screenshot-size test).

    python -m unittest discover tests
"""
import json
import os
import sys
import tempfile
import unittest
import xml.dom.minidom

SKILLS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills")
sys.path[:0] = [os.path.join(SKILLS, "architecture-diagrams", "scripts"),
                os.path.join(SKILLS, "architecture-drawio", "scripts")]

import diagram_drawio as dd  # noqa: E402
import diagram_spec as ds  # noqa: E402


def sequence(messages, **extra):
    return dict({"id": "s", "type": "sequence", "title": "t",
                 "participants": [{"id": "a", "title": "A"}, {"id": "b", "title": "B"}],
                 "messages": messages}, **extra)


def architecture(props):
    return {"id": "x", "title": "t", "nodes": [{"id": "a", "title": "A", "props": props}]}


def export(fig):
    build = dd.sequence_page if fig.get("type") == "sequence" else dd.architecture_page
    page, w, h = build(fig, 1, dd.Palette("slate"), "Helvetica")
    return xml.dom.minidom.parseString(page.xml("n", w, h, "#FFFFFF")), w


class SequenceExport(unittest.TestCase):
    def test_caption_is_exported(self):
        doc, _ = export(sequence([["a", "b", "go"]], caption="CAPTION_X"))
        self.assertIn("CAPTION_X", doc.toxml())

    def test_self_call_is_a_visible_loop_inside_the_page(self):
        doc, width = export(sequence([["b", "b", "recompute the whole order total"]]))
        loops = [g for g in doc.getElementsByTagName("mxGeometry") if g.getElementsByTagName("Array")]
        self.assertEqual(len(loops), 1)
        xs = {p.getAttribute("x") for p in loops[0].getElementsByTagName("mxPoint")}
        self.assertGreater(len(xs), 1)
        label = next(c for c in doc.getElementsByTagName("mxCell") if "recompute" in c.getAttribute("value"))
        g = label.getElementsByTagName("mxGeometry")[0]
        self.assertLessEqual(float(g.getAttribute("x")) + float(g.getAttribute("width")), width)


class Validation(unittest.TestCase):
    def test_unbalanced_frames(self):
        for messages in ([["end"]], [["else", "x"]], [["alt", "x"], ["a", "b", "go"]]):
            with self.subTest(messages=messages), self.assertRaises(ValueError):
                ds.validate(sequence(messages))

    def test_balanced_frames(self):
        ds.validate(sequence([["alt", "x"], ["a", "b", "go"], ["else", "y"], ["end"]]))

    def test_props_that_would_break_the_xml(self):
        for props in ({"id": "1"}, {"label": "x"}, {"1st": "x"}, {"a-b": "1", "a_b": "2"}):
            with self.subTest(props=props), self.assertRaises(ValueError):
                ds.validate(architecture(props))

    def test_normal_props_are_exported(self):
        doc, _ = export(architecture({"type": "Application", "externalId": "A-1"}))
        self.assertEqual(doc.getElementsByTagName("object")[0].getAttribute("externalId"), "A-1")


class Theme(unittest.TestCase):
    def test_command_line_beats_figure_beats_spec(self):
        spec = {"theme": "paper", "figures": [dict(architecture({}), theme="midnight")]}
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "s.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(spec, f)
            for args, expected in (([], "midnight"), (["--theme", "slate"], "slate")):
                dd.main([path] + args)
                with open(os.path.join(tmp, "1-x.drawio"), encoding="utf-8") as f:
                    self.assertIn('background="%s"' % dd.Palette(expected).panel, f.read())


class Screenshot(unittest.TestCase):
    def test_window_grows_with_tall_figures(self):
        import diagram_render as dr
        self.assertEqual(dr.window_height('<svg viewBox="0 0 1400 300">'), dr.MIN_WINDOW_H)
        self.assertGreater(dr.window_height('<svg viewBox="0 0 760 2338">'), 2338 * 1400 / 760)


if __name__ == "__main__":
    unittest.main()
