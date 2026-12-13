"""Audit and clean UTF-8 prose offline. No source text in diagnostics."""
import argparse
import json
import re
import sys
import unicodedata as ud
from collections import Counter
from pathlib import Path


def tags(s):
    return "".join(chr(0xE0000 + ord(c)) for c in s) + "\U000E007F"


FLAGS = tuple("🏴" + tags(country) for country in ("gbeng", "gbsct", "gbwls"))
BIDI = frozenset("\u061c\u200e\u200f\u202a\u202b\u202c\u202d\u202e"
                 "\u2066\u2067\u2068\u2069")
BLANKS = frozenset("\u115f\u1160\u3164\uffa0\u2800")
BREAKS = frozenset("\v\f\x85\u2028\u2029")
# These are conveniences for common Markdown, not a document parser.
PROTECTED = re.compile(
    r"(?m)^[ \t]{0,3}(?P<fence>\x60{3,}|~{3,})[^\n]*\n"
    r"(?s:.*?)(?:^[ \t]{0,3}(?P=fence)[\x60~]*[ \t]*\r?$|\Z)"
    r"|(?P<ticks>\x60+)[^\r\n]*?(?P=ticks)"
    r"|\{\{[^{}\r\n]*\}\}|(?:https?://|mailto:|www\.)[^\s<>]+"
)
FLAG_PATTERN = re.compile("|".join(FLAGS))


def pictograph(c):
    return bool(c) and (0x1F000 <= ord(c) <= 0x1FAFF or
                        0x2300 <= ord(c) <= 0x2BFF or c in "©®™↔↕↖↗↘↙〰〽㊗㊙")


def shaping(c):
    return bool(c) and c not in BIDI and (ud.bidirectional(c) in ("AL", "R") or
                        0x0900 <= ord(c) <= 0x109F or
                        0x1700 <= ord(c) <= 0x1CFF and ud.category(c) != "Cf" or
                        0xA800 <= ord(c) <= 0xABFF or
                        0x11000 <= ord(c) <= 0x11FFF)


def ideograph(c):
    return ud.name(c, "").startswith(("CJK", "MONGOLIAN", "TANGUT", "NUSHU"))


def replacement(c, left, right, strict, rtl):
    """Return None for ordinary characters, unchanged c for review."""
    n = ord(c)
    if c in " \t\r\n":
        return None
    if c in BREAKS:
        return "\n"
    category = ud.category(c)
    if 0xFDD0 <= n <= 0xFDEF or n & 0xFFFF in (0xFFFE, 0xFFFF):
        return ""
    if category == "Zs":
        return " "
    if c in BLANKS:
        return " " if strict or c == "\u2800" and not any(
            x and 0x2800 <= ord(x) <= 0x28FF for x in (left, right)) else c
    if c in "\u200c\u200d":
        if not strict and (shaping(left) or shaping(right) or
                           c == "\u200d" and pictograph(right) and
                           (pictograph(left) or left == "\ufe0f")):
            return c
        return ""
    if 0xFE00 <= n <= 0xFE0F or 0xE0100 <= n <= 0xE01EF:
        if not strict and (ideograph(left) or
                           n <= 0xFE0F and ud.category(left or " ")[0] in "SP" or
                           c in "\ufe0e\ufe0f" and (pictograph(left) or
                           left and left in "#*0123456789" and right == "\u20e3")):
            return c
        return ""
    if c in BIDI:
        return c if not strict and rtl and c not in "\u202d\u202e" else ""
    if c == "\u034f" or 0x180B <= n <= 0x180F:
        return c if not strict and (ud.combining(right or " ") or
                                    ud.name(left, "").startswith("MONGOLIAN")) else ""
    if 0xE0000 <= n <= 0xE0FFF or category == "Cc" or c in "\u2065\ufff9\ufffa\ufffb":
        return ""
    if category == "Cf":
        if not strict and (c in "\u2061\u2062\u2063\u2064" and (left.isdigit() or right.isdigit() or right == "(" or ud.category(left or " ") == "Sm") or
                           c == "\u200b" and (shaping(left) or shaping(right)) or
                           n >= 0x600 and n < 0x1800 or 0x11000 <= n < 0x1D000):
            return c
        return ""
    if category == "Co" or c == "\ufffd":
        return c
    return None


