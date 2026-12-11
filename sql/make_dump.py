"""Write a fresh sql/data-dump.sql from your local MySQL database.

Run from the project folder:  python3 sql/make_dump.py
It reads your login from .streamlit/secrets.toml, so there's no password prompt.
The dump has the tables, data, the v_low_stock view and our index, and loads on
another machine with:  mysql -u root -p < sql/data-dump.sql
"""
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
cfg = tomllib.loads((ROOT / ".streamlit" / "secrets.toml").read_text())["mysql"]
mysqldump = shutil.which("mysqldump") or "/usr/local/mysql/bin/mysqldump"  # macOS installer path


def quoted(value):
    """Quote a value for a MySQL option file."""
    return '"' + str(value).replace("\\", "\\\\").replace('"', '\\"') + '"'


# Hand the login to mysqldump through a pipe so the password never touches disk
# or shows up in the process list.
read_fd, write_fd = os.pipe()
os.write(write_fd, f"[client]\nuser={quoted(cfg['user'])}\npassword={quoted(cfg['password'])}\n".encode())
os.close(write_fd)

result = subprocess.run(
    [
        mysqldump,
        f"--defaults-extra-file=/dev/fd/{read_fd}",
        f"--host={cfg['host']}",
        f"--port={cfg.get('port', 3306)}",
        "--set-gtid-purged=OFF",  # leave out server-specific GTID lines
        "--single-transaction",
        "--routines",
        "--triggers",
        "--no-tablespaces",
        "--databases", cfg["database"],  # adds CREATE DATABASE + USE, so one command loads it
    ],
    pass_fds=(read_fd,),
    capture_output=True,
    text=True,
)
os.close(read_fd)
if result.returncode != 0:
    sys.exit(result.stderr)

# Drop DEFINER=`user`@`host` so the view loads under whatever MySQL account the grader uses
dump = re.sub(r"DEFINER=`[^`]*`@`[^`]*`\s*", "", result.stdout)
(ROOT / "sql" / "data-dump.sql").write_text(dump)
print(f"Wrote sql/data-dump.sql ({len(dump.splitlines())} lines)")
