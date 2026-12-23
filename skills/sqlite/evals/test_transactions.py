import sqlite3
from unittest.mock import patch

from examples import Fixture, function

write = function("transactions", "write")


class Transactions(Fixture):
    def setUp(self):
        super().setUp()
        self.db.execute("CREATE TABLE t(id INTEGER PRIMARY KEY)")
        self.other = self.connect()

    def test_writer_retries_after_release(self):
        self.db.execute("BEGIN IMMEDIATE")
        self.other.execute("PRAGMA busy_timeout=123")
        with patch("time.sleep", side_effect=lambda delay: self.db.rollback()) as wait:
            self.assertEqual(
                write(
                    self.other,
                    lambda c: c.execute("INSERT INTO t DEFAULT VALUES").lastrowid,
                ),
                1,
            )
        wait.assert_called_once()
        self.assertEqual(self.other.execute("PRAGMA busy_timeout").fetchone()[0], 123)
        self.assertEqual(self.db.execute("SELECT * FROM t").fetchall(), [(1,)])

    def test_busy_preserved(self):
        self.db.execute("BEGIN IMMEDIATE")
        with self.assertRaises(sqlite3.OperationalError) as error:
            write(self.other, lambda c: None, attempts=1)
        self.assertEqual(error.exception.sqlite_errorcode, sqlite3.SQLITE_BUSY)
        self.assertFalse(self.other.in_transaction)

    def test_application_exception(self):
        def fail(c):
            c.execute("INSERT INTO t DEFAULT VALUES")
            raise ValueError("abort")

        with self.assertRaises(ValueError):
            write(self.db, fail)
        self.assertFalse(self.db.in_transaction)
        self.assertEqual(self.other.execute("SELECT * FROM t").fetchall(), [])

    def test_outer_transaction_preserved(self):
        self.db.execute("BEGIN")
        with self.assertRaises(ValueError):
            write(self.db, lambda c: None)
        self.assertTrue(self.db.in_transaction)

    def test_snapshot_upgrade(self):
        self.db.execute("BEGIN")
        self.db.execute("SELECT * FROM t").fetchall()
        self.other.execute("INSERT INTO t DEFAULT VALUES")
        with self.assertRaises(sqlite3.OperationalError) as error:
            self.db.execute("INSERT INTO t DEFAULT VALUES")
        self.assertEqual(error.exception.sqlite_errorcode, sqlite3.SQLITE_BUSY_SNAPSHOT)
        self.db.rollback()
        self.assertEqual(
            write(
                self.db, lambda c: c.execute("INSERT INTO t DEFAULT VALUES").lastrowid
            ),
            2,
        )

    def test_busy_deadline(self):
        self.db.execute("BEGIN IMMEDIATE")
        with (
            patch("time.monotonic", side_effect=[0, 0, 0, 2]),
            patch("time.sleep"),
            self.assertRaises(TimeoutError),
        ):
            write(self.other, lambda c: None, budget=1)
        self.assertFalse(self.other.in_transaction)

    def test_locked_statement_is_not_retried(self):
        self.db.execute("INSERT INTO t VALUES (1),(2)")
        cursor = self.db.execute("SELECT * FROM t")
        self.addCleanup(cursor.close)
        with (
            patch("time.sleep") as wait,
            self.assertRaises(sqlite3.OperationalError) as error,
        ):
            write(self.db, lambda c: c.execute("DROP TABLE t"))
        self.assertEqual(error.exception.sqlite_errorcode, sqlite3.SQLITE_LOCKED)
        wait.assert_not_called()
        self.assertFalse(self.db.in_transaction)

    def test_reader_pins_wal_until_snapshot_ends(self):
        self.db.execute("BEGIN")
        self.db.execute("SELECT * FROM t").fetchall()
        self.other.execute("INSERT INTO t DEFAULT VALUES")
        _, total, done = self.other.execute("PRAGMA wal_checkpoint(PASSIVE)").fetchone()
        self.assertGreater(total, done)
        self.db.rollback()
        _, total, done = self.other.execute("PRAGMA wal_checkpoint(PASSIVE)").fetchone()
        self.assertEqual(total, done)
