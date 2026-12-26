"""İşlenmiş veriden README'deki grafikleri çizer."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter

from analyze import DEFINITIONS, OUT, class_counts
from country_names import TR

FIG = Path(__file__).resolve().parents[1] / "figures"
INK, MUTED, GRID = "#191919", "#666666", "#e4e4e4"
BLUE, ORANGE = "#257de0", "#f47230"
COLORS = {"daraldı": "#ec4647", "belirsiz": "#8a8a8a", "yatay": "#cfcfcf", "genişledi": "#257de0"}
SOURCE = "Kaynak: Dünya Bankası, Poverty and Inequality Platform (Eylül 2026)."

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
    "axes.edgecolor": GRID, "axes.labelcolor": MUTED, "axes.grid": True, "axes.axisbelow": True,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "grid.color": GRID, "grid.linewidth": 0.7, "xtick.color": MUTED, "ytick.color": MUTED,
    "xtick.major.size": 0, "ytick.major.size": 0, "savefig.dpi": 160,
})


def tr(value: float, digits: int = 1) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def signed(value: float, _=None) -> str:
    return "0" if value == 0 else f"{value:+.0f}".replace("-", "−")


def finish(fig, name: str, title: str, subtitle: str, note: str = "") -> None:
    """Başlık, alt başlık ve kaynak satırlarını inç cinsinden sabit boşluklarla koyar."""
    w, h = fig.get_size_inches()
    fig.text(0.2 / w, 1 - 0.18 / h, title, fontsize=14, weight="bold", va="top")
    fig.text(0.2 / w, 1 - 0.52 / h, subtitle, fontsize=10, color=MUTED, va="top", linespacing=1.4)
    fig.text(0.2 / w, 0.12 / h, (note + "\n" + SOURCE).strip(), fontsize=8, color=MUTED, linespacing=1.4)
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / name, facecolor="white")
    plt.close(fig)


def plot_definitions(trends: pd.DataFrame) -> None:
    counts = class_counts(trends)
    fig, ax = plt.subplots(figsize=(10, 4.9))
    fig.subplots_adjust(left=0.27, right=0.97, top=0.70, bottom=0.14)
    for y, (_, row) in enumerate(counts.iterrows()):
        left = 0
        for cls, n in row.items():
            if n == 0:
                continue
            ax.barh(y, n, left=left, height=0.55, color=COLORS[cls], edgecolor="white", linewidth=2)
            if n >= 3:
                dark = cls == "yatay"
                ax.text(left + n / 2, y, str(n), ha="center", va="center", weight="bold",
                        color=INK if dark else "white")
            left += n
    ax.set_yticks(range(len(counts)), counts.index, color=INK)
    ax.invert_yaxis()
    ax.set_xlim(0, len(trends))
    ax.set_xticks([])
    ax.grid(False)
    ax.spines["bottom"].set_visible(False)
    names = {"daraldı": "Daraldı", "belirsiz": "Belirsiz", "yatay": "Yatay", "genişledi": "Genişledi"}
    ax.legend([plt.Rectangle((0, 0), 1, 1, color=COLORS[c]) for c in names], names.values(),
              ncol=4, frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0), handlelength=1, handleheight=1)
    finish(fig, "1_tanima_gore.png", "Orta sınıf çoğu ülkede kaybolmuyor, ama yanıt tanıma bağlı",
           f"{len(trends)} ülkenin en az 10 yıllık, en uzun karşılaştırılabilir serisindeki yönü (ülke sayısı)",
           "Yatay: on yılda 1 puandan az değişim. Belirsiz: eğim ile serinin iki ucu farklı yön gösteriyor.")


def plot_ranking(trends: pd.DataFrame) -> None:
    t = trends.sort_values("mid_oecd_trend", ascending=False).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(9, 16))
    fig.subplots_adjust(left=0.30, right=0.96, top=0.928, bottom=0.055)
    colors = t.mid_oecd_class.map(COLORS)
    ax.hlines(t.index, 0, t.mid_oecd_trend, color=colors, linewidth=2)
    ax.scatter(t.mid_oecd_trend, t.index, s=42, color=colors, zorder=3)
    ax.axvline(0, color=MUTED, linewidth=0.9)
    labels = [f"{TR[r.country_code]}  {r.first_year}-{r.last_year}" for r in t.itertuples()]
    ax.set_yticks(t.index, labels, color=INK, fontsize=8.5)
    for label, code in zip(ax.get_yticklabels(), t.country_code):
        label.set_fontweight("bold" if code == "TUR" else "normal")
    ax.set_ylim(-0.8, len(t) - 0.2)
    ax.grid(axis="y", visible=False)
    ax.xaxis.set_major_formatter(FuncFormatter(signed))
    ax.set_xlabel("Orta sınıfın nüfus payındaki değişim (puan / 10 yıl)")
    ax.legend([Line2D([], [], marker="o", color=COLORS[c], linewidth=2) for c in COLORS],
              ["Daraldı", "Belirsiz", "Yatay", "Genişledi"], frameon=False, loc="upper right")
    finish(fig, "2_ulke_siralamasi.png", "Daralma daha çok zengin ülkelerde görülüyor",
           "OECD tanımı: geliri medyanın %75'i ile %200'ü arasında olanların nüfus payı.\n"
           "Her ülkenin en uzun karşılaştırılabilir serisi; ülkelerin dönemleri farklıdır.",
           "* Arjantin verisi yalnızca kentleri kapsar.")


def plot_where_they_went(trends: pd.DataFrame) -> None:
    t = trends[trends.mid_oecd_class == "daraldı"].sort_values("mid_oecd_change", ascending=False)
    t = t.reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(9, 6.4))
    fig.subplots_adjust(left=0.27, right=0.96, top=0.80, bottom=0.16)
    ax.barh(t.index + 0.19, t.low_oecd_change, height=0.33, color=ORANGE, label="Alt grup (medyanın %75'inin altı)")
    ax.barh(t.index - 0.19, t.high_oecd_change, height=0.33, color=BLUE, label="Üst grup (medyanın 2 katının üstü)")
    ax.axvline(0, color=MUTED, linewidth=0.9)
    ax.set_yticks(t.index, [f"{TR[r.country_code]}  {r.first_year}-{r.last_year}" for r in t.itertuples()], color=INK)
    ax.grid(axis="y", visible=False)
    ax.xaxis.set_major_formatter(FuncFormatter(signed))
    ax.set_xlabel("Nüfus payındaki değişim (puan, dönem başından sonuna)")
    ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(-0.02, 1.0), ncol=2)
    finish(fig, "3_nereye_kaydi.png", "Orta sınıf daralırken çoğu ülkede hem alt hem üst grup büyüdü",
           "OECD tanımına göre orta sınıfı daralan ülkeler; en çok daralan üstte",
           "Başlangıç ve son, üçer anketin ortalamasıdır (6'dan az anketi olan ülkelerde tek anket).")


def plot_long_view(df: pd.DataFrame) -> None:
    codes = ["USA", "GBR", "DEU", "SWE", "CAN", "ITA", "ISR", "TUR"]
    fig, axes = plt.subplots(2, 4, figsize=(12, 6.4), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.05, right=0.98, top=0.80, bottom=0.13, hspace=0.28, wspace=0.12)
    for ax, code in zip(axes.flat, codes):
        g = df[df.country_code == code]
        for (welfare, _), s in g.groupby(["welfare_type", "survey_comparability"]):
            s = s.sort_values("year")
            ax.plot(s.year, s.mid_oecd, color=BLUE if welfare == "income" else ORANGE, linewidth=2)
        ax.set_title(TR[code], loc="left", fontsize=11, weight="bold")
        ax.set_xlim(1961, 2026)
        ax.set_xticks([1970, 1990, 2010])
        ax.set_ylim(44, 76)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"%{v:.0f}"))
    fig.legend([Line2D([], [], color=BLUE, linewidth=2), Line2D([], [], color=ORANGE, linewidth=2)],
               ["Gelir anketi", "Tüketim anketi"], frameon=False, ncol=2, loc="upper right",
               bbox_to_anchor=(0.985, 0.985))
    finish(fig, "4_uzun_donem.png", "Yanıt, başlangıç yılına göre de değişiyor",
           "OECD tanımına göre orta sınıfın nüfus payı. Çizginin kesildiği yerde anket yöntemi değişmiştir;\n"
           "iki yanındaki düzeyler doğrudan karşılaştırılamaz.")


def plot_turkiye(df: pd.DataFrame) -> None:
    g = df[df.country_code == "TUR"]
    panels = [("mid_oecd", "Göreli: medyanın %75-200'ü", "nüfus payı"),
              ("income_mid60", "Ortadaki %60'ın payı", "toplam gelir/tüketim içindeki pay"),
              ("mid_abs", "Mutlak: günde 17-100 $", "nüfus payı")]
    fig, axes = plt.subplots(1, 3, figsize=(12, 5), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.05, right=0.97, top=0.70, bottom=0.17, wspace=0.12)
    for ax, (col, title, unit) in zip(axes, panels):
        for (welfare, _), s in g.groupby(["welfare_type", "survey_comparability"]):
            s = s.sort_values("year")
            ax.plot(s.year, s[col], color=BLUE if welfare == "income" else ORANGE, linewidth=2,
                    marker="o", markersize=4)
        last = g[g.welfare_type == "income"].sort_values("year").iloc[-1]
        ax.annotate(f"%{tr(last[col], 0)}", (last.year, last[col]), xytext=(0, 9),
                    textcoords="offset points", ha="center", weight="bold")
        ax.set_title(f"{title}\n", loc="left", fontsize=11, weight="bold")
        ax.text(0, 1.03, unit, transform=ax.transAxes, color=MUTED, fontsize=9)
        ax.set_xlim(1985, 2026)
        ax.set_ylim(0, 80)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"%{v:.0f}"))
    fig.legend([Line2D([], [], color=BLUE, linewidth=2, marker="o", markersize=4),
                Line2D([], [], color=ORANGE, linewidth=2, marker="o", markersize=4)],
               ["Gelir anketi", "Tüketim anketi"], frameon=False, ncol=2, loc="upper right",
               bbox_to_anchor=(0.98, 0.985))
    finish(fig, "5_turkiye.png", "Türkiye: göreli orta sınıf yerinde saydı, mutlak orta sınıf büyüdü",
           "Üç farklı ölçüt, 1987-2023",
           "2023'teki mutlak sıçrama ihtiyatla okunmalı: yüksek enflasyonda reel gelir hesabı fiyat endeksine çok duyarlıdır.")


def main() -> None:
    df = pd.read_csv(OUT / "ulke_yil.csv")
    trends = pd.read_csv(OUT / "ulke_egilim.csv")
    plot_definitions(trends)
    plot_ranking(trends)
    plot_where_they_went(trends)
    plot_long_view(df)
    plot_turkiye(df)
    print(f"5 grafik yazıldı: {FIG}")


if __name__ == "__main__":
    main()
