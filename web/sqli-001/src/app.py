import json
import os
import sqlite3
import urllib.error
import urllib.request
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

CHALLENGE_ID = "web-sqli-001"
CLI_BRIDGE = os.environ.get("ECLIPSEC_CLI_BRIDGE", "http://host.docker.internal:41977")
DB_PATH = "/tmp/challenge.db"
FLAG = "EclipSec{l0g1n_byp4ss_sqli_success_9f81a7}"


def init_db():
    """Initialize the SQLite database with challenge users.

    The flag is stored as the admin password — the player only sees it
    after successfully bypassing the login via SQL Injection.
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT, role TEXT)")
    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] == 0:
        c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", ("admin", FLAG, "admin"))
        c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", ("guest", "guest123", "user"))
        c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", ("user1", "password123", "user"))
        conn.commit()
    conn.close()


@app.route("/", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        # DELIBERATELY VULNERABLE — SQL Injection target
        query = f"SELECT username, password, role FROM users WHERE username='{username}' AND password='{password}'"
        try:
            c.execute(query)
            row = c.fetchone()
            if row:
                user, pwd, role = row
                if role == "admin":
                    return render_template("login.html", flag=pwd, user=user)
                return render_template("login.html", message=f"Welcome, {user}. You are logged in as {role}.", user=user)
            else:
                error = "Invalid credentials."
        except Exception as e:
            error = f"Database error: {e}"
        finally:
            conn.close()
    return render_template("login.html", error=error)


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
    init_db()
    app.run(host="0.0.0.0", port=8080)
