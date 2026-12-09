"""Serialize PR processing across the worktrees of a trusted local project."""

import argparse
import os
from pathlib import Path
import sqlite3
import subprocess


def database_path():
    location = subprocess.check_output(
        ["git", "rev-parse", "--git-common-dir"], text=True
    ).strip()
    return Path(location).resolve() / "development-pr-intake.sqlite3"


def process(db, action, args):
    db.execute("BEGIN IMMEDIATE")
    db.execute("CREATE TABLE IF NOT EXISTS active "
               "(slot INTEGER PRIMARY KEY CHECK (slot = 1), run TEXT, pr INTEGER)")
    db.execute("CREATE TABLE IF NOT EXISTS handled "
               "(pr INTEGER PRIMARY KEY, head TEXT, base TEXT, outcome TEXT)")
    active = db.execute("SELECT run, pr FROM active").fetchone()
    if action == "status":
        return {"active": active, "handled": list(db.execute(
            "SELECT pr, head, base, outcome FROM handled ORDER BY pr"))}
    if action == "clear":
        if active:
            return "busy"
        db.execute("DELETE FROM handled WHERE pr = ?", (args.pr,))
        return "cleared"
    if action == "acquire":
        if active:
            return "busy"
        prior = db.execute("SELECT head, base, outcome FROM handled WHERE pr = ?",
                           (args.pr,)).fetchone()
        if prior and (prior[2] == "incident" or prior[:2] == (args.head, args.base)):
            return "already handled"
        db.execute("INSERT INTO active VALUES (1, ?, ?)", (args.run, args.pr))
        return "acquired"
    if active != (args.run, args.pr):
        raise ValueError("Run does not own this claim")
    if args.outcome != "retry":
        db.execute("INSERT OR REPLACE INTO handled VALUES (?, ?, ?, ?)",
                   (args.pr, args.head, args.base, args.outcome))
    db.execute("DELETE FROM active")
    return "finished"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("status")
    commands.add_parser("clear").add_argument("pr", type=int)
    for action in ("acquire", "finish"):
        command = commands.add_parser(action)
        command.add_argument("run")
        command.add_argument("pr", type=int)
        command.add_argument("head")
        command.add_argument("base")
        if action == "finish":
            command.add_argument("outcome", choices=("decision", "incident", "merged", "retry"))
    args = parser.parse_args()
    os.umask(0o077)
    with sqlite3.connect(database_path()) as db:
        result = process(db, args.action, args)
    print(result)


if __name__ == "__main__":
    main()
