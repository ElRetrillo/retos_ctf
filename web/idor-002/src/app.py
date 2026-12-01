import json
import os
import urllib.error
import urllib.request
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

CHALLENGE_ID = "web-idor-002"
CLI_BRIDGE = os.environ.get("ECLIPSEC_CLI_BRIDGE", "http://host.docker.internal:41977")
FLAG = "EclipSec{1d0r_un4uth0r1z3d_d0c_4cc3ss_4c21}"

EXPEDIENTES = {
    0: {
        "id": 0,
        "owner": "director",
        "classification": "CONFIDENCIAL - DIRECCIÓN",
        "title": "Expediente Maestro #0 — Llave de Custodia",
        "content": f"Registro reservado de alta dirección. Token de autorización: {FLAG}",
    },
    100: {
        "id": 100,
        "owner": "director",
        "classification": "CONFIDENCIAL - AUDITORÍA",
        "title": "Expediente Reservado #100 — Respaldo Ejecutivo",
        "content": f"Copia de respaldo ejecutiva. Credencial maestra: {FLAG}",
    },
    101: {
        "id": 101,
        "owner": "analista",
        "classification": "INTERNO",
        "title": "Revisión trimestral de firewall perimetral",
        "content": "Todas las reglas de entrada y salida en DMZ fueron verificadas sin incidencias críticas.",
    },
    102: {
        "id": 102,
        "owner": "analista",
        "classification": "INTERNO",
        "title": "Inventario de estaciones corporativas Q4",
        "content": "Total de equipos inventariados: 148 estaciones Linux y 62 portátiles corporativos.",
    },
    103: {
        "id": 103,
        "owner": "analista",
        "classification": "INTERNO",
        "title": "Checklist de rotación de certificados TLS",
        "content": "Certificados internos renovados con vigencia de 90 días mediante CA corporativa.",
    },
}


@app.route("/", methods=["GET"])
def index():
    visible_docs = [EXPEDIENTES[k] for k in (101, 102, 103)]
    return render_template("index.html", docs=visible_docs)


@app.route("/api/expediente/<int:doc_id>", methods=["GET"])
def get_expediente(doc_id: int):
    # Deliberately missing ownership verification on doc_id
    doc = EXPEDIENTES.get(doc_id)
    if not doc:
        return jsonify({"ok": False, "error": "Expediente no encontrado"}), 404
    return jsonify({"ok": True, "expediente": doc})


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
    app.run(host="0.0.0.0", port=8081)
