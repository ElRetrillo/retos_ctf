import json
import os
import urllib.error
import urllib.request
from flask import Flask, Response, jsonify, render_template, request

app = Flask(__name__)

CHALLENGE_ID = "crypto-rsa-002"
CLI_BRIDGE = os.environ.get("ECLIPSEC_CLI_BRIDGE", "http://host.docker.internal:41977")

N_VALUE = "59410827105615628995324916650349370828719163696778015500014710293001681770826303128000793729617171389337885975192010985890385662116794284102223556375095469989792884151544953495145441267173032548900112145248175163925336467885697931833165690300705534735935947529734169626113550675467593866042950547303667847311"
E_VALUE = 65537
C_VALUE = "3875825454169949556109097733046050683072759140989420588201160487928797896116295665216668773869662559023721733722176830408371311571120281128032711149416767200135829328964002237904214880599627512892057684786584242580363034374218952013613787366028203603336314872223089590452554133894289974378234053353595454267"


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", n_val=N_VALUE, e_val=E_VALUE, c_val=C_VALUE)


@app.route("/download/params.txt", methods=["GET"])
def download_params():
    content = f"N = {N_VALUE}\ne = {E_VALUE}\nc = {C_VALUE}\n"
    return Response(
        content,
        mimetype="text/plain",
        headers={"Content-Disposition": "attachment; filename=params.txt"},
    )


@app.route("/api/params", methods=["GET"])
def api_params():
    return jsonify({"N": N_VALUE, "e": E_VALUE, "c": C_VALUE})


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
    app.run(host="0.0.0.0", port=8085)
