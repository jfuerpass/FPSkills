"""Regression check: every example spec must validate and lay out without warnings or routing fallbacks.

Run: python test_examples.py   (no browser needed; exit code != 0 on problems)
"""
import glob
import os
import sys
import time

import diagram_route
import diagram_spec as ds

EXAMPLES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples", "*.json")


def synthetic(n):
    """Large grid figure (n nodes in rows of 8, each linked to its neighbour and the node below)."""
    nodes = [{"id": "n%d" % i, "title": "Node %d" % i, "col": (i % 8) * 1.5, "row": (i // 8) * 1.5} for i in range(n)]
    edges = [{"from": "n%d" % i, "to": "n%d" % (i + 1)} for i in range(n - 1) if (i + 1) % 8]
    edges += [{"from": "n%d" % i, "to": "n%d" % (i + 8)} for i in range(n - 8)]
    return {"id": "big", "title": "big", "layout": "grid", "nodes": nodes, "edges": edges}


def main():
    failed = 0
    for path in sorted(glob.glob(EXAMPLES)):
        for fig in ds.load_spec(path)["figures"]:
            del diagram_route.WARNINGS[:]
            ds.validate(fig)
            ds.build_svg(fig)
            status = "ok" if not diagram_route.WARNINGS else "WARNINGS"
            failed += bool(diagram_route.WARNINGS)
            print("%-8s %s/%s" % (status, os.path.basename(path), fig["id"]))
    for n in (40, 100):
        del diagram_route.WARNINGS[:]
        fig, t = synthetic(n), time.time()
        ds.validate(fig)
        ds.build_svg(fig)
        print("%-8s synthetic %d nodes: %.1fs, %d warnings" % ("info", n, time.time() - t, len(diagram_route.WARNINGS)))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
