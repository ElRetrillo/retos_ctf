import json
import os
import urllib.error
import urllib.request
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

CHALLENGE_ID = "misc-jail-003"
CLI_BRIDGE = os.environ.get("ECLIPSEC_CLI_BRIDGE", "http://host.docker.internal:41977")
VAULT_SECRET = "EclipSec{f1lt3r_byp4ss_rul3_3ng1n3_94e1}"

BLOCKED = ["import", "open", "os", "sys", "subprocess", "vault", "secret", "flag", "globals", "locals"]


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", blocked=BLOCKED)


@app.route("/api/eval", methods=["POST"])
def evaluate():
    body = request.get_json(silent=True) or {}
    expr = (body.get("expr") or "").strip()
    if not expr:
        return jsonify({"ok": False, "error": "Expresión vacía."}), 400
    if len(expr) > 160:
        return jsonify({"ok": False, "error": "Expresión demasiado larga (máx. 160)."}), 400

    lowered = expr.lower()
    for word in BLOCKED:
        if word in lowered:
            return jsonify({"ok": False, "error": f"Palabra bloqueada detectada: '{word}'"}), 403

    safe_builtins = {
        "len": len,
        "sum": sum,
        "min": min,
        "max": max,
        "chr": chr,
        "ord": ord,
        "getattr": getattr,
        "dir": dir,
        "vars": vars,
        "list": list,
        "str": str,
        "dict": dict,
    }
    env = {
        "__builtins__": safe_builtins,
        "service_name": "EclipSec RuleEngine v1.0",
        "VAULT_SECRET": VAULT_SECRET,
    }
    try:
        # DELIBERATELY VULNERABLE — naive blacklist bypassable via chr()/string concat + vars()/dir()
        result = eval(expr, env, env)
        return jsonify({"ok": True, "result": repr(result)})
    except Exception as err:
        return jsonify({"ok": False, "error": str(err)}), 400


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
    app.run(host="0.0.0.0", port=8098)