def clean(text, strict=False, plain=False, watermark=None):
    """Return edited text and counts by action and code point."""
    counts = Counter()

    def record(action, c):
        counts[f"{action} U+{ord(c):04X} {ud.name(c, ud.category(c))}"] += 1

    def segment(s, protected=False):
        result = []
        rtl = any(ch.isalpha() and ud.bidirectional(ch) in ("AL", "R") for ch in s)
        embeddings = []
        flag_end = 0
        for i, c in enumerate(s):
            if c == "🏴" and not strict:
                flag = FLAG_PATTERN.match(s, i)
                if flag:
                    flag_end = flag.end()
            left = result[-1] if result else ""
            right = s[i+1:i+2]
            new = replacement(c, left, right, strict, rtl)
            if c in "\u202a\u202b\u202d\u202e":
                embeddings.append(bool(new))
            elif c == "\u202c" and not (embeddings and embeddings.pop()):
                new = ""
            elif c in "\r\n":
                embeddings.clear()
            if new is None:
                result.append(c)
            elif protected or i < flag_end or new == c:
                record("protected" if protected else "review", c)
                result.append(c)
            else:
                record("replace" if new else "remove", c)
                if new:
                    result.append(new)
        return "".join(result)

    chunks = []
    start = 0
    if not plain:
        for match in PROTECTED.finditer(text):
            chunks.extend((segment(text[start:match.start()]), segment(match[0], True)))
            start = match.end()
    chunks.append(segment(text[start:]))
    result = "".join(chunks)
    if watermark:
        # Match complete, exact lines only. Never infer a watermark from phrasing.
        if not plain:
            raise ValueError("line removal requires plain text")
        lines = []
        for line in result.splitlines(keepends=True):
            if line.rstrip("\r\n") == watermark:
                counts["remove exact watermark line"] += 1
            else:
                lines.append(line)
        result = "".join(lines)
    return result, dict(sorted(counts.items()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path, help="UTF-8 file (default stdin)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="audit only, exit 1 if edits pending")
    mode.add_argument("-o", "--output", type=Path, help="create a new file exclusively")
    parser.add_argument("--strict", action="store_true", help="also strip meaningful formatting")
    parser.add_argument("--plain", action="store_true", help="process code, links and templates too")
    parser.add_argument("--watermark-line", help="remove this exact standalone line in --plain mode")
    parser.add_argument("--report", action="store_true", help="JSON counts on stderr")
    args = parser.parse_args()
    if args.watermark_line is not None and (not args.plain or not args.watermark_line.strip()
            or len(args.watermark_line.splitlines(True)) != 1
            or args.watermark_line.endswith(("\r", "\n"))):
        parser.error("--watermark-line needs one nonempty line and --plain")
    try:
        raw = args.input.read_bytes() if args.input else sys.stdin.buffer.read()
        text = raw.decode("utf-8")
        if raw.startswith((b"PK\x03\x04", b"%PDF-")) or (len(raw) >= 8 and
                (raw[::2].count(0) >= len(raw)/3 or raw[1::2].count(0) >= len(raw)/3)):
            parser.error("expected UTF-8 prose, check for binary or UTF-16 input")
        output, counts = clean(text, strict=args.strict, plain=args.plain, watermark=args.watermark_line)
        if args.report or args.check:
            print(json.dumps({"changed": output != text, "counts": counts},
                             sort_keys=True), file=sys.stderr)
        if args.check:
            return int(output != text)
        if args.output:
            with args.output.open("xb") as dest:
                dest.write(output.encode("utf-8"))
        else:
            sys.stdout.buffer.write(output.encode("utf-8"))
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    sys.exit(main())
