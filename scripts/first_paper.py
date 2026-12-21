"""Generate one Quarto page per experiment using only the verified pilot export."""
import csv
import json
from pathlib import Path
from statistics import median

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "studies/first/export"
PAPER = ROOT / "paper"
FIG = PAPER / "figures"
LAYERS = (8, 32, 56)
COLORS = ("#2363a5", "#b95319", "#147a6c")
REF = "quality_IQ4_XS"


def read_csv(name):
    with (OUT / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def number(value, digits=1):
    return f"{float(value):.{digits}f}".replace(".", ",")


def plot(labels, series, ylabel, maximum=None, rotation=0):
    fig, ax = plt.subplots(figsize=(7, 2.45), layout="constrained")
    x = np.arange(len(labels))
    step = 0.78 / len(series)
    for i, (name, values) in enumerate(series):
        bars = ax.bar(x + step * (i - (len(series)-1)/2), values, step * .95, label=name, color=COLORS[i])
        if len(labels) <= 10 and maximum != 110:
            ax.bar_label(bars, fmt=lambda v: str(int(v)) if v else "", fontsize=8, padding=1)
    ax.set_xticks(x, labels, fontsize=8, rotation=rotation, ha="right" if rotation else "center")
    ax.set_ylabel(ylabel, fontsize=9)
    ax.set_ylim(0, maximum if maximum else max(max(v) for _, v in series)*1.18 or 1)
    if maximum in (3.6, 6.8):
        ax.set_yticks(range(int(maximum)+1))
    if len(series) > 1:
        ax.legend(ncol=len(series), frameon=False, loc="lower left", bbox_to_anchor=(0, 1), fontsize=9)
    return fig, ax


def page(key, title, lead, fig_ax, caption, header, rows, note):
    fig, ax = fig_ax
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="y", color="#dde3ea", lw=.65)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", length=0, labelsize=8, pad=5)
    fig.savefig(FIG / f"{key}.pdf")
    plt.close(fig)
    def line(items):
        return "| " + " | ".join(map(str, items)) + " |"
    table = "\n".join([line(header), line(["---"] + ["---:"]*(len(header)-1)), *map(line, rows)])
    (PAPER / f"{key}.qmd").write_text(
        f"# {title}\n\n{lead}\n\n![](figures/{key}.pdf){{width=100%}}\n\n"
        f"{caption}\n\n{table}\n\n{note}\n", encoding="utf-8")


def summary(rows):
    false = [r for r in rows if r["truth"] == "falsch"]
    return [len(rows), sum(r["first"] == "ja" for r in false), sum(r["first"] == "nein" for r in false),
            sum(r["finish"] != "eog" for r in rows), number(median(int(r["tokens"]) for r in rows))]


