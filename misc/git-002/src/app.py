import io
import json
import os
import subprocess
import tarfile
import tempfile
import urllib.error
import urllib.request
from flask import Flask, Response, jsonify, render_template, request

app = Flask(__name__)

CHALLENGE_ID = "misc-git-002"
CLI_BRIDGE = os.environ.get("ECLIPSEC_CLI_BRIDGE", "http://host.docker.internal:41977")
FLAG = "EclipSec{g1t_h1st0ry_n3v3r_f0rg3ts_6b82}"


def build_git_archive() -> bytes:
    with tempfile.TemporaryDirectory() as tmpdir:
        repo_dir = os.path.join(tmpdir, "secure-service")
        os.makedirs(repo_dir, exist_ok=True)
        env = {
            **os.environ,
            "GIT_AUTHOR_NAME": "DevOps Bot",
            "GIT_AUTHOR_EMAIL": "devops@securecorp.local",
            "GIT_COMMITTER_NAME": "DevOps Bot",
            "GIT_COMMITTER_EMAIL": "devops@securecorp.local",
        }
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=repo_dir, check=True, env=env)
        with open(os.path.join(repo_dir, "README.md"), "w", encoding="utf-8") as f:
            f.write("# Secure Service\nInternal microservice repository.\n")
        with open(os.path.join(repo_dir, "secrets.env"), "w", encoding="utf-8") as f:
            f.write(f"APP_ENV=staging\nLEGACY_TOKEN={FLAG}\n")
        subprocess.run(["git", "add", "."], cwd=repo_dir, check=True, env=env)
        subprocess.run(["git", "commit", "-q", "-m", "feat: initial service setup"], cwd=repo_dir, check=True, env=env)

        os.remove(os.path.join(repo_dir, "secrets.env"))
        with open(os.path.join(repo_dir, "config.example.env"), "w", encoding="utf-8") as f:
            f.write("APP_ENV=production\nLEGACY_TOKEN=REPLACE_ME\n")
        subprocess.run(["git", "add", "-A"], cwd=repo_dir, check=True, env=env)
        subprocess.run(["git", "commit", "-q", "-m", "chore: remove accidentally committed config"], cwd=repo_dir, check=True, env=env)

        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz") as tar:
            tar.add(repo_dir, arcname="secure-service")
        return buf.getvalue()


ARCHIVE_BYTES = build_git_archive()


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/download/repo.tar.gz", methods=["GET"])
def download_repo():
    return Response(
        ARCHIVE_BYTES,
        mimetype="application/gzip",
        headers={"Content-Disposition": "attachment; filename=repo.tar.gz"},
    )


@app.route("/eclipsec/status", methods=["GET"])
def eclipsec_status():
    try:
        req = urllib.request.Request(f"{CLI_BRIDGE}/status", method="GET")
        with urllib.request.urlopen(req, timeout=2) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return jsonify({
            "connected": bool(data.get("connected", True)),
            "authenticated": bool(data.get("authenticated", False)),
            "username": data.get("username"),
        })
    except Exception:
        return jsonify({"connected": False, "authenticated": False, "username": None})


@app.route("/eclipsec/validate", methods=["POST"])
def eclipsec_validate():
    body = request.get_json(silent=True) or {}
    flag = (body.get("flag") or "").strip()
    payload = json.dumps({"challenge_id": CHALLENGE_ID, "flag": flag}).encode("utf-8")
    req = urllib.request.Request(
        f"{CLI_BRIDGE}/validate",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return jsonify(data), resp.status
    except urllib.error.HTTPError as err:
        raw = err.read().decode("utf-8", errors="replace")
        try:
            return jsonify(json.loads(raw)), err.code
        except Exception:
            return jsonify({"ok": False, "is_correct": False, "approved": False, "message": raw or str(err)}), err.code
    except Exception as err:
        return jsonify({
            "ok": False,
            "is_correct": False,
            "approved": False,
            "message": f"No se pudo conectar con EclipSec CLI bridge: {err}",
        }), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8097)
