"""Read SQLite catalog and report possible indexing issues."""

import sqlite3
from itertools import combinations
from pathlib import Path

from diagnostics import indexes, main


def review(db, name):
    keys = {}
    for row in db.execute(
        "SELECT * FROM pragma_foreign_key_list(?) ORDER BY id,seq", (name,)
    ):
        keys.setdefault(row["id"], []).append(row["from"])
    items = indexes(db, name)
    pk = [
        r[0]
        for r in db.execute(
            "SELECT name FROM pragma_table_info(?) WHERE pk>0 ORDER BY pk", (name,)
        )
    ]
    paths = [pk] + [i["columns"] for i in items if not i["partial"]]
    uncovered = [
        cols
        for cols in keys.values()
        if not any(set(path[: len(cols)]) == set(cols) for path in paths)
    ]
    candidates = {}
    for item in items:
        if item["partial"] or None in item["columns"]:
            continue
        candidates[item["name"]] = [
            tuple(r)
            for r in db.execute(
                'SELECT name,coll, "desc" FROM pragma_index_xinfo(?) WHERE key=1 ORDER BY seqno',
                (item["name"],),
            )
        ]
    overlap = []
    for left, right in combinations(
        sorted(candidates, key=lambda k: len(candidates[k])), 2
    ):
        if candidates[left] == candidates[right][: len(candidates[left])]:
            overlap.append([left, right])
    return {
        "indexes": items,
        "possibly_unindexed_child_keys": uncovered,
        "overlapping_prefixes": overlap,
    }


def report(db, path, args):
    """Inspect metadata. --dbstat also walks database pages."""
    wal = Path(str(path) + "-wal")
    data = {
        "sqlite_version": sqlite3.sqlite_version,
        "source_id": db.execute("SELECT sqlite_source_id()").fetchone()[0],
        "compile_options": [r[0] for r in db.execute("PRAGMA compile_options")],
        "file_bytes": path.stat().st_size,
        "wal_bytes": wal.stat().st_size if wal.exists() else 0,
        "database": {
            key: db.execute("PRAGMA " + key).fetchone()[0]
            for key in (
                "page_size",
                "page_count",
                "freelist_count",
                "journal_mode",
                "user_version",
            )
        },
        "schema": [
            dict(r)
            for r in db.execute(
                "SELECT type,name,tbl_name,sql FROM sqlite_schema ORDER BY name"
            )
        ],
        "tables": {
            r[0]: review(db, r[0])
            for r in db.execute(
                "SELECT name FROM pragma_table_list WHERE schema='main' AND type='table' AND substr(name,1,7)!='sqlite_'"
            )
        },
    }
    if args.dbstat:
        if db.execute(
            "SELECT 1 FROM sqlite_schema WHERE name='dbstat' COLLATE NOCASE"
        ).fetchone():
            raise ValueError("schema object shadows dbstat")
        try:
            data["object_bytes"] = dict(
                db.execute(
                    "SELECT name,sum(pgsize) FROM dbstat GROUP BY name"
                ).fetchall()
            )
        except sqlite3.OperationalError as exc:
            if "no such table: dbstat" not in str(exc):
                raise
            data["dbstat_unavailable"] = True
    return data


if __name__ == "__main__":
    raise SystemExit(
        main(report, lambda p: p.add_argument("--dbstat", action="store_true"))
    )
