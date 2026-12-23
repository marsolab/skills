"""Execute trusted repository examples against temporary databases only."""

import re
import sqlite3
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def blocks(name, language="sql"):
    path = ROOT / "references" / (name + ".md")
    return re.findall(
        r"^```" + language + r"\n(.*?)^```", path.read_text(), re.MULTILINE | re.DOTALL
    )


def function(name, symbol):
    namespace = {}
    exec(blocks(name, "python")[0], namespace)  # noqa: S102 - trusted skill examples
    return namespace[symbol]


class Fixture(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "test #?.db"
        self.db = self.connect()
        self.db.execute("PRAGMA journal_mode=WAL")

    def connect(self):
        db = sqlite3.connect(self.path, isolation_level=None, timeout=0)
        self.addCleanup(db.close)
        db.execute("PRAGMA foreign_keys=ON")
        return db
