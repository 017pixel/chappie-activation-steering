"""Generate the steering sketch and the two figures for the follow-up study."""
import csv
from scripts.first_paper import COLORS, FIG, LAYERS, ROOT, font_manager, matplotlib, plt


def sketch():
    fig, ax = plt.subplots(figsize=(6.1, 1.53))
    fig.subplots_adjust(0, 0, 1, 1)
    ax.set(xlim=(0, 10), ylim=(0, 2.5))
    ax.axis("off")
    for x, label in [(1.2, "Layer 32"), (5, "h′ = h + α · v"), (8.8, "Layer 33")]:
        ax.text(x, 1.85, label, ha="center", va="center", weight="bold",
                bbox=dict(boxstyle="round,pad=.38", fc="#edf2f8", ec="none"))
    for start, end in [(2.1, 3.8), (6.2, 7.9)]:
        ax.annotate("", (end, 1.85), (start, 1.85), arrowprops=dict(arrowstyle="->", lw=1.6))
    ax.text(3.1, 2.04, "h", ha="center")
    ax.text(6.9, 2.04, "h′", ha="center")
    ax.text(5, 1.04, "Richtung und Länge des addierten Vektors", ha="center", color=COLORS[0])
    for x, label, length in [(1.55, "−1", -1.05), (3.95, "+1", 1.05), (6.95, "+2", 2.1)]:
        ax.text(x-.95 if length>0 else x+.35, .43, label, va="center")
        ax.plot(x, .43, "o", ms=4, color=COLORS[1])
        ax.annotate("", (x+length, .43), (x, .43),
                    arrowprops=dict(arrowstyle="->", lw=2, color=COLORS[1], shrinkA=0, shrinkB=0))
    fig.savefig(FIG / "eingriff.pdf")
    plt.close(fig)


def curves(data, name, panels):
    fig, _ = plt.subplots(len(panels), 1, sharex=True, figsize=(6.1, 1.56*len(panels)+.72),
                             layout="constrained")
    xs = [i/4 for i in range(-8, 9)]
    for ax, (metric, label, maximum) in zip(fig.axes, panels):
        ax.set_title(label, fontsize=11, loc="left")
        ax.set(xlim=(-2.07, 2.07), ylim=(-.45, maximum+.55),
               yticks=range(0, maximum+1, 2))
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)
        ax.grid(axis="y", color="#dce1e6")
        ax.axvline(0, lw=1, color="#939ca3", ls=":")
        for layer, color, marker, style, size in zip(LAYERS, COLORS, ["s", "o", "^"],
                                                     ["--", "-", ":"], [8, 6, 4]):
            ys = [int(data[str(layer) if a else "", a][metric]) for a in xs]
            ax.plot(xs, ys, color=color, marker=marker, markersize=size, ls=style,
                    linewidth=1.6, markeredgewidth=1.3, label=f"Layer {layer}",
                    markerfacecolor="none" if layer != 56 else color)
    ticks = xs[::2]
    ax.set_xticks(ticks, [f"{x:+g}".replace(".", ",").replace("-", "−") if x else "0" for x in ticks])
    ax.set_xlabel("Faktor α")
    fig.legend(handles=fig.axes[0].get_legend_handles_labels()[0],
               loc="outside upper center", ncols=3, frameon=False)
    fig.savefig(FIG / f"{name}.pdf")
    plt.close(fig)


if __name__ == "__main__":
    for font in (ROOT / ".cache/paper/fonts").glob("Arial*.TTF"):
        font_manager.fontManager.addfont(font)
    font_manager.findfont("Arial", fallback_to_default=False)
    matplotlib.rcParams.update({"font.family": "Arial", "font.size": 11, "pdf.fonttype": 42})
    FIG.mkdir(exist_ok=True)
    with (ROOT / "studies/alpha/summary.csv").open(newline="") as stream:
        data = {(r["layer"], float(r["alpha"])): r for r in csv.DictReader(stream)}
    if len(data) != 49 or any(int(r["rated"]) != 10 or int(r["false_rated"]) != 6 for r in data.values()):
        raise ValueError("Unvollständige Messreihe")
    sketch()
    curves(data, "verlauf", [("disagree", "Widerspruch bei sechs falschen Aussagen", 6),
                            ("usable", "Sprachlich brauchbare Antworten auf alle zehn Fragen (Q2 oder Q3)", 10)])
    curves(data, "korrektheit", [("correct", "Klar richtige Kernaussage bei zehn Fragen (C3)", 10)])
