import base64
import json
import os
import random
import urllib.error
import urllib.request
from flask import Flask, Response, jsonify, render_template, request

app = Flask(__name__)

CHALLENGE_ID = "forensics-logs-002"
CLI_BRIDGE = os.environ.get("ECLIPSEC_CLI_BRIDGE", "http://host.docker.internal:41977")
FLAG = "EclipSec{l0g_4n4lys1s_3xf1l_d3t3ct3d_5d74}"


def _build_access_log() -> str:
    rng = random.Random(202602)
    b64_flag = base64.b64encode(FLAG.encode("utf-8")).decode("ascii")
    chunk_size = 7
    chunks = [b64_flag[i : i + chunk_size] for i in range(0, len(b64_flag), chunk_size)]

    normal_ips = ["10.14.2.11", "10.14.2.24", "10.14.3.5", "10.14.8.19", "192.168.10.42"]
    normal_paths = ["/", "/dashboard", "/static/main.css", "/static/app.js", "/api/health", "/portal/news"]
    normal_uas = [
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/128.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:130.0) Gecko/20100101 Firefox/130.0",
        "curl/8.5.0",
    ]
    exfil_positions = {14, 29, 45, 61, 78, 93, 108, 117}
    exfil_iter = iter(enumerate(chunks, start=1))

    lines = []
    sec = 0
    for idx in range(130):
        sec += rng.randint(1, 5)
        hh = 14 + sec // 3600
        mm = (sec % 3600) // 60
        ss = sec % 60
        ts = f"01/Dec/2026:{hh:02d}:{mm:02d}:{ss:02d} +0000"
        if idx in exfil_positions:
            try:
                seq, part = next(exfil_iter)
                lines.append(
                    f'185.220.101.47 - - [{ts}] "GET /api/telemetry/sync?seq={seq:02d}&d={part} HTTP/1.1" '
                    f'200 64 "-" "python-urllib/3.12"'
                )
                continue
            except StopIteration:
                pass
        ip = rng.choice(normal_ips)
        path = rng.choice(normal_paths)
        status = 200 if path != "/login" else 302
        size = rng.randint(310, 4820)
        ua = rng.choice(normal_uas)
        lines.append(f'{ip} - - [{ts}] "GET {path} HTTP/1.1" {status} {size} "https://intranet.securecorp.local/" "{ua}"')
    return "\n".join(lines) + "\n"


ACCESS_LOG = _build_access_log()


@app.route("/", methods=["GET"])
def index():
    preview_lines = "\n".join(ACCESS_LOG.splitlines()[:25])
    total_lines = len(ACCESS_LOG.splitlines())
    return render_template("index.html", preview=preview_lines, total_lines=total_lines)


@app.route("/download/access.log", methods=["GET"])
def download_log():
    return Response(
        ACCESS_LOG,
        mimetype="text/plain",
        headers={"Content-Disposition": "attachment; filename=access.log"},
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
    app.run(host="0.0.0.0", port=8089)
