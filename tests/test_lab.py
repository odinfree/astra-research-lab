import contextlib
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import install


ROOT = Path(__file__).resolve().parents[1]
CUBES = ROOT / "examples" / "cubes"
AVERAGE = ROOT / "examples" / "average"
MANIFEST = ROOT / "skills" / "astra-research-lab" / "scripts" / "manifest.py"


def invoke(script, *args, cwd=None, stdin=None):
    return subprocess.run([sys.executable, str(script), *args], cwd=cwd,
                          input=stdin, text=True, capture_output=True)


class ExampleTests(unittest.TestCase):
    def test_generated_table(self):
        generated = invoke(CUBES / "generate.py")
        self.assertEqual(generated.returncode, 0, generated.stderr)
        replay = invoke(CUBES / "replay.py", stdin=generated.stdout)
        self.assertEqual(replay.returncode, 0, replay.stderr)

    def test_negative_controls(self):
        correct = [pow(x, 3, 7) for x in range(7)]
        swapped = correct.copy()
        swapped[0], swapped[1] = swapped[1], swapped[0]
        for bad in (swapped, correct[:-1], correct + [0],
                    [False] + correct[1:], [0.0] + correct[1:]):
            with self.subTest(bad=bad):
                replay = invoke(CUBES / "replay.py", stdin=json.dumps(bad))
                self.assertNotEqual(replay.returncode, 0)


class ExactRewriteTests(unittest.TestCase):
    def test_rewrite_matches_reference_on_every_input(self):
        table = invoke(AVERAGE / "generate.py")
        self.assertEqual(table.returncode, 0, table.stderr)
        replay = invoke(AVERAGE / "replay.py", stdin=table.stdout)
        self.assertEqual(replay.returncode, 0, replay.stderr)
        self.assertIn("65536/65536", replay.stdout)

    def test_tie_bug_is_caught_with_smallest_witness(self):
        table = invoke(AVERAGE / "generate.py", "--floor")
        replay = invoke(AVERAGE / "replay.py", stdin=table.stdout)
        self.assertNotEqual(replay.returncode, 0)
        self.assertIn("a=0 b=1", replay.stderr)

    def test_unused_path_is_reported(self):
        table = invoke(AVERAGE / "generate.py", "--fallback")
        replay = invoke(AVERAGE / "replay.py", stdin=table.stdout)
        self.assertNotEqual(replay.returncode, 0)
        self.assertIn("never ran", replay.stderr)

    def test_partial_rewrite_cannot_claim_full_coverage(self):
        data = json.loads(invoke(AVERAGE / "generate.py").stdout)
        for count in (1, 65535):
            with self.subTest(rewrites=count):
                data["path"] = ["rewrite"] * count + ["fallback"] * (65536 - count)
                replay = invoke(AVERAGE / "replay.py", stdin=json.dumps(data))
                self.assertEqual(replay.returncode, 1, replay.stdout)
                self.assertIn(f"{count}/65536", replay.stderr)

    def test_every_path_label_must_be_valid(self):
        data = json.loads(invoke(AVERAGE / "generate.py").stdout)
        for label in ("unknown", None, False):
            with self.subTest(label=label):
                data["path"][258] = label
                replay = invoke(AVERAGE / "replay.py", stdin=json.dumps(data))
                self.assertEqual(replay.returncode, 1, replay.stdout)
                self.assertIn("a=1 b=2", replay.stderr)
                self.assertIn("invalid path", replay.stderr)


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.work = self.root / "project"
        self.work.mkdir()
        self.artifact = self.work / "artifact"
        self.artifact.write_bytes(b"original")
        self.links = list(install.targets(self.root, self.root / ".codex"))

    def manifest(self, *args, ok=True):
        proc = invoke(MANIFEST, *args, cwd=self.work)
        self.assertEqual(proc.returncode, 0 if ok else 1, proc.stderr)

    def test_replay_is_bound_to_files_and_digest(self):
        self.manifest("freeze", "files.json", "artifact")
        saved = (self.work / "files.json").read_bytes()
        digest = hashlib.sha256(saved).hexdigest()
        self.manifest("check", "files.json", "--sha256", digest)
        self.manifest("check", "files.json", "--sha256", "", ok=False)
        self.artifact.write_bytes(b"changed")
        self.manifest("check", "files.json", "--sha256", digest, ok=False)
        self.manifest("freeze", "files.json", "artifact", ok=False)
        self.assertEqual((self.work / "files.json").read_bytes(), saved)
        self.manifest("freeze", "new.json", "artifact")
        self.manifest("check", "new.json", "--sha256", digest, ok=False)
        self.manifest("check", "new.json", ok=False)
        proc = invoke(MANIFEST, "check", "new.json", "--unbound", cwd=self.work)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(proc.stdout.startswith("check UNBOUND"), proc.stdout)
        self.manifest("check", "new.json", "--unbound", "--sha256", digest, ok=False)
        self.artifact.unlink()
        self.manifest("check", "new.json", "--unbound", ok=False)

    def test_reject_escape_and_duplicates(self):
        outside = self.root / "outside"
        outside.write_bytes(b"other")
        (self.work / "link").symlink_to(outside)
        for paths in (("link",), ("../outside",), (str(outside),), ("artifact", "artifact")):
            self.manifest("freeze", "files.json", *paths, ok=False)
        for raw in ('{}', '{"artifact":"a","artifact":"b"}', 'invalid'):
            (self.work / "bad.json").write_text(raw, encoding="utf-8")
            self.manifest("check", "bad.json", "--unbound", ok=False)

    def test_install_repeat_remove_preserves_unrelated_file(self):
        with contextlib.redirect_stdout(io.StringIO()):
            install.install(self.links)
            install.install(self.links)
            for source, dest in self.links:
                self.assertTrue(dest.is_symlink())
                self.assertTrue(dest.samefile(source))
            keep = self.links[-1][1]
            keep.unlink()
            keep.write_bytes(b"local")
            install.install(self.links, remove=True)
            self.assertEqual(keep.read_bytes(), b"local")
            self.assertTrue(all(not path.is_symlink() for _, path in self.links))

    def test_conflict_fails_before_linking(self):
        keep = self.links[-1][1]
        keep.parent.mkdir(parents=True)
        keep.write_bytes(b"local")
        with self.assertRaises(ValueError):
            install.install(self.links)
        self.assertEqual(keep.read_bytes(), b"local")
        self.assertFalse(any(dest.is_symlink() for _, dest in self.links))
