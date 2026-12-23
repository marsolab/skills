import sqlite3
from contextlib import closing

from examples import Fixture, function

migrate = function("migrations", "migrate")
snapshot = function("backup-and-recovery", "snapshot")


class Migration(Fixture):
    def setUp(self):
        super().setUp()
        self.db.executescript("""
        CREATE TABLE accounts(id INTEGER PRIMARY KEY,balance);
        CREATE INDEX by_balance ON accounts(balance);
        CREATE TABLE entries(account REFERENCES accounts(id));
        INSERT INTO accounts VALUES(1,100);
        INSERT INTO entries VALUES(1);
        PRAGMA user_version=1;
        """)

    def check_state(self, version):
        self.assertEqual(self.db.execute("PRAGMA foreign_keys").fetchone(), (1,))
        self.assertEqual(self.db.execute("PRAGMA user_version").fetchone(), (version,))
        self.assertFalse(self.db.in_transaction)
        self.assertEqual(
            self.db.execute(
                "SELECT name FROM pragma_index_list('accounts')"
            ).fetchone(),
            ("by_balance",),
        )
        self.assertEqual(
            self.db.execute(
                "SELECT strict FROM pragma_table_list WHERE name='accounts'"
            ).fetchone(),
            (version - 1,),
        )

    def test_restore(self):
        migrate(self.db)
        self.check_state(2)
        target = self.path.with_name("snapshot.db")
        snapshot(self.db, target)
        with self.assertRaises(FileExistsError):
            snapshot(self.db, target)
        self.db.execute("UPDATE accounts SET balance=0")
        with closing(sqlite3.connect(target)) as restored:
            self.assertEqual(
                restored.execute(
                    "SELECT balance FROM accounts JOIN entries ON id=account"
                ).fetchall(),
                [(100,)],
            )
            self.assertEqual(restored.execute("PRAGMA user_version").fetchone(), (2,))

    def test_orphan_rolls_back(self):
        self.db.executescript(
            "PRAGMA foreign_keys=OFF;INSERT INTO entries VALUES(2);PRAGMA foreign_keys=ON;"
        )
        with self.assertRaises(ValueError):
            migrate(self.db)
        self.check_state(1)

    def test_conversion_rolls_back(self):
        self.db.execute("UPDATE accounts SET balance='oops'")
        with self.assertRaises(sqlite3.IntegrityError):
            migrate(self.db)
        self.check_state(1)
        self.assertEqual(
            self.db.execute("SELECT balance FROM accounts").fetchone(), ("oops",)
        )
