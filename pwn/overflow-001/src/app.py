import json
import os
import subprocess
import urllib.error
import urllib.request
from flask import Flask, Response, jsonify, render_template, request, send_file

app = Flask(__name__)

CHALLENGE_ID = "pwn-overflow-001"
CLI_BRIDGE = os.environ.get("ECLIPSEC_CLI_BRIDGE", "http://host.docker.internal:41977")
BINARY_PATH = "/app/vuln"
SOURCE_PATH = "/app/vuln.c"


@app.route("/", methods=["GET"])
def index():
    with open(SOURCE_PATH, "r", encoding="utf-8") as fh:
        source_code = fh.read()
    return render_template("index.html", source_code=source_code)


@app.route("/download/vuln.c", methods=["GET"])
def download_source():
    return send_file(SOURCE_PATH, as_attachment=True, download_name="vuln.c")


@app.route("/download/vuln", methods=["GET"])
def download_binary():
    if not os.path.exists(BINARY_PATH):
        return Response("Binario no compilado en este entorno.\n", status=404, mimetype="text/plain")
    return send_file(BINARY_PATH, as_attachment=True, download_name="vuln")


@app.route("/api/run", methods=["POST"])
def run_binary():
    body = request.get_json(silent=True) or {}
    payload = body.get("payload", "")
    encoding = body.get("encoding", "text")
    try:
        if encoding == "hex":
            raw = bytes.fromhex(payload.strip()) + b"\n"
        else:
            raw = payload.encode("latin-1") + b"\n"
    except Exception as err:
        return jsonify({"ok": False, "error": f"Entrada inválida: {err}"}), 400

    try:
        proc = subprocess.run(
            [BINARY_PATH],
            input=raw,
            capture_output=True,
            timeout=3,
        )
        output = (proc.stdout + proc.stderr).decode("latin-1", errors="replace")
        return jsonify({"ok": True, "returncode": proc.returncode, "output": output})
    except subprocess.TimeoutExpired:
        return jsonify({"ok": False, "error": "Tiempo de ejecución agotado"}), 504
    except Exception as err:
        return jsonify({"ok": False, "error": str(err)}), 500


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
    app.run(host="0.0.0.0", port=8092)
