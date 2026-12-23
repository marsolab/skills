import json
import subprocess
import sys

from examples import ROOT, Fixture


class Tools(Fixture):
    def setUp(self):
        super().setUp()
        self.db.executescript("""
            CREATE TABLE parent(id INTEGER PRIMARY KEY);
            CREATE TABLE child(ref REFERENCES parent(id),value TEXT);
            CREATE INDEX small ON child(value);
            CREATE INDEX wide ON child(value,ref);
            PRAGMA foreign_keys=OFF;
            INSERT INTO child VALUES(99,'secret-data');
            PRAGMA user_version=3;
        """)

    def cli(self, tool, *args, status=0, path=None):
        proc = subprocess.run(
            [
                sys.executable,
                "-B",
                ROOT / "scripts" / (tool + ".py"),
                path or self.path,
                *args,
            ],
            capture_output=True,
            check=False,
            text=True,
            timeout=10,
        )
        self.assertEqual(proc.returncode, status, proc.stderr + proc.stdout)
        self.assertNotIn("secret-data", proc.stdout)
        return json.loads(proc.stderr if status == 2 else proc.stdout)

    def test_inspect(self):
        self.db.execute("BEGIN IMMEDIATE")
        data = self.cli("inspect", "--json", "--dbstat")
        child = data["tables"]["child"]
        self.assertEqual(child["possibly_unindexed_child_keys"], [["ref"]])
        self.assertEqual(child["overlapping_prefixes"], [["small", "wide"]])
        self.assertGreater(data["wal_bytes"], 0)
        if not data.get("dbstat_unavailable"):
            self.assertGreater(data["object_bytes"]["wide"], 0)
        self.db.execute("CREATE INDEX on_ref ON child(ref)")
        self.db.commit()
        self.assertFalse(
            self.cli("inspect")["tables"]["child"]["possibly_unindexed_child_keys"]
        )

    def test_analyze(self):
        plan = self.cli(
            "analyze",
            "--sql",
            "SELECT * FROM child WHERE value=:v",
            "--params",
            '{"v":"a"}',
        )
        self.assertEqual(len(plan["indexes"]["child"]), 2)
        self.assertTrue(plan["plan"])
        plan = self.cli(
            "analyze", "--sql", "SELECT * FROM child ORDER BY ref+?", "--params", "[1]"
        )
        self.assertTrue(plan["temporary_trees"])
        self.assertTrue(plan["scans"])
        self.cli("analyze", "--sql", "SELECT abs(-9223372036854775808)")

    def test_reject_writes(self):
        before = self.db.execute("PRAGMA data_version").fetchone()
        for sql in [
            "DELETE FROM child",
            "SELECT 1; DROP TABLE child",
            "WITH x AS (SELECT 1) DELETE FROM child",
            "SELECT load_extension('fake')",
            "PRAGMA user_version=0",
            "",
        ]:
            self.cli("analyze", "--sql", sql, status=2)
        self.assertEqual(self.db.execute("PRAGMA data_version").fetchone(), before)
        self.assertEqual(self.db.execute("SELECT count(*) FROM child").fetchone(), (1,))

    def test_verify(self):
        self.assertTrue(
            self.cli("verify", "--table", "child", "--user-version", "3")["ok"]
        )
        self.assertEqual(self.cli("verify", "--quick")["quick_check"], ["ok"])
        self.assertFalse(self.cli("verify", "--table", "missing", status=1)["ok"])
        self.assertFalse(self.cli("verify", "--user-version", "2", status=1)["ok"])
        result = self.cli("verify", "--full", "--foreign-keys", status=1)
        self.assertEqual(result["integrity_check"], ["ok"])
        self.assertEqual(result["foreign_key_violations"][0]["table"], "child")
        self.db.execute("INSERT INTO parent VALUES(99)")
        self.assertTrue(self.cli("verify", "--foreign-keys")["ok"])

    def test_invalid_files(self):
        other = self.path.with_name("missing.db")
        self.cli("verify", path=other, status=2)
        self.assertFalse(other.exists())
        for data in [b"", b"not a database"]:
            other.write_bytes(data)
            self.cli("inspect", path=other, status=2)
            self.assertEqual(other.read_bytes(), data)
