
from pathlib import Path
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Deney sonuçlarının bulunduğu klasör
results = Path(__file__).resolve().parent.parent / "results"

# Gerçek deney verilerini oku
df = pd.read_csv(results / "summary.csv")
df = df.sort_values("replicas")

pods = df["replicas"]

# Grafiklerin kaydedileceği klasör
output = results / "grafikler"
output.mkdir(exist_ok=True)

# Grafik oluşturma fonksiyonu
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

    print(f"Oluşturuldu: {dosya}")


# Grafik 1: İstek/saniye
grafik(
    "rps",
    "Pod Sayısına Göre İstek Karşılama Hızı",
    "İstek/saniye",
    "grafik1_istek_sayisi.png",
    "bar",
    "#3282CE"
)

# Grafik 2: Ortalama gecikme
grafik(
    "avg_ms",
    "Pod Sayısına Göre Ortalama Yanıt Süresi",
    "Ortalama gecikme (ms)",
    "grafik2_ortalama_gecikme.png",
    "line",
    "#16A34A"
)

# Grafik 3: p95 gecikme
grafik(
    "p95_ms",
    "Pod Sayısına Göre p95 Gecikme",
    "p95 gecikme (ms)",
    "grafik3_p95_gecikme.png",
    "line",
    "#DC2626"
)

# Grafik 4: CPU kullanımı
grafik(
    "cpu_total_m",
    "Pod Sayısına Göre Toplam CPU Kullanımı",
    "CPU kullanımı (mCPU)",
    "grafik4_cpu.png",
    "bar",
    "#EA580C"
)

# Grafik 5: Bellek kullanımı
grafik(
    "mem_total_mib",
    "Pod Sayısına Göre Toplam Bellek Kullanımı",
    "Bellek kullanımı (MiB)",
    "grafik5_bellek.png",
    "bar",
    "#7C3AED"
)

print("\nBeş grafik başarıyla oluşturuldu.")
print(f"Grafik klasörü: {output}")

