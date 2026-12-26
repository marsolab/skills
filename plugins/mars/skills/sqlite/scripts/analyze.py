"""Explain a single read query without executing it."""

import json
import sqlite3

from diagnostics import indexes, main


def report(db, path, args):
    """Plan a SELECT or WITH query. Bind parameters with a JSON array or object."""
    params = json.loads(args.params)
    if not isinstance(params, (dict, list)) or any(
        isinstance(v, (dict, list))
        for v in (params.values() if isinstance(params, dict) else params)
    ):
        raise ValueError("expected a JSON array or object of scalar bindings")
    tables = set()

    def authorize(action, first, second, schema, source):
        if action == sqlite3.SQLITE_READ:
            if schema == "main":
                tables.add(first)
        elif action == sqlite3.SQLITE_FUNCTION:
            if second.lower() in {"load_extension", "writefile", "readfile"}:
                return sqlite3.SQLITE_DENY
        elif action not in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_RECURSIVE):
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    words = args.sql.split(None, 1)
    if not words or words[0].upper() not in {"SELECT", "WITH"}:
        raise ValueError("expected SELECT or WITH")
    db.set_authorizer(authorize)
    try:
        plan = [dict(r) for r in db.execute("EXPLAIN QUERY PLAN " + args.sql, params)]
    finally:
        db.set_authorizer(None)
    return {
        "plan": plan,
        "indexes": {name: indexes(db, name) for name in sorted(tables)},
        "scans": [r["detail"] for r in plan if r["detail"].startswith("SCAN ")],
        "temporary_trees": [r["detail"] for r in plan if "TEMP B-TREE" in r["detail"]],
    }


def options(parser):
    parser.add_argument("--sql", required=True)
    parser.add_argument("--params", default="[]")


if __name__ == "__main__":
    raise SystemExit(main(report, options))
