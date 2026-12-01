import io
import json
import os
import urllib.error
import urllib.request
import zipfile
from flask import Flask, Response, jsonify, render_template, request

app = Flask(__name__)

CHALLENGE_ID = "forensics-meta-003"
CLI_BRIDGE = os.environ.get("ECLIPSEC_CLI_BRIDGE", "http://host.docker.internal:41977")
FLAG_PART_1 = "EclipSec{h1dd3n_m3t4d4t4_"
FLAG_PART_2 = "tr41l_f0und_9c12}"


def _build_artifact_zip() -> bytes:
    svg_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="480" height="180" viewBox="0 0 480 180">
  <metadata>
    <x:xmpmeta xmlns:x="adobe:ns:meta/">
      <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
        <rdf:Description rdf:about=""
          xmlns:dc="http://purl.org/dc/elements/1.1/"
          xmlns:xmp="http://ns.adobe.com/xap/1.0/">
          <xmp:CreatorTool>SecureCorp Vector Studio 4.2</xmp:CreatorTool>
          <dc:title>Arquitectura Red Interna</dc:title>
          <dc:description>Part 1/2: {FLAG_PART_1} | Next artifact: .audit_internal/.xmp_trail.xml</dc:description>
        </rdf:Description>
      </rdf:RDF>
    </x:xmpmeta>
  </metadata>
  <rect width="480" height="180" fill="#0d1117" rx="10"/>
  <rect x="20" y="20" width="440" height="140" fill="none" stroke="#58a6ff" stroke-width="2" rx="6"/>
  <text x="240" y="85" fill="#c9d1d9" font-family="monospace" font-size="16" text-anchor="middle">SecureCorp Infrastructure Blueprint</text>
  <text x="240" y="115" fill="#8b949e" font-family="monospace" font-size="12" text-anchor="middle">Inspect XMP metadata &amp; package contents</text>
</svg>
"""
    hidden_xmp = f"""<?xpacket begin="" id="W5M0MpCehiHzreSzNTczkc9d"?>
<x:xmpmeta xmlns:x="adobe:ns:meta/">
  <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
    <rdf:Description rdf:about="" xmlns:xmp="http://ns.adobe.com/xap/1.0/">
      <xmp:Identifier>Part 2/2: {FLAG_PART_2}</xmp:Identifier>
      <xmp:Label>AuditTrail-Verified</xmp:Label>
    </rdf:Description>
  </rdf:RDF>
</x:xmpmeta>
<?xpacket end="w"?>
"""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("README_EXPORT.txt", "Paquete de diseño vectorial corporativo - SecureCorp\n")
        zf.writestr("diagrama_corporativo.svg", svg_content)
        zf.writestr(".audit_internal/.xmp_trail.xml", hidden_xmp)
    return buf.getvalue()


ARTIFACT_ZIP = _build_artifact_zip()


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", size=len(ARTIFACT_ZIP))


@app.route("/download/artifact_package.zip", methods=["GET"])
def download_zip():
    return Response(
        ARTIFACT_ZIP,
        mimetype="application/zip",
        headers={"Content-Disposition": "attachment; filename=artifact_package.zip"},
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
    app.run(host="0.0.0.0", port=8090)
