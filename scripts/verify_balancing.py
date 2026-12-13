"""İstekler Pod'lara gerçekten dağılıyor mu? (geçerlilik kontrolü)
Kullanım: python scripts/verify_balancing.py http://127.0.0.1:PORT 300
"""
import sys
from collections import Counter
import requests

base = sys.argv[1].rstrip("/")
n = int(sys.argv[2]) if len(sys.argv) > 2 else 300
c = Counter()
for _ in range(n):
    r = requests.get(base + "/health", headers={"Connection": "close"}, timeout=5)
    c[r.headers.get("X-Pod", r.json().get("pod"))] += 1
for pod, k in sorted(c.items()):
    print(f"{pod}: {k} ({100*k/n:.1f}%)")
print("Farklı Pod sayısı:", len(c))
