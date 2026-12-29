"""Exercise SPIEL's pack-only build against disposable copies of Feynjong."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import feynjong_deals
import spiel


class PackTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.cart = root / "pico8/feynjong/feynjong.p8"
        self.cart.parent.mkdir(parents=True)
        self.program = self.cart.with_suffix(".spiel")
        self.asset = self.cart.with_name("deals.json")
        for file in (self.cart, self.program, self.asset):
            shutil.copyfile(feynjong_deals.cart.with_name(file.name), file)
        self.driver = root / "scripts/feynjong_deals.py"
        self.driver.parent.mkdir()
        for module in (spiel, feynjong_deals):
            shutil.copyfile(module.__file__, self.driver.with_name(Path(module.__file__).name))

    def build(self, *args, error=None):
        before = self.cart.read_bytes()
        result = subprocess.run([sys.executable, "-B", self.driver, *args],
                                capture_output=True, text=True, timeout=10)
        if error is None:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error, result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(self.cart.read_bytes(), before)

    def test_rebuild_only_deals(self):
        original = self.cart.read_bytes()
        self.assertEqual(len(json.loads(self.asset.read_bytes())), 26)
        self.build("--check")
        expected = original.replace(b"-- opposite flow", b"-- keep this comment")
        stale = expected.replace(b'"opposite flow,', b'"stale,')
        self.assertNotEqual(stale, expected)
        self.cart.write_bytes(stale)
        self.build("--check", error="stale SPIEL data")
        self.build()
        self.assertEqual(self.cart.read_bytes(), expected)
        before = self.cart.stat()
        self.build()
        self.assertEqual(self.cart.stat().st_ino, before.st_ino)
        self.assertEqual(self.cart.stat().st_mtime_ns, before.st_mtime_ns)

    def test_program_selects_input(self):
        path = self.asset.with_name("new #1.json")
        path.write_text(self.asset.read_text().replace("opposite flow", "changed deal"))
        self.program.write_text('# a comment\npack "new #1.json" as deals # another\n')
        self.build()
        self.assertIn('"changed deal,', self.cart.read_text())

    def test_bad_deal(self):
        deals = json.loads(self.asset.read_text())
        deals[-1]["start"] = 0
        self.asset.write_text(json.dumps(deals))
        self.build(error="feynjong.spiel:1: deals.json as deals: deal 26:")

    def test_invalid_program_does_not_apply_first_edit(self):
        self.cart.write_bytes(self.cart.read_bytes().replace(b'"opposite flow,', b'"stale,'))
        first = self.program.read_text()
        self.asset.with_name("outside").symlink_to(self.driver)
        for line, reason in (
            ('pack "deals.json" as deals', "conflicting writes"),
            ('pack "deals.json" as missing', "unknown output"),
            ('pack "../other.json" as deals', "inside the cart"),
            ('pack "outside" as deals', "inside the cart"),
            ('pack "bad\\q" as deals', "expected pack"),
            ('  pack "deals.json" as deals', "expected pack"),
            ("room kitchen", "expected pack"),
        ):
            with self.subTest(line=line):
                self.program.write_text(first + line + "\n")
                self.build(error=reason)

    def test_boundaries(self):
        source = self.cart.read_bytes()
        for marker in (b"", b"-- end deals\n-- end deals"):
            self.cart.write_bytes(source.replace(b"-- end deals", marker))
            self.build(error="marker")
        self.cart.write_bytes(source.replace(b"}\n-- end deals", b"-- end deals"))
        self.build(error="malformed deals")

    def test_oversized_output(self):
        deals = json.loads(self.asset.read_text())
        self.asset.write_text(json.dumps(deals * 50))
        self.build(error="packed Lua exceeds")

    def test_multiple_tables(self):
        source = "__lua__\na={\n}\n-- end a\nb={\n0\n}\n-- end b\n__gfx__\n0000\n"
        other = self.program.with_name("other.spiel")
        self.program.write_text('pack "deals.json" as a\n')
        other.write_text('pack "deals.json" as b\n')
        packers = {"a": lambda path: ["1", "2"], "b": lambda path: ["3"]}
        expected = source.replace("a={\n", "a={\n1,\n2\n").replace("\n0\n", "\n3\n")
        for newline in ("\n", "\r\n"):
            result = spiel.pack_tables(source.replace("\n", newline), self.cart.parent,
                                       [self.program, other], packers)
            self.assertEqual(result, expected.replace("\n", newline))


if __name__ == "__main__":
    unittest.main()
