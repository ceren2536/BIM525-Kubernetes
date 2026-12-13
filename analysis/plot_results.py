

from pathlib import Path
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Deney sonuclarinin bulundugu klasor
results = Path(__file__).resolve().parent.parent / "results"

# Gercek deney verilerini oku
df = pd.read_csv(results / "summary.csv")
df = df.sort_values("replicas")

pods = df["replicas"]

# Grafiklerin kaydedilecegi klasor
output = results / "grafikler"
output.mkdir(exist_ok=True)

# Grafik olusturma fonksiyonu
def grafik(sutun, baslik, y_etiketi, dosya, tur, renk):

    ortalama = df[sutun]
    sapma = df[sutun + "_std"]

    fig, ax = plt.subplots(figsize=(7, 4.5))

    if tur == "bar":
        ax.bar(
            pods, ortalama,
            yerr=sapma,
            capsize=5,
            color=renk,
            width=0.5,
            edgecolor="black"
        )
    else:
        ax.errorbar(
            pods, ortalama,
            yerr=sapma,
            fmt="o-",
            color=renk,
            linewidth=2,
            markersize=7,
            capsize=5
        )

    ax.set_title(baslik, fontsize=13)
    ax.set_xlabel("Pod replika sayısı")
    ax.set_ylabel(y_etiketi)
    ax.set_xticks(pods)
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)

    fig.tight_layout()
    fig.savefig(output / dosya, dpi=300)
    plt.close(fig)

    print(f"Olusturuldu: {dosya}")


# Grafik 1: istek/saniye
grafik(
    "rps",
    "Pod Sayisina Gore istek Karsilama Hizi",
    "istek/saniye",
    "grafik1_istek_sayisi.png",
    "bar",
    "#3282CE"
)

# Grafik 2: Ortalama gecikme
grafik(
    "avg_ms",
    "Pod Sayisina Gore Ortalama Yanit Suresi",
    "Ortalama gecikme (ms)",
    "grafik2_ortalama_gecikme.png",
    "line",
    "#16A34A"
)

# Grafik 3: p95 gecikme
grafik(
    "p95_ms",
    "Pod Sayisina Gore p95 Gecikme",
    "p95 gecikme (ms)",
    "grafik3_p95_gecikme.png",
    "line",
    "#DC2626"
)

# Grafik 4: CPU kullanimi
grafik(
    "cpu_total_m",
    "Pod Sayisina Gore Toplam CPU Kullanimi",
    "CPU kullanimi (mCPU)",
    "grafik4_cpu.png",
    "bar",
    "#EA580C"
)

# Grafik 5: Bellek kullanimi
grafik(
    "mem_total_mib",
    "Pod Sayisina Gore Toplam Bellek Kullanimi",
    "Bellek kullanimi (MiB)",
    "grafik5_bellek.png",
    "bar",
    "#7C3AED"
)

print("\nBes grafik basariyla olusturuldu.")
print(f"Grafik klasoru: {output}")



print("\nBeş grafik başarıyla oluşturuldu.")
print(f"Grafik klasörü: {output}")

