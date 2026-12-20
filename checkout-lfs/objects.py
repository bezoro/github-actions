"""Check an ephemeral runner's restored LFS objects against the committed OIDs."""
import hashlib
import sys
from pathlib import Path

root = Path(".git/lfs/objects")
wanted = set(Path(sys.argv[1]).read_text().splitlines())
verify = "--verify" in sys.argv
if root.is_symlink():
    raise SystemExit("Unexpected link in LFS store")
for path in root.rglob("*"):
    if path.is_symlink():
        raise SystemExit("Unexpected link in LFS store")
    if not path.is_file():
        continue
    oid = path.name
    if oid in wanted and path == root / oid[:2] / oid[2:4] / oid:
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
        if digest.hexdigest() == oid:
            wanted.remove(oid)
            continue
    if not verify:
        path.unlink()
print(f"LFS objects missing: {len(wanted)}")
if verify and wanted:
    raise SystemExit("Incomplete LFS checkout")
