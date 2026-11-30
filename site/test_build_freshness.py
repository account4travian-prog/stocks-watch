#!/usr/bin/env python3
"""Build-freshness guard for dist/worker.js (Wave 1, Release 1A).

dist/worker.js is a build artifact: build.py bakes src/ into it. This
guard rebuilds from a pristine copy of the tree in a temp dir and
requires the result to be byte-identical to the dist/worker.js on
disk, so a src change that was never rebuilt (the Wave 1 failure:
dist shipped without the current page) fails loudly instead of
deploying stale.

The temp build runs with the real HOME inherited, so the ingest-token
digest build.py bakes in resolves exactly as it did for the on-disk
dist (an apples-to-apples compare). build.py writes dist/ relative to
its own location, so the build touches only the temp tree.

Run: python3 -m unittest test_build_freshness -v
     (from ~/workspace/stocks-page)
"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# A string that exists only in the current (Wave 1) src/page.html; the
# pre-Wave-1 page baked into a stale dist does not contain it.
PAGE_MARKER = "Nov 24 launch snapshot"
T015_MARKER = 'id=\\"t015\\"'  # as it appears inside the baked PAGE JSON


def fresh_build_bytes():
    """Build dist/worker.js from a temp copy of the tree; return bytes."""
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "stocks-page"
        shutil.copytree(ROOT / "src", work / "src")
        shutil.copy2(ROOT / "build.py", work / "build.py")
        if (ROOT / "metadata.json").exists():
            shutil.copy2(ROOT / "metadata.json", work / "metadata.json")
        env = dict(os.environ)
        # Public-tree hermeticity: the shipped dist/ is built with NO
        # ingest token file (empty digest), so build under a token-free
        # HOME. (In the operator's tree this used the real HOME so the
        # baked digest matched the live token.)
        env["HOME"] = str(work)
        proc = subprocess.run([sys.executable, "build.py"], cwd=work,
                              env=env, capture_output=True, text=True)
        if proc.returncode != 0:
            raise AssertionError("temp build failed:\n" + proc.stdout
                                 + proc.stderr)
        return (work / "dist" / "worker.js").read_bytes()


class BuildFreshnessTests(unittest.TestCase):
    def test_dist_is_byte_identical_to_fresh_build(self):
        fresh = fresh_build_bytes()
        current = (ROOT / "dist" / "worker.js").read_bytes()
        if fresh != current:
            self.fail(
                "dist/worker.js is stale: a fresh build of src/ is "
                f"{len(fresh)} bytes (sha256 "
                f"{hashlib.sha256(fresh).hexdigest()[:16]}…), but the "
                f"on-disk dist is {len(current)} bytes (sha256 "
                f"{hashlib.sha256(current).hexdigest()[:16]}…). "
                "Rebuild with: python3 build.py")

    def test_fresh_build_has_no_unreplaced_placeholders(self):
        # build.py's assert used to omit __RESEARCH__; a renamed or
        # dropped placeholder would bake a literal __TOKEN__ into the
        # worker and break (or silently degrade) the deployed module.
        import re
        text = fresh_build_bytes().decode("utf-8")
        leftovers = sorted(set(re.findall(r"__[A-Z][A-Z_]+__", text)))
        self.assertEqual(leftovers, [],
                         "unreplaced build placeholders in dist: "
                         + ", ".join(leftovers))

    def test_fresh_build_carries_current_page(self):
        text = fresh_build_bytes().decode("utf-8")
        self.assertIn(PAGE_MARKER, text,
                      "fresh build does not contain the current page "
                      "marker — src/page.html regressed or build.py "
                      "stopped baking it")
        self.assertIn(T015_MARKER, text,
                      "fresh build does not contain the t015 section "
                      "— src/page.html regressed or build.py stopped "
                      "baking it")


if __name__ == "__main__":
    unittest.main()
