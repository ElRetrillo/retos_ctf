import base64
import hashlib
import hmac
import json
import os
import time
import urllib.error
import urllib.request
from flask import Flask, jsonify, make_response, render_template, request

app = Flask(__name__)

CHALLENGE_ID = "web-jwt-003"
CLI_BRIDGE = os.environ.get("ECLIPSEC_CLI_BRIDGE", "http://host.docker.internal:41977")
FLAG = "EclipSec{jwt_cl41m_3sc4l4t10n_pwn3d_7b19}"
JWT_SECRET = "s3cur3c0rp_d3v_key_2026"


def _b64u_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64u_decode(data: str) -> bytes:
    pad = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + pad)


def sign_jwt(payload: dict) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    h_b64 = _b64u_encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    p_b64 = _b64u_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{h_b64}.{p_b64}".encode("ascii")
    sig = hmac.new(JWT_SECRET.encode("utf-8"), signing_input, hashlib.sha256).digest()
    return f"{h_b64}.{p_b64}.{_b64u_encode(sig)}"


def verify_jwt(token: str) -> dict | None:
    try:
        parts = token.split(".")
        if len(parts) != 3:
            return None
        h_b64, p_b64, s_b64 = parts
        header = json.loads(_b64u_decode(h_b64))
        if header.get("alg") != "HS256":
            return None
        signing_input = f"{h_b64}.{p_b64}".encode("ascii")
        expected_sig = hmac.new(JWT_SECRET.encode("utf-8"), signing_input, hashlib.sha256).digest()
        if not hmac.compare_digest(_b64u_decode(s_b64), expected_sig):
            return None
        return json.loads(_b64u_decode(p_b64))
    except Exception:
        return None


@app.route("/", methods=["GET"])
def index():
    token = request.cookies.get("session_token")
    claims = verify_jwt(token) if token else None
    new_cookie = False
    if claims is None:
        claims = {"sub": "guest_operator", "role": "guest", "iat": int(time.time())}
        token = sign_jwt(claims)
        new_cookie = True

    is_admin = claims.get("role") == "admin"
    flag = FLAG if is_admin else None
    resp = make_response(
        render_template("index.html", claims=claims, token=token, is_admin=is_admin, flag=flag)
    )
    if new_cookie:
        resp.set_cookie("session_token", token, httponly=False, samesite="Lax")
    return resp


@app.route("/api/debug-meta", methods=["GET"])
def debug_meta():
    return jsonify({
        "service": "securecorp-auth-gateway",
        "version": "1.4.2-dev",
        "jwt_algorithm": "HS256",
        "cookie_name": "session_token",
        "jwt_secret": JWT_SECRET,
        "roles": ["guest", "admin"],
    })


@app.route("/api/admin", methods=["GET"])
def admin_api():
    token = request.cookies.get("session_token")
    claims = verify_jwt(token) if token else None
    if not claims or claims.get("role") != "admin":
        return jsonify({"ok": False, "error": "Se requiere rol admin válido"}), 403
    return jsonify({"ok": True, "role": "admin", "flag": FLAG})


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
    app.run(host="0.0.0.0", port=8082)
