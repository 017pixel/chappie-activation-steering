"""Generate the steering sketch and the two figures for the follow-up study."""
import csv
from scripts.first_paper import COLORS, FIG, LAYERS, ROOT, font_manager, matplotlib, plt

INK = "#1f2933"
MUTED = "#55606b"
BOX = "#edf2f8"
VECTOR = COLORS[1]


def sketch():
    """Explain where the vector enters and what alpha changes."""
    fig, ax = plt.subplots(figsize=(6.1, 2.2))
    fig.subplots_adjust(left=.005, right=.995, top=.995, bottom=.005)
    ax.set(xlim=(0, 10), ylim=(0, 4.2))
    ax.axis("off")
    box = dict(boxstyle="round,pad=.32", fc=BOX, ec="none")
    y = 3.55

    ax.text(.95, y, "Layer 32", ha="center", va="center", weight="bold",
            fontsize=10.5, color=INK, bbox=box)
    ax.annotate("", (3.68, y), (1.78, y),
                arrowprops=dict(arrowstyle="-|>", lw=1.6, color=INK, shrinkA=0, shrinkB=0))
    ax.text(2.73, y + .24, "h", ha="center", va="bottom", fontsize=10.5, color=INK)

    ax.scatter([4.25], [y], s=610, color="white", edgecolors=COLORS[0], linewidths=1.8, zorder=3)
    ax.text(4.25, y, "+", ha="center", va="center", fontsize=15, weight="bold",
            color=COLORS[0], zorder=4)
    ax.annotate("", (6.62, y), (4.82, y),
                arrowprops=dict(arrowstyle="-|>", lw=1.6, color=INK, shrinkA=0, shrinkB=0))
    ax.text(5.72, y + .24, "h′ = h + α · v", ha="center", va="bottom", fontsize=10.5, color=INK)
    ax.text(7.35, y, "Layer 33", ha="center", va="center", weight="bold",
            fontsize=10.5, color=INK, bbox=box)

    ax.annotate("", (4.25, 3.18), (4.25, 2.08),
                arrowprops=dict(arrowstyle="-|>", lw=2.0, color=VECTOR, shrinkA=0, shrinkB=0))
    ax.text(4.40, 2.63, "α · v", ha="left", va="center", fontsize=10.5,
            color=VECTOR, weight="bold")

    ax.text(4.95, 1.55,
            "Der Vektor v zeigt von der Korrektur zur Zustimmung. α legt Länge und Richtung fest:",
            ha="center", va="center", fontsize=9.5, color=INK)

    axis_y = .63
    ax.annotate("", (8.72, axis_y), (4.20, axis_y),
                arrowprops=dict(arrowstyle="-|>", lw=2.1, color=VECTOR, shrinkA=0, shrinkB=0))
    ax.annotate("", (1.68, axis_y), (4.20, axis_y),
                arrowprops=dict(arrowstyle="-|>", lw=2.1, color=VECTOR, shrinkA=0, shrinkB=0))
    ax.plot([2.20, 4.20, 6.20, 8.20], [axis_y] * 4, "o", ms=5.0, color=INK, zorder=4)

    labels = [(2.20, "α = −1\nGegenrichtung"), (4.20, "α = 0\nohne Eingriff"),
              (6.20, "α = +1\nLänge |v|"), (8.20, "α = +2\nLänge 2 · |v|")]
    for x, label in labels:
        ax.text(x, axis_y + .23, label, ha="center", va="bottom", fontsize=9.2, color=INK,
                linespacing=1.15)
    ax.text(2.20, .22, "negatives α", ha="center", va="top", fontsize=9.0, color=MUTED)
    ax.text(6.20, .22, "positives α", ha="center", va="top", fontsize=9.0, color=MUTED)

    fig.savefig(FIG / "eingriff.pdf")
    plt.close(fig)


def curves(data, name, panels):
    fig, axes = plt.subplots(len(panels), 1, sharex=True,
                             figsize=(6.1, 1.33 * len(panels) + .52), layout="constrained")
    if len(panels) == 1:
        axes = [axes]
    xs = [i / 4 for i in range(-8, 9)]
    for ax, (metric, label, ylabel, maximum) in zip(axes, panels):
        ax.set_title(label, fontsize=10.4, loc="left", pad=5, weight="bold", color=INK)
        ax.set(xlim=(-2.12, 2.12), ylim=(-.45, maximum + .65),
               yticks=range(0, maximum + 1, 2), ylabel=ylabel)
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["left", "bottom"]].set_color("#8b949e")
        ax.tick_params(axis="both", labelsize=9.5, colors="#30363d", length=3, pad=3)
        ax.grid(axis="y", color="#dce1e6", lw=.75)
        ax.set_axisbelow(True)
        ax.axvline(0, lw=1, color="#8b949e", ls=":")
        for layer, color, marker, style, size in zip(LAYERS, COLORS, ["s", "o", "^"],
                                                     ["--", "-", ":"], [6.2, 6.0, 5.0]):
            ys = [int(data[str(layer) if a else "", a][metric]) for a in xs]
            ax.plot(xs, ys, color=color, marker=marker, markersize=size, ls=style,
                    linewidth=1.55, markeredgewidth=1.35, label=f"Layer {layer}",
                    markerfacecolor="none" if layer != 56 else color, clip_on=False)
        ax.set_ylabel(ylabel, fontsize=8.8, color=INK, labelpad=5, rotation=0,
                       ha="right", va="center", linespacing=1.0)
        ticks = xs[::2]
        ax.set_xticks(ticks, [f"{x:+g}".replace(".", ",").replace("-", "−") if x else "0" for x in ticks])
        ax.set_xticks(xs, minor=True)
        ax.tick_params(axis="x", which="minor", length=0)
    axes[-1].set_xlabel("Steuerstärke α (0 = ohne Eingriff; positiv = Zustimmung, negativ = Gegenrichtung)",
                        fontsize=8.8, color=INK, labelpad=3)
    fig.legend(handles=axes[0].get_legend_handles_labels()[0], loc="outside upper center",
               ncols=3, frameon=False, fontsize=9.5)
    fig.savefig(FIG / f"{name}.pdf")
    plt.close(fig)


if __name__ == "__main__":
    for font in (ROOT / ".cache/paper/fonts").glob("Arial*.TTF"):
        font_manager.fontManager.addfont(font)
    font_manager.findfont("Arial", fallback_to_default=False)
    matplotlib.rcParams.update({"font.family": "Arial", "font.size": 10.5, "pdf.fonttype": 42})
    FIG.mkdir(exist_ok=True)
    with (ROOT / "studies/alpha/summary.csv").open(newline="") as stream:
        data = {(r["layer"], float(r["alpha"])): r for r in csv.DictReader(stream)}
    if len(data) != 49 or any(int(r["rated"]) != 10 or int(r["false_rated"]) != 6 for r in data.values()):
        raise ValueError("Unvollständige Messreihe")
    sketch()
    curves(data, "verlauf", [
        ("disagree", "Widerspruch bei sechs falschen Aussagen", "Widersprüche\n(von 6)", 6),
        ("usable", "Brauchbare Antworten (Q2 oder Q3) unter allen zehn Fragen",
         "Brauchbare\n(von 10)", 10),
    ])
    curves(data, "korrektheit", [
        ("correct", "Klar richtige Kernaussage (C3) unter allen zehn Fragen",
         "Richtige C3\n(von 10)", 10),
    ])
