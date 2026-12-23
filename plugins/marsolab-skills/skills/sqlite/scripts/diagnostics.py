"""Shared CLI for local SQLite reports. Never open a writable database."""

import argparse
import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path


def main(report, configure=None):
    parser = argparse.ArgumentParser(description=report.__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument(
        "--json", action="store_true", help="Compact JSON for automation"
    )
    if configure:
        configure(parser)
    args = parser.parse_args()
    try:
        if sqlite3.sqlite_version_info < (3, 38, 0):
            raise ValueError("diagnostics require SQLite 3.38+")
        path = args.database.resolve(strict=True)
        if not path.is_file():
            raise ValueError("expected a regular database file")
        with closing(
            sqlite3.connect(
                path.as_uri() + "?mode=ro", uri=True, timeout=1, isolation_level=None
            )
        ) as db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA query_only=ON")
            db.execute("PRAGMA trusted_schema=OFF")
            db.execute("BEGIN")
            if not db.execute("PRAGMA page_count").fetchone()[0]:
                raise ValueError("empty file without a SQLite header")
            result = report(db, path, args)
        print(json.dumps(result, indent=None if args.json else 2))
        return 0 if result.get("ok", True) else 1
    except (OSError, sqlite3.Error, ValueError, OverflowError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        return 2


def indexes(db, table):
    return [
        dict(
            row,
            columns=[
                col["name"]
                for col in db.execute(
                    "SELECT name FROM pragma_index_info(?) ORDER BY seqno",
                    (row["name"],),
                )
            ],
        )
        for row in db.execute("SELECT * FROM pragma_index_list(?)", (table,))
    ]
