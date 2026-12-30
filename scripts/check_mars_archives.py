"""Compare standalone Mars archives with the files in a Git tree."""

import io
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def git(*args: str) -> bytes:
    return subprocess.check_output(["git", *args], cwd=ROOT)


def check(tree: str, name: str) -> None:
    source = f"{tree}:skills/{name}"
    prefix = name + "/"
    files = git("ls-tree", "-r", "-z", "--name-only", source).decode().split("\0")
    expected = {prefix + path for path in files if path}
    data = git("archive", "--format=zip", "--prefix=" + prefix, source)
    with ZipFile(io.BytesIO(data)) as archive:
        actual = [p for p in archive.namelist() if not p.endswith("/")]
        if sorted(actual) != sorted(expected) or archive.testzip():
            raise ValueError(f"Incomplete standalone archive for {name}")
        for entry in actual:
            if archive.read(entry) != (ROOT / "skills" / entry).read_bytes():
                raise ValueError(f"Archive content differs for {entry}")
    print(f"{name}: {len(expected)} files verified")


if __name__ == "__main__":
    tree = sys.argv[1] if len(sys.argv) > 1 else "HEAD"
    check(tree, "mars")
    for path in sorted((ROOT / "skills").glob("principle-*/SKILL.md")):
        check(tree, path.parent.name)
