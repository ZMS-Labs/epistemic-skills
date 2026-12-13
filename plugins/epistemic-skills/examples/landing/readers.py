"""Does the invoice still calculate totals after reopening? Requires SQLite 3.31+."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import shutil
import sqlite3
import tempfile


def observe(db):
    """Compare two listings and three independent inputs on a disposable copy."""
    basic = db.execute("PRAGMA table_info(line)").fetchall()
    full = db.execute("PRAGMA table_xinfo(line)").fetchall()
    totals = []
    for quantity, price in [(3, 125), (4, 125), (3, 120)]:
        db.execute("BEGIN")
        try:
            if quantity != 3:
                db.execute("UPDATE line SET quantity = ?", (quantity,))
            if price != 125:
                db.execute("UPDATE line SET unit_cents = ?", (price,))
            # Read the row itself, independently of either column listing.
            cursor = db.execute("SELECT * FROM line")
            row, = cursor.fetchall()
            values = dict(zip((column[0] for column in cursor.description), row))
            if (values["quantity"], values["unit_cents"]) != (quantity, price):
                raise ValueError("the requested inputs did not reach the invoice")
            if "total_cents" in values and values["total_cents"] is None:
                raise ValueError("the invoice returned a null total")
            totals.append(values.get("total_cents"))
        finally:
            db.rollback()
    return {"table_info": any(r[1] == "total_cents" for r in basic),
            "table_xinfo": any(r[1] == "total_cents" for r in full),
            "totals": totals}


def exercise():
    with tempfile.TemporaryDirectory() as directory:
        seed = Path(directory) / "invoice.db"
        with closing(sqlite3.connect(seed)) as db:
            db.execute("""CREATE TABLE line(quantity INTEGER, unit_cents INTEGER,
                          total_cents INTEGER AS (quantity * unit_cents) STORED)""")
            db.execute("INSERT INTO line VALUES(3, 125)")
            db.commit()
            before = observe(db)
        after = {}
        for name, replacement in (
            ("unchanged", None),
            ("removed", "CREATE TABLE line AS SELECT quantity, unit_cents FROM original"),
            ("snapshot", "CREATE TABLE line AS SELECT * FROM original"),
            ("fixed_price", """CREATE TABLE line(quantity INTEGER, unit_cents INTEGER,
                               total_cents INTEGER AS (quantity * 125) STORED)"""),
        ):
            path = Path(directory) / (name + ".db")
            shutil.copyfile(seed, path)
            if replacement:
                with closing(sqlite3.connect(path)) as db:
                    db.execute("ALTER TABLE line RENAME TO original")
                    db.execute(replacement)
                    if name == "fixed_price":
                        db.execute("INSERT INTO line SELECT quantity, unit_cents FROM original")
                    db.commit()
            with closing(sqlite3.connect(path)) as db:
                after[name] = observe(db)
        return {"before": before, "after": after}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="print the observations as JSON")
    args = parser.parse_args()
    if sqlite3.sqlite_version_info < (3, 31):
        parser.error("this exercise needs SQLite 3.31 or later")
    try:
        report = exercise()
    except (sqlite3.Error, OSError, ValueError) as error:
        parser.exit(1, f"Exercise incomplete. {error}\n")
    if args.json:
        print(json.dumps(report, indent=2))
        return
    print("Does total_cents still track quantity and unit price?")
    print("                 Listed by SQLite         Invoice totals in cents")
    print("                 table_info  table_xinfo  3 x 125   4 x 125   3 x 120")
    for name, row in {"before": report["before"], **report["after"]}.items():
        listed = ["yes" if row[key] else "no" for key in ("table_info", "table_xinfo")]
        totals = ["absent" if x is None else str(x) for x in row["totals"]]
        print(f"{name:<17}{listed[0]:<12}{listed[1]:<13}" + "   ".join(f"{x:>7}" for x in totals))
    matches = [name for name, row in report["after"].items() if row["totals"] == [375, 500, 360]]
    print("\nWhich copies agree for the first two inputs but disagree when the price changes?")
    print("Copies returning 375, 500 and 360  ", ", ".join(matches) or "none")


if __name__ == "__main__":
    main()
