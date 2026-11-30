"""List a small number of locally available OpenCode sessions."""

from pathlib import Path
import os

from readers.opencode import list_sessions


def main() -> int:
    default_db = Path.home() / ".local" / "share" / "opencode" / "opencode.db"
    db_path = Path(os.environ.get("OPENCODE_DB_PATH", str(default_db))).expanduser()
    if not db_path.is_file():
        print(f"OpenCode database not found: {db_path}")
        print("Set OPENCODE_DB_PATH to the location of your local database.")
        return 1
    sessions = list_sessions(str(db_path), 20)
    print("Available OpenCode sessions:")
    for index, session in enumerate(sessions, 1):
        print(f"{index}. {session['id']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
