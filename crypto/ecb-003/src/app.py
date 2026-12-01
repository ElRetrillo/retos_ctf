import json
import os
import urllib.error
import urllib.request
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

CHALLENGE_ID = "crypto-ecb-003"
CLI_BRIDGE = os.environ.get("ECLIPSEC_CLI_BRIDGE", "http://host.docker.internal:41977")
FLAG = "EclipSec{43s_3cb_bl0ck_shuffl3_m4st3r_39f1}"
AES_KEY = os.urandom(16)


def split_blocks(hex_token: str) -> list[str]:
    return [hex_token[i : i + 32] for i in range(0, len(hex_token), 32)]


def encrypt_profile(username: str) -> str:
    sanitized = username.replace("&", "").replace("=", "")
    plaintext = f"user={sanitized}&role=guest".encode("latin-1", errors="ignore")
    cipher = AES.new(AES_KEY, AES.MODE_ECB)
    return cipher.encrypt(pad(plaintext, 16)).hex()


def decrypt_profile(hex_token: str) -> dict[str, str]:
    raw = bytes.fromhex(hex_token.strip())
    cipher = AES.new(AES_KEY, AES.MODE_ECB)
    plaintext = unpad(cipher.decrypt(raw), 16).decode("latin-1")
    parsed: dict[str, str] = {}
    for part in plaintext.split("&"):
        if "=" in part:
            k, v = part.split("=", 1)
            parsed[k] = v
    return parsed


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/api/encrypt", methods=["POST"])
def api_encrypt():
    body = request.get_json(silent=True) or {}
    username = body.get("username")
    if username is None:
        username = request.form.get("username", "")
    token = encrypt_profile(str(username))
    return jsonify({"ok": True, "token": token, "blocks": split_blocks(token)})


@app.route("/api/verify", methods=["POST"])
def api_verify():
    body = request.get_json(silent=True) or {}
    token = body.get("token")
    if token is None:
        token = request.form.get("token", "")
    try:
        profile = decrypt_profile(str(token))
    except Exception as err:
        return jsonify({"ok": False, "error": f"Token inválido o padding corrupto: {err}"}), 400
    role = profile.get("role", "unknown")
    if role == "admin":
        return jsonify({"ok": True, "profile": profile, "flag": FLAG})
    return jsonify({"ok": True, "profile": profile, "message": f"Rol actual: {role}. Se requiere role=admin."})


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
    app.run(host="0.0.0.0", port=8086)
