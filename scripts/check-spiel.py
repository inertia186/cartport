"""Check the SPIEL showcase and exercise packers on disposable cartridge copies."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import feynjong_deals
import oscillarium_exhibits
import spiel


class ShowcaseTests(unittest.TestCase):
    def test_displayed_sources_match_installed_demos(self):
        snapshots = Path(__file__).resolve().parents[1] / "src" / "spiel"
        with tempfile.TemporaryDirectory() as tmp:
            stories = set()
            for demo in ("ride", "station", "lamp"):
                folder = Path(tmp) / demo
                subprocess.run([sys.executable, "-m", "spiel", "example", demo, folder],
                               check=True, timeout=10)
                for source in folder.glob("*.spiel"):
                    if source.name.endswith(".lives.spiel"):
                        continue
                    stories.add(source.name)
                    self.assertEqual(source.read_bytes(), (snapshots / source.name).read_bytes(), source.name)
            self.assertEqual(stories, {file.name for file in snapshots.glob("*.spiel")})


class PackTestCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.cart = root / "pico8" / self.packer.cart.parent.name / self.packer.cart.name
        self.cart.parent.mkdir(parents=True)
        self.program = self.cart.with_suffix(".spiel")
        for name in (self.cart.name, self.program.name, *self.assets):
            shutil.copyfile(self.packer.cart.with_name(name), self.cart.with_name(name))
        self.driver = root / "scripts" / Path(self.packer.__file__).name
        self.driver.parent.mkdir()
        shutil.copyfile(self.packer.__file__, self.driver)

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


class PackTests(PackTestCase):
    packer = feynjong_deals
    assets = ("deals.json",)

    def setUp(self):
        super().setUp()
        self.asset = self.cart.with_name("deals.json")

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


class ExhibitTests(PackTestCase):
    packer = oscillarium_exhibits
    assets = ("waves.json", "puzzles.json")

    def test_rebuild_both_tables(self):
        original = self.cart.read_bytes()
        self.build("--check")
        stale = original.replace(b'n="low"', b'n="old"').replace(b'ans={1,2}', b'ans={2,3}')
        self.cart.write_bytes(stale)
        self.build("--check", error="stale SPIEL data")
        self.build()
        self.assertEqual(self.cart.read_bytes(), original)
        self.build("--check")

    def test_named_pairs_follow_card_order(self):
        waves = self.cart.with_name("waves.json")
        cards = json.loads(waves.read_bytes())
        cards.reverse()
        waves.with_name("cards.json").write_text(json.dumps(cards))
        self.program.write_text('pack "puzzles.json" as puzzles\npack "cards.json" as waves\n')
        self.build()
        self.assertIn('id=8,n="low"', self.cart.read_text())
        self.assertIn('name="wiggle",ans={8,7}', self.cart.read_text())

    def test_invalid_exhibits_leave_cart_untouched(self):
        self.cart.write_bytes(self.cart.read_bytes().replace(b'n="low"', b'n="old"'))
        for file, change, error in (
            ("waves.json", {"name": "high"}, "duplicate name"),
            ("waves.json", {"amplitude": 19}, "amplitude"),
            ("waves.json", {"frequency": True}, "frequency"),
            ("waves.json", {"phase": 1}, "phase"),
            ("puzzles.json", {"pair": ["low", "low"]}, "different waves"),
            ("puzzles.json", {"pair": ["low", "gone"]}, "wiggle: unknown wave 'gone'"),
            ("puzzles.json", {"say": "bad\nline"}, "docent line"),
        ):
            with self.subTest(change=change):
                asset = self.cart.with_name(file)
                original = asset.read_bytes()
                rows = json.loads(original)
                rows[0].update(change)
                asset.write_text(json.dumps(rows))
                self.build(error=error)
                asset.write_bytes(original)
        self.program.write_text('pack "waves.json" as waves\n')
        self.build(error="missing pack output: puzzles")


if __name__ == "__main__":
    unittest.main()
