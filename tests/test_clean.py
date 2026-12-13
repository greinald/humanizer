import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/humanizer/scripts/clean_text.py"
sys.path.insert(0, str(SCRIPT.parent))
from clean_text import clean, tags


class Cleanup(unittest.TestCase):
    def expect(self, source, expected, **options):
        output, counts = clean(source, **options)
        self.assertEqual(output, expected)
        self.assertEqual(clean(output, **options)[0], output)
        if source != expected:
            self.assertTrue(counts)

    def test_invisibles(self):
        for c in ("\ufeff\u200b\u200c\u200d\u2060\u00ad\u034f\u180e"
                  "\u200e\u200f\u061c\u2061\u2062\u2063\u2064\u2065"
                  "\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069"
                  "\ufff9\ufffa\ufffb\ufe0f\U000e0001"):
            with self.subTest(code=hex(ord(c))):
                self.expect("he"+c+"llo", "hello")

    def test_payload(self):
        self.expect("Ja"+tags("secret")+"!"+''.join(map(chr, range(0xe0100,0xe01f0))), "Ja!")

    def test_spaces(self):
        for c in "\u00a0\u1680\u202f\u205f\u3000\u2800"+''.join(map(chr,range(0x2000,0x200b))):
            self.expect("13"+c+"Uhr", "13 Uhr")

    def test_controls(self):
        self.expect("a\x00\x07\x7f\x9fb\x85c\u2028d\u2029e", "ab\nc\nd\ne")

    def test_layout(self):
        text = "  Grüße\t€  \r\n\r\nCafe\u0301\näöüß"
        self.expect(text, text)

    def test_emoji(self):
        text = "👩🏽‍💻 👨‍👩‍👧‍👦 🏳️‍🌈 ❤️ 1️⃣ 🏴"+tags("gbeng")
        self.expect(text, text)

    def test_languages(self):
        text = "می‌روم क्‍ष ไทย\u200bไทย 字\U000e0101 \u2067שלום\u2069"
        self.expect(text, text)

    def test_strict(self):
        self.expect("a\u200d👩‍💻\u2063\u2067שלום\u2069", "a👩💻שלום", strict=True)

    def test_protected(self):
        text = "https://a.org/x\u200b \x60a\u200bb\x60 {{a\u200b}}\n~~~py\na\u200bb\n~~~\n"
        self.expect(text+"A\u200b", text+"A")
        self.expect(text, text.replace("\u200b",""), plain=True)
        self.assertIn("protected", str(clean(text)[1]))

    def test_watermark(self):
        self.expect("DRAFT\r\nA DRAFT\r\nDRA\u200bFT\nOK", "A DRAFT\r\nOK",
                    plain=True, watermark="DRAFT")

    def cli(self, data, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], input=data,
                              capture_output=True)

    def test_audit(self):
        result = self.cli("private\u200b".encode(), "--check")
        self.assertEqual(result.returncode, 1)
        self.assertTrue(json.loads(result.stderr)["changed"])
        self.assertNotIn(b"private", result.stderr)
        self.assertEqual(result.stdout, b"")
        self.assertEqual(self.cli(b"ok", "--check").returncode, 0)

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"file.txt"
            self.assertEqual(self.cli(b"ok\r\n", "-o", path).returncode, 0)
            self.assertEqual(self.cli(b"bad", "-o", path).returncode, 2)
            self.assertEqual(path.read_bytes(), b"ok\r\n")

    def test_invalid(self):
        for data in (b"\xff", b"%PDF-1.6", b"PK\x03\x04", "test".encode("utf-16-le")):
            self.assertEqual(self.cli(data).returncode, 2)

    def test_stdout(self):
        self.assertEqual(self.cli(b"\xef\xbb\xbfHello\r\n").stdout, b"Hello\r\n")

    def test_large(self):
        self.expect("x"+"\u200b"*50000+"y", "xy")
