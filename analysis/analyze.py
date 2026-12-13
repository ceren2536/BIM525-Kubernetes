"""Ham Locust/kubectl-top çıktılarından Tablo II ve Şekil 2'yi üretir.
Kullanım: python analysis/analyze.py results
"""
import glob, os, re, sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

res = sys.argv[1] if len(sys.argv) > 1 else "results"
rows = []
for f in sorted(glob.glob(os.path.join(res, "p*_r*_stats.csv"))):
    m = re.match(r"p(\d+)_r(\d+)_stats\.csv", os.path.basename(f))
    p, rnd = int(m[1]), int(m[2])
    agg = pd.read_csv(f).query("Name == 'Aggregated'").iloc[0]
    n, fail = agg["Request Count"], agg["Failure Count"]
    d = dict(replicas=p, run=rnd, avg_ms=agg["Average Response Time"], p95_ms=agg["95%"],
             rps=agg["Requests/s"], err_pct=100 * fail / n if n else np.nan, n_req=n)
    top = os.path.join(res, f"p{p}_r{rnd}_top.csv")
    if os.path.exists(top):
        t = pd.read_csv(top)
        per_t = t.groupby("t").agg(cpu=("cpu_m", "sum"), mem=("mem_mib", "sum"), k=("pod", "nunique"))
        d.update(cpu_total_m=per_t.cpu.mean(), cpu_per_pod_m=per_t.cpu.mean() / p,
                 mem_total_mib=per_t.mem.mean(), mem_per_pod_mib=per_t.mem.mean() / p,
                 host_cpu_pct=t.host_cpu_pct.mean())
    pods = os.path.join(res, f"p{p}_r{rnd}_pods.csv")
    if os.path.exists(pods):
        h = pd.read_csv(pods).requests
        d["pods_seen"] = len(h)
        d["max_share_pct"] = 100 * h.max() / h.sum()   # 100/p'ye yakın olmalı
    rows.append(d)

df = pd.DataFrame(rows)
if df.empty:
    sys.exit("Sonuç dosyası bulunamadı")
df.to_csv(os.path.join(res, "runs_all.csv"), index=False)

metrics = [c for c in ["avg_ms", "p95_ms", "rps", "err_pct", "cpu_total_m", "mem_total_mib",
                       "cpu_per_pod_m", "mem_per_pod_mib", "host_cpu_pct", "max_share_pct"] if c in df]
g = df.groupby("replicas")[metrics]
mean, std = g.mean(), g.std(ddof=1)
summ = mean.join(std, rsuffix="_std")
summ["n"] = g.size()
base = mean.loc[mean.index.min(), "rps"]
summ["speedup"] = mean["rps"] / base
summ["efficiency"] = summ["speedup"] / (summ.index / mean.index.min())
summ.to_csv(os.path.join(res, "summary.csv"))

with open(os.path.join(res, "table2.md"), "w", encoding="utf-8") as f:
    f.write("| Pod | Ort. gec. (ms) | p95 (ms) | İstek/sn | Hata (%) | CPU (mCPU) | Bellek (MiB) |\n|---|---|---|---|---|---|---|\n")
    for p in mean.index:
        fm = lambda c, d=1: f"{mean.loc[p, c]:.{d}f} ± {std.loc[p, c]:.{d}f}" if c in mean else "-"
        f.write(f"| {p} | {fm('avg_ms')} | {fm('p95_ms')} | {fm('rps')} | {fm('err_pct', 2)} | {fm('cpu_total_m', 0)} | {fm('mem_total_mib')} |\n")
print(open(os.path.join(res, "table2.md"), encoding="utf-8").read())
print(summ[["speedup", "efficiency", "n"]])

fig, ax = plt.subplots(1, 2, figsize=(7, 2.8))
for a_, c, lab in ((ax[0], "p95_ms", "p95 gecikme (ms)"), (ax[1], "rps", "İstek/sn")):
    a_.errorbar(mean.index, mean[c], yerr=std[c], fmt="o-", capsize=3)
    a_.scatter(df.replicas, df[c], s=12, alpha=.5, color="gray", zorder=0)
    a_.set_xlabel("Pod replika sayısı"); a_.set_ylabel(lab); a_.set_xticks(mean.index)
    a_.grid(alpha=.3)
fig.tight_layout()
fig.savefig(os.path.join(res, "sekil2.png"), dpi=300)
