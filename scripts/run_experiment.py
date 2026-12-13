"""Deney orkestratoru: 1/2/3 replika x N tekrar, her turda sira rastgele.

ornek:
  python scripts/run_experiment.py --base-url http://127.0.0.1:30080 \
      --replicas 1 2 3 --repeats 3 --users 50 --duration 120 --warmup 30
"""
import argparse, csv, json, os, random, subprocess, sys, threading, time
from datetime import datetime

import psutil


def sh(cmd, check=True):
    return subprocess.run(cmd, capture_output=True, text=True, check=check)


def scale(deploy, n, selector):
    sh(["kubectl", "scale", f"deployment/{deploy}", f"--replicas={n}"])
    sh(["kubectl", "rollout", "status", f"deployment/{deploy}", "--timeout=180s"])
    # Pod sayısı tam n ve hepsi Ready olana dek bekle (sonlanan Pod'lar kalmasın)
    for _ in range(60):
        out = sh(["kubectl", "get", "pods", "-l", selector, "--no-headers"]).stdout.strip().splitlines()
        if len(out) == n and all(" Running " in l and l.split()[1].split("/")[0] == l.split()[1].split("/")[1] for l in out):
            return
        time.sleep(2)
    raise RuntimeError("Pod'lar hazir olmadi")


def parse_cpu(s):   # "123m" -> 123 ; "1" -> 1000
    return float(s[:-1]) if s.endswith("m") else float(s) * 1000


def parse_mem(s):   # "45Mi" -> 45 MiB
    for suf, f in (("Ki", 1 / 1024), ("Mi", 1), ("Gi", 1024)):
        if s.endswith(suf):
            return float(s[:-2]) * f
    return float(s) / 2**20


class Sampler(threading.Thread):
    """Her `period` sn'de kubectl top pods ve yuk uretecinin (ana makine) CPU'sunu kaydeder."""
    def __init__(self, selector, path, period=5):
        super().__init__(daemon=True)
        self.selector, self.path, self.period = selector, path, period
        self.stop_evt = threading.Event()

    def run(self):
        with open(self.path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["t", "pod", "cpu_m", "mem_mib", "host_cpu_pct"])
            psutil.cpu_percent(None)
            t0 = time.time()
            while not self.stop_evt.is_set():
                host = psutil.cpu_percent(None)
                r = sh(["kubectl", "top", "pods", "-l", self.selector, "--no-headers"], check=False)
                for line in r.stdout.strip().splitlines():
                    p = line.split()
                    if len(p) >= 3:
                        w.writerow([round(time.time() - t0, 1), p[0], parse_cpu(p[1]), parse_mem(p[2]), host])
                f.flush()
                self.stop_evt.wait(self.period)


def locust(base, users, secs, prefix, env_extra=None, spawn=25):
    env = dict(os.environ, **(env_extra or {}))
    cmd = [sys.executable, "-m", "locust", "-f", "loadtest/locustfile.py", "--headless",
           "-H", base, "-u", str(users), "-r", str(spawn), "-t", f"{secs}s",
           "--csv", prefix, "--only-summary"]
    return subprocess.run(cmd, env=env, capture_output=True, text=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--deployment", default="webapp")
    ap.add_argument("--selector", default="app=webapp")
    ap.add_argument("--replicas", type=int, nargs="+", default=[1, 2, 3])
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--users", type=int, default=50)
    ap.add_argument("--duration", type=int, default=120)
    ap.add_argument("--warmup", type=int, default=30)
    ap.add_argument("--settle", type=int, default=10)
    ap.add_argument("--out", default="results")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--conn-close", action="store_true")
    a = ap.parse_args()

    random.seed(a.seed)
    os.makedirs(a.out, exist_ok=True)
    json.dump(vars(a), open(os.path.join(a.out, "config.json"), "w"), indent=2)
    for rnd in range(1, a.repeats + 1):
        order = a.replicas[:]
        random.shuffle(order)
        for p in order:
            tag = f"p{p}_r{rnd}"
            print(f"[{datetime.now():%H:%M:%S}] {tag}: ölçekleme...", flush=True)
            scale(a.deployment, p, a.selector)
            time.sleep(a.settle)
            envx = {"CONN_CLOSE": "1"} if a.conn_close else {}
            locust(a.base_url, a.users, a.warmup, os.path.join(a.out, f"warmup_{tag}"), envx)
            smp = Sampler(a.selector, os.path.join(a.out, f"{tag}_top.csv"))
            smp.start()
            envx["POD_LOG"] = os.path.join(a.out, f"{tag}_pods.csv")
            r = locust(a.base_url, a.users, a.duration, os.path.join(a.out, tag), envx)
            smp.stop_evt.set(); smp.join()
            open(os.path.join(a.out, f"{tag}_locust.log"), "w").write(r.stdout + r.stderr)
            print(f"[{datetime.now():%H:%M:%S}] {tag}: tamam (rc={r.returncode})", flush=True)
            time.sleep(a.settle)


if __name__ == "__main__":
    main()



if __name__ == "__main__":
    main()
