"""Problem Hub records and local review commands for CARE IDEA LAB."""

from contextlib import contextmanager
from datetime import datetime, timezone
import argparse
import os
from pathlib import Path
import sqlite3
from uuid import uuid4


def database_path():
    return Path(os.environ.get("IDEA_LAB_HUB_DB", Path(__file__).parent / "data" / "problem_hub.sqlite3"))


@contextmanager
def database():
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=15)
    connection.row_factory = sqlite3.Row
    try:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS problems (
                id TEXT PRIMARY KEY, title TEXT NOT NULL, description TEXT NOT NULL,
                expected TEXT NOT NULL, category TEXT NOT NULL, name TEXT NOT NULL,
                email TEXT NOT NULL, affiliation TEXT NOT NULL, organization TEXT NOT NULL,
                visibility TEXT NOT NULL, status TEXT NOT NULL, created TEXT NOT NULL,
                attachment_name TEXT, attachment BLOB, notified INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS solutions (
                id TEXT PRIMARY KEY, problem_id TEXT NOT NULL, description TEXT NOT NULL,
                name TEXT NOT NULL, email TEXT NOT NULL, organization TEXT NOT NULL,
                status TEXT NOT NULL, created TEXT NOT NULL,
                notified INTEGER NOT NULL DEFAULT 0
            );
        """)
        with connection:
            yield connection
    finally:
        connection.close()


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def add_problem(*, title, description, expected, category, name, email, affiliation,
                organization, visibility, attachment_name=None, attachment=None):
    if visibility not in {"Public", "Private"}:
        raise ValueError("Invalid visibility")
    record_id = uuid4().hex
    with database() as db:
        db.execute("""INSERT INTO problems
            (id,title,description,expected,category,name,email,affiliation,organization,
             visibility,status,created,attachment_name,attachment)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (record_id, title, description, expected, category, name, email, affiliation,
             organization, visibility, "Pending", timestamp(), attachment_name, attachment))
    return record_id


def public_problems(solved=False):
    with database() as db:
        rows = db.execute("""SELECT id,title,description,expected,category,affiliation,
            organization,status,created FROM problems WHERE visibility='Public' AND status=?
            ORDER BY created DESC""", ("Solved" if solved else "Open",)).fetchall()
        return [dict(row) for row in rows]


def add_solution(problem_id, *, description, name, email, organization):
    record_id = uuid4().hex
    with database() as db:
        result = db.execute("""INSERT INTO solutions
            (id,problem_id,description,name,email,organization,status,created)
            SELECT ?,id,?,?,?,?,'Pending',? FROM problems
            WHERE id=? AND visibility='Public' AND status='Open'""",
            (record_id, description, name, email, organization, timestamp(), problem_id))
        if result.rowcount != 1:
            raise ValueError("This problem is no longer open for solutions.")
    return record_id


def accepted_solutions(problem_id):
    with database() as db:
        return [dict(row) for row in db.execute("""SELECT description,organization FROM solutions
            WHERE problem_id=? AND status='Accepted' ORDER BY created""", (problem_id,))]


def mark_notified(kind, record_id):
    table = {"problem": "problems", "solution": "solutions"}[kind]
    with database() as db:
        db.execute(f"UPDATE {table} SET notified=1 WHERE id=?", (record_id,))


def review(kind, record_id, action):
    with database() as db:
        if kind == "problem" and action == "solve":
            result = db.execute("UPDATE problems SET status='Solved' WHERE id=? AND status IN ('Pending','Open')", (record_id,))
        elif kind == "problem" and action in {"open", "reject"}:
            result = db.execute("""UPDATE problems SET status=? WHERE id=? AND status='Pending'""",
                                ("Open" if action == "open" else "Rejected", record_id))
        elif kind == "solution" and action in {"accept", "reject"}:
            result = db.execute("""UPDATE solutions SET status=? WHERE id=? AND status='Pending'""",
                                ("Accepted" if action == "accept" else "Rejected", record_id))
            if result.rowcount and action == "accept":
                db.execute("""UPDATE problems SET status='Solved' WHERE id=(
                    SELECT problem_id FROM solutions WHERE id=?) AND status='Open'""", (record_id,))
        else:
            raise ValueError("Unsupported review action")
        if result.rowcount != 1:
            raise ValueError("Record not found or already reviewed")


def main():
    parser = argparse.ArgumentParser(description="Review Problem Hub submissions on the server")
    parser.add_argument("command", choices=["list", "show", "review", "attachment"])
    parser.add_argument("kind", nargs="?", choices=["problem", "solution"])
    parser.add_argument("id", nargs="?")
    parser.add_argument("action", nargs="?")
    args = parser.parse_args()
    if args.command != "list" and (not args.kind or not args.id):
        parser.error("kind and id are required")
    table = {"problem": "problems", "solution": "solutions"}.get(args.kind)
    try:
        if args.command == "review":
            review(args.kind, args.id, args.action)
            print("Review saved.")
            return
        with database() as db:
            if args.command == "list":
                for kind, query in (("problem", "SELECT id,title,status,visibility,notified FROM problems"),
                                    ("solution", "SELECT id,problem_id,status,notified FROM solutions")):
                    for row in db.execute(query):
                        print(kind, dict(row))
                return
            row = db.execute(f"SELECT * FROM {table} WHERE id=?", (args.id,)).fetchone()
            if row is None:
                parser.error("Record not found")
            if args.command == "attachment":
                if args.kind != "problem" or not row["attachment"] or not args.action:
                    parser.error("Provide a problem with an attachment and an output path")
                with Path(args.action).open("xb") as output:
                    output.write(row["attachment"])
                print("Attachment saved.")
            else:
                print({key: row[key] for key in row.keys() if key != "attachment"})
    except (ValueError, OSError, sqlite3.Error) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
