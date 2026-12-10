"""Check that generated figures are in sync with their spec.

usage: python check_figures.py <spec.json|yaml> [<spec2> ...]

Per figure: PNG exists, text twin (<n>-<id>.md) exists and its spec-hash matches the
spec (so the figure was regenerated after the last spec change), and, if the spec folder
already holds .drawio files, the .drawio exists too. Nodes/groups may carry `"source"` (path or glob,
or a list) relative to the repo root (`"root"` in the spec, default: nearest folder with .git);
each must exist, so renamed or removed code is reported as drift. Exit code 1 on any problem.
Run it in CI or before a commit; the fix is always to regenerate, never to edit outputs.
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diagram_spec import load_spec  # noqa: E402
from diagram_text import spec_hash  # noqa: E402


def _find_root(spec, spec_path):
    base = os.path.dirname(os.path.abspath(spec_path))
    if spec.get("root"):
        return os.path.normpath(os.path.join(base, spec["root"]))
    d = base
    while True:
        if os.path.exists(os.path.join(d, ".git")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return base
        d = parent


def check_sources(spec, spec_path):
    """Every `source` path of a node/group must exist in the repo (drift guard against code)."""
    root = _find_root(spec, spec_path)
    problems = []
    for fig in spec["figures"]:
        for item in fig.get("nodes", []) + fig.get("groups", []):
            src = item.get("source") or []
            for s in ([src] if isinstance(src, str) else src):
                if not glob.glob(os.path.join(root, s)):
                    problems.append("%s/%s: source %r not found under %s (renamed or removed? update the spec)"
                                    % (fig["id"], item["id"], s, root))
    return problems


def check(spec_path):
    spec = load_spec(spec_path)
    out_dir = os.path.join(os.path.dirname(os.path.abspath(spec_path)), spec.get("out", "."))
    uses_drawio = any(f.endswith(".drawio") for f in os.listdir(out_dir)) if os.path.isdir(out_dir) else False
    problems = check_sources(spec, spec_path)
    for number, fig in enumerate(spec["figures"], 1):
        base = os.path.join(out_dir, "%d-%s" % (number, fig["id"]))
        name = os.path.basename(base)
        if not os.path.exists(base + ".png"):
            problems.append("%s: PNG missing" % name)
        if uses_drawio and not os.path.exists(base + ".drawio"):
            problems.append("%s: .drawio missing" % name)
        if not os.path.exists(base + ".md"):
            problems.append("%s: text twin missing (run with --describe)" % name)
            continue
        with open(base + ".md", encoding="utf-8") as fh:
            m = re.search(r"spec-hash: (\w+)", fh.read(200))
        if not m or m.group(1) != spec_hash(fig):
            problems.append("%s: stale, spec changed since last render" % name)
    return problems


def main(argv):
    if not argv:
        raise SystemExit(__doc__)
    bad = 0
    for path in argv:
        for p in check(path):
            print("%s: %s" % (path, p))
            bad += 1
    print("figures in sync" if not bad else "%d problem(s): regenerate with diagram_spec.py --describe" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
