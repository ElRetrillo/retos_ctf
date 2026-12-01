import json
import os
import struct
import urllib.error
import urllib.request
import zlib
from flask import Flask, Response, jsonify, render_template, request

app = Flask(__name__)

CHALLENGE_ID = "forensics-headers-001"
CLI_BRIDGE = os.environ.get("ECLIPSEC_CLI_BRIDGE", "http://host.docker.internal:41977")
FLAG = "EclipSec{m4g1c_byt3s_r3st0r3d_f0r3ns1cs_2a90}"


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    body = chunk_type + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def _build_corrupted_png() -> bytes:
    width, height = 360, 80
    # Draw dark background with subtle border and encoded banner bar
    rows = []
    for y in range(height):
        row = bytearray([0])  # filter type 0
        for x in range(width):
            if x < 4 or x >= width - 4 or y < 4 or y >= height - 4:
                row.extend((88, 166, 255))
            elif 30 <= y <= 50 and 20 <= x < 20 + len(FLAG) * 6:
                bit_idx = (x - 20) // 6
                ch_val = ord(FLAG[bit_idx]) if bit_idx < len(FLAG) else 0
                if (ch_val >> ((y - 30) % 8)) & 1:
                    row.extend((63, 185, 80))
                else:
                    row.extend((22, 27, 34))
            else:
                row.extend((13, 17, 23))
        rows.append(bytes(row))
    raw_img = b"".join(rows)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    text_author = b"Software\x00EclipSec Evidence Collector v1.0"
    text_flag = f"Comment\x00Evidence Tag: {FLAG}".encode("latin-1")

    valid_png = (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"tEXt", text_author)
        + _png_chunk(b"tEXt", text_flag)
        + _png_chunk(b"IDAT", zlib.compress(raw_img, 9))
        + _png_chunk(b"IEND", b"")
    )
    # Corrupt the 8-byte PNG magic signature while preserving chunk structure
    return b"CORRUPT!" + valid_png[8:]


EVIDENCE_BYTES = _build_corrupted_png()


@app.route("/", methods=["GET"])
def index():
    hex_preview = " ".join(f"{b:02x}" for b in EVIDENCE_BYTES[:32])
    return render_template("index.html", hex_preview=hex_preview, size=len(EVIDENCE_BYTES))


@app.route("/download/evidence.png.bin", methods=["GET"])
def download_evidence():
    return Response(
        EVIDENCE_BYTES,
        mimetype="application/octet-stream",
        headers={"Content-Disposition": "attachment; filename=evidence.png.bin"},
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
    app.run(host="0.0.0.0", port=8088)
