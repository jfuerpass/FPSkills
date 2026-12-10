"""Tests for the browser call in diagram_render (run: python test_render.py)."""
import subprocess
import sys
import time
import unittest

import diagram_render as dr


class RunBrowser(unittest.TestCase):
    def test_hanging_browser_is_killed_after_timeout(self):
        start = time.time()
        with self.assertRaises(RuntimeError) as ctx:
            dr._run_browser([sys.executable, "-c", "import time; time.sleep(60)"], timeout=2)
        self.assertLess(time.time() - start, 15)
        self.assertIn("timed out", str(ctx.exception))

    def test_child_processes_are_killed_too(self):
        import os
        import tempfile
        pid_file = os.path.join(tempfile.mkdtemp(), "child.pid")
        code = ("import subprocess,sys,time;"
                "p=subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)']);"
                "open(r'%s','w').write(str(p.pid));time.sleep(60)" % pid_file)
        with self.assertRaises(RuntimeError):
            dr._run_browser([sys.executable, "-c", code], timeout=4)
        time.sleep(1)
        with open(pid_file) as fh:
            pid = int(fh.read())
        if os.name == "nt":
            out = subprocess.run(["tasklist", "/FI", "PID eq %d" % pid], capture_output=True, text=True).stdout
            self.assertNotIn(str(pid), out)
        else:
            with self.assertRaises(ProcessLookupError):
                os.kill(pid, 0)

    def test_fast_command_succeeds(self):
        dr._run_browser([sys.executable, "-c", "pass"], timeout=10)

    def test_failing_command_raises(self):
        with self.assertRaises(RuntimeError):
            dr._run_browser([sys.executable, "-c", "import sys; sys.exit(3)"], timeout=10)

    def test_timeout_default_and_override(self):
        self.assertEqual(dr.browser_timeout(), 90)
        import os
        os.environ["DIAGRAM_TIMEOUT"] = "12"
        try:
            self.assertEqual(dr.browser_timeout(), 12)
        finally:
            del os.environ["DIAGRAM_TIMEOUT"]


if __name__ == "__main__":
    unittest.main()
