"""Sabit davranisli HTTP uygulamasi (deney yuku).

/work  : Sabit miktarda CPU isi yapar (SHA-256 zinciri). Is miktari ITER ortam
         degiskeniyle (veya ?iter= sorgu parametresiyle) belirlenir.Boylece her
         istek, her Pod'da ve her senaryoda ayni hesaplama maliyetine sahiptir.
/health: Hazirlik/canlilik yoklamasi icin hafif uc nokta.
Yanit basligindaki X-Pod, istegi hangi Pod'un karsiladigini gosterir.Bu, yuk
dengelemenin gercekten calistigini dogrulamak icin kullanilir.
"""
import hashlib
import os
import socket

from flask import Flask, jsonify, request

app = Flask(__name__)
POD = os.environ.get("HOSTNAME", socket.gethostname())
DEFAULT_ITER = int(os.environ.get("ITER", "20000"))


def cpu_work(n: int) -> str:
    h = b"seed"
    for _ in range(n):
        h = hashlib.sha256(h).digest()
    return h.hex()


@app.route("/work")
def work():
    n = int(request.args.get("iter", DEFAULT_ITER))
    digest = cpu_work(n)
    resp = jsonify({"pod": POD, "iter": n, "digest": digest[:16]})
    resp.headers["X-Pod"] = POD
    return resp


@app.route("/health")
def health():
    return jsonify({"status": "ok", "pod": POD})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
