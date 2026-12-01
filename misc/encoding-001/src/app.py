import base64
import codecs
import json
import os
import urllib.error
import urllib.request
from flask import Flask, Response, jsonify, render_template, request

app = Flask(__name__)

CHALLENGE_ID = "misc-encoding-001"
CLI_BRIDGE = os.environ.get("ECLIPSEC_CLI_BRIDGE", "http://host.docker.internal:41977")
FLAG = "EclipSec{m4tr10shk4_d3c0d3r_ch4mp_31a9}"


def build_layered_payload() -> str:
    # Inner -> Outer: Base32 -> ROT13 -> Base64 -> Hex
    step1 = base64.b32encode(FLAG.encode("utf-8")).decode("ascii")
    step2 = codecs.encode(step1, "rot_13")
    step3 = base64.b64encode(step2.encode("utf-8")).decode("ascii")
    step4 = step3.encode("utf-8").hex()
    return step4


ENCODED_PAYLOAD = build_layered_payload()


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", encoded_payload=ENCODED_PAYLOAD)


@app.route("/download/payload.txt", methods=["GET"])
def download_payload():
    return Response(
        ENCODED_PAYLOAD + "\n",
        mimetype="text/plain",
        headers={"Content-Disposition": "attachment; filename=payload.txt"},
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
    app.run(host="0.0.0.0", port=8096)
