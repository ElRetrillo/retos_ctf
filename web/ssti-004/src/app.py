import json
import os
import urllib.error
import urllib.request
from flask import Flask, jsonify, render_template, render_template_string, request

app = Flask(__name__)

CHALLENGE_ID = "web-ssti-004"
CLI_BRIDGE = os.environ.get("ECLIPSEC_CLI_BRIDGE", "http://host.docker.internal:41977")


@app.route("/", methods=["GET", "POST"])
def index():
    title = "Resumen Ejecutivo Q4"
    template_body = "Generado para {{ department }} — Estado: Operacional"
    rendered = None
    error = None

    if request.method == "POST":
        title = request.form.get("title", title)
        template_body = request.form.get("template_body", "")
        raw_template = f"<div class='preview-title'>{title}</div><div class='preview-body'>{template_body}</div>"
        try:
            rendered = render_template_string(raw_template, department="Ciberdefensa")
        except Exception as err:
            error = f"Error de plantilla: {err}"

    return render_template(
        "index.html",
        title=title,
        template_body=template_body,
        rendered=rendered,
        error=error,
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
    app.run(host="0.0.0.0", port=8083)
