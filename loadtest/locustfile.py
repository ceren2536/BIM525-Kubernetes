"""Locust yuk senaryosu: kapali dongu, sabit eszamanli kullanici, bekleme yok.

Ortam degiskenleri:
  CONN_CLOSE=1 -> her istekte yeni TCP baglantisi (kube-proxy istek bazli dagitir)
  POD_LOG=<dosya> -> test sonunda Pod basina istek sayisini CSV'ye yazar
"""
import csv
import os
from collections import Counter

from locust import HttpUser, constant, events, task

POD_HITS = Counter()
HEADERS = {"Connection": "close"} if os.environ.get("CONN_CLOSE") == "1" else {}


class WebUser(HttpUser):
    wait_time = constant(0)

    @task
    def work(self):
        with self.client.get("/work", headers=HEADERS, catch_response=True) as r:
            if r.status_code != 200:
                r.failure(f"HTTP {r.status_code}")
                return
            POD_HITS[r.headers.get("X-Pod", "?")] += 1


@events.quitting.add_listener
def _dump(environment, **kw):
    path = os.environ.get("POD_LOG")
    if path:
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["pod", "requests"])
            for k, v in sorted(POD_HITS.items()):
                w.writerow([k, v])