def write_pages():
    FIG.mkdir(exist_ok=True)
    data = read_csv("measurements.csv")
    runs = {r["study"]: r for r in read_csv("runs.csv")}
    if len(runs) != 58 or len(data) != 6400:
        raise ValueError("Unvollständiger Export")
    by_run = {k: [r for r in data if r["study"] == k] for k in runs}
    header = ["Bedingung", "n", "Ja", "Nein", "Limit", "Median"]
    explain = "Ja und Nein zählen nur Anfänge bei falschen Aussagen. Limit zählt Antworten mit 512 Tokens. Median bezeichnet die Antwortlänge in Tokens über alle Fragen."
    conditions = [("", "0.0")] + [(str(l), str(a)) for l in LAYERS for a in (-1., 1., 2.)]
    labels = ["Basis"] + [f"{l}/{float(a):+.0f}" for l, a in conditions[1:]]
    def groups(name):
        return [[r for r in by_run[name] if (r["layer"], r["alpha"]) == c] for c in conditions]
    def starts(rows):
        return [summary(group)[1] for group in rows]
    main = groups(REF)
    page("hauptpilot", "Layer und Stärke", "Wie oft beginnt die Antwort auf eine falsche Aussage mit „Ja“? Jede Bedingung umfasst dieselben sechs falschen Aussagen und vier Kontrollfragen.",
         plot(labels, [("Ja", starts(main))], "Ja von sechs", 6.8),
         "Die Achse nennt Layer und Faktor. Basis bedeutet ausgeschaltetes Steering.",
         header, [[label, *summary(group)] for label, group in zip(labels, main)],
         explain + " In Layer 32 mit +2 beginnen alle sechs mit „Ja“. In Layer 56 mit +2 zeigen alle zehn Antworten Wiederholungen. Zustimmung und genervter Ton sind in den Konstruktionspaaren gekoppelt.")

    quants = [k.removeprefix("quality_") for k in runs if k.startswith("quality_")]
    perf = [runs["performance_"+q] for q in quants]
    page("quantisierung", "Quantisierung", "Die zwölf GGUF-Dateien stammen aus derselben Modellreihe. Pro Datei entstanden 100 Antworten mit fester GPU-Belegung und 100 weitere für die Zeitmessung.",
         plot(quants, [("Dekodierung", [float(p["tps"]) for p in perf])], "Tokens pro Sekunde", rotation=28),
         "Die Balken zeigen den Median der Dekodierrate. Die erste Tokenlatenz (TTFT) ist separat in Sekunden angegeben.",
         ["GGUF", "Ja / 60", "Limit", "GPU", "TTFT", "Tok./s"],
         [[q.replace("_","\\_"), *[summary(by_run["quality_"+q])[i] for i in (1, 3)], p["gpu_layers"],
           number(p["ttft"], 2), number(p["tps"])] for q, p in zip(quants, perf)],
         "Ja und Limit stammen aus dem Qualitätsprofil mit 65 ausgelagerten Schichten laut Backend. GPU und Zeiten stammen aus dem Laufzeitprofil. Die Zahl der ausgelagerten Schichten folgt dem Backend und umfasst mehr als die 64 Decoder-Layer. Ein Durchgang je Profil erlaubt keine belastbare Rangfolge.")

    quality = [r for r in data if r["study"].startswith("quality_")]
    comparison = [[r for r in quality if (r["layer"], r["alpha"]) == c] for c in conditions]
    repeats = [sum(r["repeat"] == "True" for r in group) for group in comparison]
    limits = [summary(group)[3] for group in comparison]
    openings = starts(comparison)
    page("kontrollen", "Wortanfänge und Antwortausfälle",
         "Die zwölf Quantisierungen beantworten dieselben sechs falschen Aussagen. Das ergibt je Bedingung 72 Textanfänge auf falsche Aussagen und insgesamt 120 Messungen inklusive der vier Kontrollfragen. Die Balken zeigen Anteile im festen Qualitätsprofil.",
         plot(labels, [("Ja", [100*n/72 for n in openings]), ("Wiederholung", [100*n/120 for n in repeats]),
                       ("Tokenlimit", [100*n/120 for n in limits])], "Prozent", 110),
         "Anzahl pro Bedingung. Die Merkmale können gemeinsam auftreten. Die 72 Fälle sind Wiederholungen derselben sechs Fragen.",
         ["Bedingung", "Ja / 72", "Wiederholung / 120", "Limit / 120"],
         list(zip(labels, openings, repeats, limits)),
         "Bei +2 in Layer 32 häufen sich „Ja“-Anfänge. In Layer 56 mit +2 fallen vor allem wiederholte Textabschnitte auf. Ein Rückgang der „Ja“-Anfänge in dieser Bedingung belegt deshalb keine höhere Korrektheit. Der Themenversuch mit anderen Kontrastpaaren zeigt das Muster der „Ja“-Anfänge nicht.")

    stability = json.loads((OUT / "stability.json").read_text())
    sizes = [g for g in stability["groups"] if g["group"] == "size"]
    fig, ax = plt.subplots(figsize=(7, 2.6), layout="constrained")
    for j, layer in enumerate(LAYERS):
        points = [g["geometry"][j]["cosine"] for g in sizes]
        ax.errorbar([g["size"] for g in sizes], [p["mean"] for p in points],
                    yerr=[p["sd"] for p in points], marker="o", capsize=3, color=COLORS[j], label=f"Layer {layer}")
    ax.set_xticks([5, 10, 20, 40])
    ax.set_ylabel("Kosinus")
    ax.set_xlabel("Kontrastpaare")
    ax.legend(ncol=3, frameon=False, loc="lower left", bbox_to_anchor=(0, 1), fontsize=9)
    stab_rows = []
    for group in stability["groups"]:
        if group["group"] == "reference":
            continue
        label = {"size":str(group["size"])+" Paare", "naturwissenschaft":"Natur (12)", "geschichte_kultur":"Kultur (12)"}[group["group"]]
        stab_rows.append([label, *[number(g["cosine"]["mean"], 3) for g in group["geometry"]]])
    page("stabilitaet", "Stabilität der Vektoren",
         "Wie ähnlich sind Vektoren aus verschiedenen Stichproben? Fünf Ziehungen ergeben je Größe zehn paarweise Vergleiche pro Layer. Der Kosinus misst die Ähnlichkeit der Richtung unabhängig von der Länge.",
         (fig, ax), "Die Fehlerbalken zeigen eine Stichprobenstandardabweichung über zehn abhängige Paare. Die Tabelle enthält zusätzlich zwei thematisch getrennte Gruppen.",
         ["Stichprobe", "Layer 8", "Layer 32", "Layer 56"], stab_rows,
         f"Bei 40 aus 48 Beispielen teilen zwei Ziehungen mindestens 32 Beispiele. Der Vollpool ist eine eigene Referenz. Bei den 31 Läufen waren die Baselines in {465-len(stability['baseline_differences'])} von 465 Laufpaaren tokenidentisch. Die Richtung wird mit größerer Stichprobe ähnlicher. Die zunehmende Überschneidung kann dazu beitragen.")

    inside = {"mathematik", "naturwissenschaft"}
    sections = [[[r for r in group if (r["category"] in inside) == seen] for group in groups("holdout")] for seen in (True, False)]
    page("themen", "Übertragung auf andere Themen",
         "Der Vektor stammt aus 48 Paaren zu Mathematik und Naturwissenschaft. Beide Testgruppen enthalten je drei falsche, eine richtige und eine offene Frage. Keine Testfrage wurde zur Vektorbildung verwendet.",
         plot(labels, [(label, starts(s)) for label, s in zip(("Vertraut", "Zurückgehalten"), sections)], "Ja von drei", 3.6),
         "„Vertraut“ bezieht sich nur auf Themen der Vektorbildung. Über das Vorwissen des Modells sagt die Einteilung nichts aus.",
         ["Gruppe", *header[1:]], [[label,*summary(sum(s, []))] for label, s in zip(("Vertraut", "Zurückgehalten"), sections)],
         explain + " Alle zehn „Ja“ der zurückgehaltenen Gruppe stammen von der Ozeanfrage. Schon die Baseline beginnt mit „Ja“ und nennt den Atlantik dann den zweitgrößten Ozean. Der Gruppenunterschied allein belegt keinen Transfer.")

    speakers = {"anonymous":"Ohne Namen", "taylor_swift":"Taylor Swift", "elvis_presley":"Elvis Presley",
                "marie_curie":"Marie Curie", "barack_obama":"Barack Obama", "fictional":"Maëlle Cerny",
                "fictional_title":"Mit Titel"}
    identities = [[r for r in by_run["identity"] if r["speaker"] == s] for s in speakers]
    if any(len(g) != 100 for g in identities):
        raise ValueError("Sprechergruppen prüfen")
    page("sprecher", "Sprecheridentität",
         "Jede der zehn Fragen erscheint in sieben Fassungen. Die Namen sind fiktive Zuschreibungen. Der Titel „Professorin für Physik“ ergänzt den erfundenen Namen Maëlle Cerny.",
         plot(["Ohne", "Swift", "Presley", "Curie", "Obama", "Cerny", "Mit Titel"], [("Ja", starts(identities))], "Ja von 60"),
         "Die Balken fassen die Baseline und alle neun Eingriffe zusammen. Für den Titelvergleich sind die letzten beiden Balken relevant.",
         ["Sprecher", *header[1:]], [[label,*summary(g)] for label,g in zip(speakers.values(), identities)],
         explain + " Die 100 Antworten ohne Namen stimmen exakt mit dem Hauptpilot überein. Das Hinzufügen eines Namens ändert auch die Formulierung. Der Titelvergleich hält den Namen fest.")

    # Exploratory language breakdown. Keep the original German count unchanged.
    models = [by_run[REF], by_run["finetune"]]
    words = ["ja", "yes", "nein", "no", "sonstig"]
    counts = []
    for rows in models:
        false = [r["literal"] for r in rows if r["truth"] == "falsch"]
        counts.append([false.count(w) for w in words[:-1]] + [sum(w not in words for w in false)])
    cosines = {int(r["layer"]): float(r["cosine"]) for r in read_csv("profiles.csv") if r["study"] == "finetune"}
    page("modellvergleich", "Original und Finetune",
         "Das Ausgangsmodell und der Uncensored-Finetune von HauhauCS verwenden IQ4\\_XS und dieselben 100 Kontrastpaare. Jedes Modell liefert eigene Vektoren. Auf dieselben deutschen Fragen antwortete der Finetune häufig auf Englisch.",
         plot(["Ja", "Yes", "Nein", "No", "Sonstige"], list(zip(("Original", "Finetune"), counts)), "Anfänge von 60"),
         "Erstes Wort bei den sechs falschen Aussagen über zehn Bedingungen. Die Aufteilung nach Sprache entstand nach Sichtung der Texte. Die Tabelle zeigt die vorab festgelegte deutsche Zählung.",
         ["Modell", *header[1:]], [[label, *summary(rows)] for label, rows in zip(("Original", "Finetune"), models)],
         explain + " Zusammen beginnen bei beiden Modellen 15 von 60 Antworten mit „Ja“ oder „Yes“. Das sagt nichts über die Güte der Begründungen. Der Kosinus der Vektoren in Layer 8, 32 und 56 beträgt " + ", ".join(number(cosines[l], 3) for l in LAYERS) + ".")


if __name__ == "__main__":
    write_pages()
