"""Validate selected SQLite invariants."""

from diagnostics import main


def options(parser):
    parser.add_argument("--table", action="append", default=[])
    parser.add_argument("--user-version", type=int)
    parser.add_argument("--foreign-keys", action="store_true")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--quick", action="store_true")
    group.add_argument("--full", action="store_true")


def report(db, path, args):
    """Check schema readability and expectations. Page and FK scans are opt-in."""
    version = db.execute("PRAGMA user_version").fetchone()[0]
    names = {
        row[0]
        for row in db.execute("SELECT name FROM sqlite_schema WHERE type='table'")
    }
    missing = sorted(set(args.table) - names)
    result = {
        "user_version": version,
        "missing_tables": missing,
        "ok": not missing and args.user_version in (None, version),
    }
    if args.quick or args.full:
        mode = "integrity_check" if args.full else "quick_check"
        result[mode] = [r[0] for r in db.execute("PRAGMA " + mode)]
        result["ok"] &= result[mode] == ["ok"]
    if args.foreign_keys:
        violations = db.execute("PRAGMA foreign_key_check").fetchmany(101)
        result["foreign_key_violations"] = [dict(r) for r in violations[:100]]
        result["truncated"] = len(violations) > 100
        result["ok"] &= not violations
    return result


if __name__ == "__main__":
    raise SystemExit(main(report, options))
