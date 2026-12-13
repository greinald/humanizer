"""Rebuild the public upload from an explicit list of reviewed files."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

root = Path(__file__).resolve().parents[1]
output = root / "dist/humanizer.zip"
output.parent.mkdir(exist_ok=True)
with ZipFile(output, "w") as archive:
    for name in ("SKILL.md", "references/checklist.md", "scripts/clean_text.py"):
        item = ZipInfo("humanizer/" + name)
        item.create_system = 3
        item.external_attr = 0o100644 << 16
        archive.writestr(item, (root / "skills/humanizer" / name).read_bytes(), ZIP_DEFLATED)
