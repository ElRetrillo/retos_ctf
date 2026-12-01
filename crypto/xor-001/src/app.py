import json
import os
import urllib.error
import urllib.request
from flask import Flask, Response, jsonify, render_template, request

app = Flask(__name__)

CHALLENGE_ID = "crypto-xor-001"
CLI_BRIDGE = os.environ.get("ECLIPSEC_CLI_BRIDGE", "http://host.docker.internal:41977")

_KEY = b"\x73\x1d\xa4\x59"
_PLAINTEXT = b"ECLIPSEC:AUTH_DUMP_04|FLAG=EclipSec{x0r_r3p34t1ng_k3y_cr4ck3d_11a4}"
CIPHERTEXT_HEX = bytes(b ^ _KEY[i % len(_KEY)] for i, b in enumerate(_PLAINTEXT)).hex()


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", ciphertext_hex=CIPHERTEXT_HEX, key_len=len(_KEY))


@app.route("/download/cipher.txt", methods=["GET"])
def download_cipher():
    return Response(
        CIPHERTEXT_HEX + "\n",
        mimetype="text/plain",
        headers={"Content-Disposition": "attachment; filename=cipher.txt"},
    )


@app.route("/api/challenge", methods=["GET"])
def challenge_info():
    return jsonify({
        "algorithm": "repeating-key-xor",
        "key_length_bytes": 4,
        "known_prefix": "ECLIPSEC:",
        "ciphertext_hex": CIPHERTEXT_HEX,
    })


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
    app.run(host="0.0.0.0", port=8084)
