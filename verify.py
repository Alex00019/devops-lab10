"""Run the lab demonstration against the local Docker Engine."""
import json
import os
import secrets
import subprocess
import sys
import time
from pathlib import Path
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
LAB = 10
PORT = {10: 8000, 12: 8000, 13: 8013, 14: 8014, 15: 8015}.get(LAB)
USER = "admin" if LAB == 11 else "university_user"
ENV = os.environ.copy()
ENV.update(PGCLIENTENCODING="UTF8")
TRANSCRIPT = ROOT / "evidence.txt"


def note(message):
    print(message, flush=True)
    with TRANSCRIPT.open("a", encoding="utf-8") as file:
        file.write(str(message) + "\n")


def command(*args, data=None, must_succeed=True, show=True):
    note("> " + subprocess.list2cmdline(args))
    result = subprocess.run(args, cwd=ROOT, env=ENV, input=data, capture_output=True)
    if result.stderr:
        note(result.stderr.decode("utf-8", "replace").rstrip())
    if show and result.stdout:
        note(result.stdout.decode("utf-8", "replace").rstrip())
    if must_succeed:
        result.check_returncode()
    return result


def compose(*args, **kwargs):
    return command("docker", "compose", *args, **kwargs)


def sql(query, db="university"):
    return compose("exec", "-T", "db", "psql", "-X", "-At", "-v", "ON_ERROR_STOP=1",
                   "-U", USER, "-d", db, "-c", query).stdout.decode("utf-8").strip()


def http(path, expected, payload=None, attempts=1):
    url = f"http://127.0.0.1:{PORT}{path}"
    body = json.dumps(payload).encode() if payload is not None else None
    response = None
    for index in range(attempts):
        request = Request(url, data=body, headers={"Content-Type": "application/json"})
        try:
            with urlopen(request, timeout=5) as stream:
                response = stream.status, stream.read().decode("utf-8")
        except HTTPError as error:
            with error:
                response = error.code, error.read().decode("utf-8")
        except (URLError, TimeoutError, HTTPException, OSError) as error:
            response = 0, str(error)
        if response[0] == expected:
            break
        if index + 1 < attempts:
            time.sleep(1)
    code, content = response
    message = content.splitlines()[0] if path == "/" and code == 200 else content
    note(f"> {'POST' if payload is not None else 'GET'} {url} -> {code}")
    note(message)
    assert code == expected, (code, expected)
    return content


def start():
    compose("up", "-d", "--build", "--wait", "--wait-timeout", "180")
    compose("ps")






def lab10():
    start()
    compose("logs", "--tail=18")
    http("/health", 200)
    sql("CREATE TABLE IF NOT EXISTS demo (id int PRIMARY KEY, name text NOT NULL); "
        "INSERT INTO demo VALUES (1,'Anna'),(2,'Dana') ON CONFLICT (id) DO NOTHING")
    query = "SELECT id, name FROM demo ORDER BY id"
    before = sql(query)
    assert before == "1|Anna\n2|Dana"
    compose("down")
    start()
    assert sql(query) == before
    compose("stop", "backend")
    http("/health", 0)
    compose("ps", "-a")
    assert sql("SELECT 1") == "1"
    compose("start", "backend")
    http("/health", 200, attempts=20)







def main():
    TRANSCRIPT.write_text("", encoding="utf-8")
    env_file = ROOT / ".env"
    if not env_file.exists():
        fd = os.open(env_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="ascii") as file:
            file.write("DB_PASSWORD=" + secrets.token_hex(24) + "\n")
    command("docker", "version", "--format", "{{.Server.Version}}")
    compose("config", "--quiet")
    try:
        lab10()
        note("Runtime checks passed.")
    finally:
        if "--keep-running" not in sys.argv:
            compose("down", must_succeed=False)


if __name__ == "__main__":
    main()
