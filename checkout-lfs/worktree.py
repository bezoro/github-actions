"""Hydrate only materialized pointers, without walking a partial clone's trees."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

mode, filename = sys.argv[1:]
manifest = Path(filename)
index = manifest.with_suffix(".paths.json")


def scan():
    patterns = list(filter(None, os.environ["INCLUDE"].split(",")))
    command = ["git", "ls-files", "-t", "-z", "--", *patterns]
    for record in subprocess.check_output(command).split(b"\0"):
        if not record.startswith(b"H "):
            continue
        path = Path(os.fsdecode(record[2:]))
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 1024:
            continue
        data = path.read_bytes()
        match = re.fullmatch(
            rb"version https://git-lfs.github.com/spec/v1\r?\n"
            rb"oid sha256:([a-f0-9]{64})\r?\nsize [0-9]+\r?\n?", data)
        if match:
            yield path.as_posix(), match[1].decode()


if mode == "scan":
    files = dict(scan())
    index.write_text(json.dumps(files))
    manifest.write_text("".join(oid + "\n" for oid in sorted(set(files.values()))))
else:
    files = json.loads(index.read_text())
    with tempfile.TemporaryDirectory(dir=".git") as stage:
        # A separate prefix forces smudge even for stat-clean pointer files.
        subprocess.run(
            ["git", "checkout-index", "--prefix=" + stage + "/", "-z", "--stdin"],
            input=b"".join(os.fsencode(name) + b"\0" for name in files), check=True)
        for name, oid in files.items():
            source = Path(stage) / name
            digest = hashlib.sha256()
            with source.open("rb") as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(block)
            if digest.hexdigest() != oid:
                raise SystemExit("LFS checkout did not produce the expected object")
            source.replace(name)
