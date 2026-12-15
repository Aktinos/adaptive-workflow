"""Local, user-level, non-executable experience records. Python 3.9+."""
import argparse
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import unicodedata

FIELDS = ("when", "action", "except_if", "verify", "basis")
LIMITS = (100, 260, 160, 200, 160)
KEY = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")
CLIENTS = {
    "codex": ("CODEX_HOME", ".codex"),
    "claude": ("CLAUDE_CONFIG_DIR", ".claude"),
    "antigravity": (None, ".gemini"),
    "dsh": ("DSH_HOME", ".dsh"),
}

UNSAFE = re.compile(r"(?i)(?:https?://|[a-z]:[\\/]|\\\\|/(?:home|users|mnt|var|etc)/|\S+@\S+\.\w+|-----BEGIN|\b(?:sk-|gh[pousr]_|AKIA)[a-z0-9_-]{10,}|(?:token|password|passwd|api[_ -]?key|密钥|密码)\s*[:=]|[\x00-\x1f\x7f\u202a-\u202e\u2066-\u2069])")


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client", choices=CLIENTS,
                        help="Client whose local experience store to use")
    sub = parser.add_subparsers(dest="op", required=True)
    sub.add_parser("where", help="Show the selected database path without opening it")
    listing = sub.add_parser("list")
    listing.add_argument("--all", action="store_true", help="include disabled records")
    listing.add_argument("--match", default="")
    for op in ("show", "add", "update", "disable", "enable", "forget"):
        cmd = sub.add_parser(op)
        cmd.add_argument("key")
        if op not in ("add", "show"):
            cmd.add_argument("--rev", type=int, required=True)
        if op in ("add", "update"):
            cmd.add_argument("--kind", choices=("method", "preference"), required=True)
            for field in FIELDS:
                cmd.add_argument("--" + field.replace("_", "-"), dest=field, required=True)
    args = parser.parse_args()
    if hasattr(args, "key") and (not KEY.fullmatch(args.key) or len(args.key) > 64):
        parser.error("Use a short lowercase hyphenated key.")
    return args


def data_for(args):
    result = {}
    for field, limit in zip(FIELDS, LIMITS):
        value = unicodedata.normalize("NFKC", getattr(args, field)).strip()
        if not value or len(value) > limit or UNSAFE.search(value):
            raise ValueError(f"Invalid or potentially sensitive {field} (limit {limit}).")
        result[field] = value
    return result


def entry(row):
    return dict(key=row["key"], kind=row["kind"], rev=row["rev"],
                active=bool(row["active"]), **json.loads(row["body"]))


def database_path(client):
    # A shared .agents skill can be opened by several hosts. Never guess there.
    if client is None:
        base = Path(__file__).resolve().parents[3]
        if base.name == ".agents":
            raise ValueError("Shared skill directory: specify --client before the command")
        names = {folder: key for key, (_, folder) in CLIENTS.items()}
        if base.name in names:
            client = names[base.name]
        elif base.parent.name == ".gemini" and base.name in (
                "config", "antigravity", "antigravity-cli"):
            client = "antigravity"
        elif base.name == ".agent":
            client = "antigravity"
        else:
            # Legacy v2.0 installations and the standalone CLI default to Codex.
            client = "codex"
            for key, (var, _) in CLIENTS.items():
                configured = os.environ.get(var) if var else None
                if configured and Path(configured).expanduser().resolve() == base:
                    client = key
                    break
    variable, folder = CLIENTS[client]
    override = os.environ.get(variable) if variable else None
    home = Path(override or Path.home() / folder).expanduser()
    if not home.is_absolute():
        raise ValueError(f"{variable or folder} must be absolute")
    return home / "adaptive-workflow" / "experience.sqlite3"


def run(args):
    path = database_path(args.client)
    if args.op == "where":
        return {"database": str(path)}
    writing = args.op not in ("list", "show")
    values = data_for(args) if args.op in ("add", "update") else None
    if not path.exists() and args.op != "add":
        if args.op == "list":
            return []
        raise ValueError("No such record")
    if args.op == "add":
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    mode = "rwc" if args.op == "add" else "rw" if writing else "ro"
    db = sqlite3.connect(path.as_uri() + "?mode=" + mode, uri=True, timeout=5)
    db.row_factory = sqlite3.Row
    try:
        db.execute("PRAGMA trusted_schema=OFF")
        with db:
            if writing:
                db.execute("PRAGMA secure_delete=ON")
                db.execute("BEGIN IMMEDIATE")
            if args.op == "add":
                db.execute("""CREATE TABLE IF NOT EXISTS experience(
                    key TEXT PRIMARY KEY, kind TEXT NOT NULL, rev INTEGER NOT NULL,
                    active INTEGER NOT NULL, body TEXT NOT NULL UNIQUE)""")
            if args.op == "list":
                result = []
                query = "SELECT * FROM experience WHERE active=1 OR ? ORDER BY key"
                for row in db.execute(query, (int(args.all),)):
                    if args.match.casefold() not in (row["key"] + row["body"]).casefold():
                        continue
                    item = entry(row)
                    result.append({k: item[k] for k in ("key", "kind", "rev", "active", "when")})
                return result
            def get():
                return db.execute("SELECT * FROM experience WHERE key=?", (args.key,)).fetchone()
            old = get()
            if args.op == "add":
                if old:
                    raise ValueError("Key exists. Inspect it before updating.")
                db.execute("INSERT INTO experience VALUES (?,?,1,1,?)",
                           (args.key, args.kind, json.dumps(values, ensure_ascii=False)))
            else:
                if not old:
                    raise ValueError("No such record")
                if args.op == "show":
                    return entry(old)
                if old["rev"] != args.rev:
                    raise ValueError("Revision changed. Read current record first.")
                if args.op == "forget":
                    db.execute("DELETE FROM experience WHERE key=?", (args.key,))
                    return {"forgotten": args.key}
                if args.op == "update":
                    if old["kind"] != args.kind:
                        raise ValueError("Do not change the category of an existing record.")
                    db.execute("UPDATE experience SET body=?, rev=rev+1 WHERE key=?",
                               (json.dumps(values, ensure_ascii=False), args.key))
                else:
                    db.execute("UPDATE experience SET active=?,rev=rev+1 WHERE key=?",
                               (int(args.op == "enable"), args.key))
            return entry(get())
    finally:
        db.close()


if __name__ == "__main__":
    try:
        print(json.dumps(run(parse_args()), ensure_ascii=False))
    except (ValueError, OSError, sqlite3.Error) as exc:
        print(f"experience: {exc}", file=sys.stderr)
        sys.exit(1)
