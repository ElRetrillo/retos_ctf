import json
import os
import random
import struct
import urllib.error
import urllib.request
from flask import Flask, Response, jsonify, render_template, request

app = Flask(__name__)

CHALLENGE_ID = "forensics-mem-004"
CLI_BRIDGE = os.environ.get("ECLIPSEC_CLI_BRIDGE", "http://host.docker.internal:41977")
FLAG = "EclipSec{m3m0ry_dump_4rt1f4ct_hunt3r_7e45}"
SESSION_KEY = b"v4ult_s3ss10n_k3y"


def _build_memory_dump() -> bytes:
    rng = random.Random(202604)
    dump = bytearray(rng.randrange(256) for _ in range(65536))

    # Simulated process header
    header = b"ECLIPSEC_CORE_DMP\x00ARCH=x86_64\x00PID=4182\x00PROC=vault_daemon\x00"
    dump[0 : len(header)] = header

    # Simulated environment strings region
    env_block = (
        b"PATH=/usr/local/bin:/usr/bin:/bin\x00"
        b"HOME=/home/vaultd\x00"
        b"SERVICE_MODE=strict\x00"
        b"SESSION_XOR_KEY=" + SESSION_KEY + b"\x00"
        b"LOG_LEVEL=warn\x00"
    )
    dump[0x3420 : 0x3420 + len(env_block)] = env_block

    # Simulated heap buffer containing XOR-obfuscated flag
    flag_bytes = FLAG.encode("utf-8")
    obf_flag = bytes(b ^ SESSION_KEY[i % len(SESSION_KEY)] for i, b in enumerate(flag_bytes))
    heap_record = b"MEM_BUF_VAULT_SECRET:" + struct.pack("<I", len(obf_flag)) + obf_flag + b"\x00\x00"
    dump[0x9A80 : 0x9A80 + len(heap_record)] = heap_record

    return bytes(dump)


MEMORY_DUMP = _build_memory_dump()


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", size=len(MEMORY_DUMP))


@app.route("/download/process.dmp", methods=["GET"])
def download_dump():
    return Response(
        MEMORY_DUMP,
        mimetype="application/octet-stream",
        headers={"Content-Disposition": "attachment; filename=process.dmp"},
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
    app.run(host="0.0.0.0", port=8091)
