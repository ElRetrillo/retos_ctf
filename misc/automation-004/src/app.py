import base64
import hashlib
import hmac
import json
import os
import secrets
import threading
import time
import urllib.error
import urllib.request
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

CHALLENGE_ID = "misc-automation-004"
CLI_BRIDGE = os.environ.get("ECLIPSEC_CLI_BRIDGE", "http://host.docker.internal:41977")
FLAG = "EclipSec{scr1pt1ng_4ut0m4t10n_sp33d_0d53}"

TOTAL_ROUNDS = 20
MAX_SECONDS = 5.0
SERVER_SECRET = os.urandom(32)

_LOCK = threading.Lock()
_SESSIONS: dict[str, dict] = {}


def _sign_token(sid: str, round_num: int, nonce: str) -> str:
    payload = json.dumps({"sid": sid, "round": round_num, "nonce": nonce}, separators=(",", ":"))
    b64 = base64.urlsafe_b64encode(payload.encode("utf-8")).decode("ascii").rstrip("=")
    sig = hmac.new(SERVER_SECRET, b64.encode("ascii"), hashlib.sha256).hexdigest()
    return f"{b64}.{sig}"


def _verify_token(token: str) -> tuple[str, int, str] | None:
    if not token or "." not in token:
        return None
    b64, sig = token.split(".", 1)
    expected_sig = hmac.new(SERVER_SECRET, b64.encode("ascii"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected_sig):
        return None
    padded = b64 + "=" * (-len(b64) % 4)
    try:
        data = json.loads(base64.urlsafe_b64decode(padded.encode("ascii")).decode("utf-8"))
        return str(data["sid"]), int(data["round"]), str(data["nonce"])
    except Exception:
        return None


def _generate_challenge(round_num: int) -> tuple[dict, str]:
    kind = round_num % 3
    if kind == 1:
        a = secrets.randbelow(850) + 120
        b = secrets.randbelow(90) + 11
        c = secrets.randbelow(500) + 17
        expected = str((a * b) + c)
        challenge = {
            "type": "mul_add",
            "instruction": "Calcula (a * b) + c y envía el entero resultante.",
            "params": {"a": a, "b": b, "c": c},
        }
    elif kind == 2:
        a = secrets.randbelow(900000) + 100000
        b = secrets.randbelow(900000) + 100000
        expected = str(a ^ b)
        challenge = {
            "type": "xor_int",
            "instruction": "Calcula a XOR b (a ^ b) y envía el entero decimal resultante.",
            "params": {"a": a, "b": b},
        }
    else:
        token_seed = f"eclipsec-r{round_num}-{secrets.token_hex(6)}"
        expected = hashlib.sha256(token_seed.encode("utf-8")).hexdigest()[:8]
        challenge = {
            "type": "sha256_first8",
            "instruction": "Calcula el SHA-256 hexadecimal en minúsculas de 'text' y envía sus primeros 8 caracteres.",
            "params": {"text": token_seed},
        }
    return challenge, expected


def _prune_expired(now: float) -> None:
    stale = [sid for sid, state in _SESSIONS.items() if now - state["started_at"] > 60.0]
    for sid in stale:
        _SESSIONS.pop(sid, None)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"ok": True, "challenge_id": CHALLENGE_ID})


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", total_rounds=TOTAL_ROUNDS, max_seconds=MAX_SECONDS)


@app.route("/api/round", methods=["GET", "POST"])
def start_round():
    now = time.monotonic()
    sid = secrets.token_hex(12)
    nonce = secrets.token_hex(8)
    challenge, expected = _generate_challenge(1)

    with _LOCK:
        _prune_expired(now)
        _SESSIONS[sid] = {
            "round": 1,
            "nonce": nonce,
            "expected": expected,
            "started_at": now,
        }

    return jsonify({
        "ok": True,
        "round": 1,
        "total_rounds": TOTAL_ROUNDS,
        "time_limit_seconds": MAX_SECONDS,
        "remaining_seconds": MAX_SECONDS,
        "challenge": challenge,
        "token": _sign_token(sid, 1, nonce),
    })


@app.route("/api/answer", methods=["POST"])
def submit_answer():
    body = request.get_json(silent=True) or {}
    token = (body.get("token") or "").strip()
    answer = str(body.get("answer") or "").strip().lower()

    parsed = _verify_token(token)
    if not parsed:
        return jsonify({"ok": False, "error": "Token HMAC inválido o malformado."}), 400
    sid, round_num, nonce = parsed

    now = time.monotonic()
    with _LOCK:
        state = _SESSIONS.get(sid)
        if not state or state["round"] != round_num or state["nonce"] != nonce:
            return jsonify({"ok": False, "error": "Sesión inexistente, expirada o token ya utilizado."}), 400

        elapsed = now - state["started_at"]
        if elapsed > MAX_SECONDS:
            _SESSIONS.pop(sid, None)
            return jsonify({
                "ok": False,
                "error": f"Tiempo agotado ({elapsed:.3f}s > {MAX_SECONDS:.1f}s). Inicia una nueva sesión en /api/round.",
                "elapsed_seconds": round(elapsed, 4),
            }), 408

        if answer != state["expected"]:
            _SESSIONS.pop(sid, None)
            return jsonify({
                "ok": False,
                "error": f"Respuesta incorrecta en la ronda {round_num}. Sesión invalidada.",
            }), 400

        if round_num >= TOTAL_ROUNDS:
            _SESSIONS.pop(sid, None)
            return jsonify({
                "ok": True,
                "completed": True,
                "round": round_num,
                "total_rounds": TOTAL_ROUNDS,
                "elapsed_seconds": round(elapsed, 4),
                "flag": FLAG,
            })

        next_round = round_num + 1
        next_nonce = secrets.token_hex(8)
        next_challenge, next_expected = _generate_challenge(next_round)
        state["round"] = next_round
        state["nonce"] = next_nonce
        state["expected"] = next_expected

    return jsonify({
        "ok": True,
        "completed": False,
        "round": next_round,
        "total_rounds": TOTAL_ROUNDS,
        "remaining_seconds": round(max(0.0, MAX_SECONDS - elapsed), 4),
        "challenge": next_challenge,
        "token": _sign_token(sid, next_round, next_nonce),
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
    app.run(host="0.0.0.0", port=8099)
