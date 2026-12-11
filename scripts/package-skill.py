"""Build the versioned Agent Skills discovery archive."""

from pathlib import Path
from stat import S_IFREG
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent.parent
FILES = {
    "SKILL.md": 0o644,
    "EXAMPLES.md": 0o644,
    "LICENSE": 0o644,
    "scripts/paradedb-docs": 0o755,
}

# Fixed timestamps, modes, and uncompressed entries keep the digest independent
# of checkout timestamps, host platform, and compression-library versions.
with ZipFile(ROOT / "paradedb-skill.zip", "w") as archive:
    for name, mode in FILES.items():
        entry = ZipInfo(name)
        entry.create_system = 3
        entry.external_attr = (S_IFREG | mode) << 16
        archive.writestr(entry, (ROOT / name).read_bytes())
