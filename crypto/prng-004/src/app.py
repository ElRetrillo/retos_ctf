import json
import os
import random
import urllib.error
import urllib.request
from flask import Flask, Response, jsonify, render_template, request

app = Flask(__name__)

CHALLENGE_ID = "crypto-prng-004"
CLI_BRIDGE = os.environ.get("ECLIPSEC_CLI_BRIDGE", "http://host.docker.internal:41977")

_BACKUP_TS = 1764567893
_WINDOW_START = 1764567700
_WINDOW_END = 1764568000
_PLAINTEXT = b"VAULT_BACKUP|FLAG=EclipSec{prng_t1m3st4mp_s33d_r3c0v3r3d_62c8}"


def _encrypt_with_seed(data: bytes, seed_ts: int) -> bytes:
    rng = random.Random(seed_ts)
    keystream = bytes(rng.randrange(256) for _ in range(len(data)))
    return bytes(b ^ k for b, k in zip(data, keystream))


CIPHERTEXT_HEX = _encrypt_with_seed(_PLAINTEXT, _BACKUP_TS).hex()

METADATA = {
    "vault_id": "backup-vault-2025-12",
    "prng": "python.random.Random(int_timestamp)",
    "keystream_formula": "bytes(rng.randrange(256) for _ in range(len(data)))",
    "timestamp_window_utc": {
        "start_epoch": _WINDOW_START,
        "end_epoch": _WINDOW_END,
        "timezone": "UTC",
    },
    "ciphertext_hex": CIPHERTEXT_HEX,
}


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", meta=METADATA)


@app.route("/api/metadata", methods=["GET"])
def api_metadata():
    return jsonify(METADATA)


@app.route("/download/vault.enc", methods=["GET"])
def download_vault():
    return Response(
        bytes.fromhex(CIPHERTEXT_HEX),
        mimetype="application/octet-stream",
        headers={"Content-Disposition": "attachment; filename=vault.enc"},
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
    app.run(host="0.0.0.0", port=8087)
