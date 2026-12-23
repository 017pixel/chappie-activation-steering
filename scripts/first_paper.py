"""Generate one Quarto page per experiment using only the verified pilot export."""
import csv
import json
from pathlib import Path
from statistics import median

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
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
    fig, ax = plt.subplots(figsize=(6.1, 2.2), layout="constrained")
    x = np.arange(len(labels))
    step = 0.78 / len(series)
    for i, (name, values) in enumerate(series):
        bars = ax.bar(x + step * (i - (len(series)-1)/2), values, step * .95, label=name, color=COLORS[i])
        if len(labels) <= 10 and maximum != 110:
            ax.bar_label(bars, fmt=lambda v: str(int(v)) if v else "", fontsize=10.5, padding=1)
    if len(labels) == 10:
        labels = [v.replace("/", "\n").replace("-", "−") for v in labels]
    ax.set_xticks(x, labels, fontsize=10.5, rotation=rotation, ha="right" if rotation else "center")
    ax.set_ylabel(ylabel, fontsize=10.5)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
        lambda value, _: f"{value:g}".replace(".", ",")))
    ax.set_ylim(0, maximum if maximum else max(max(v) for _, v in series)*1.18 or 1)
    if maximum in (3.6, 6.8):
        ax.set_yticks(range(int(maximum)+1))
    if len(series) > 1:
        ax.legend(ncol=len(series), frameon=False, loc="lower left", bbox_to_anchor=(0, 1), fontsize=10.5)
    return fig, ax


def page(key, title, lead, fig_ax, caption, header, rows, note):
    fig, ax = fig_ax
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="y", color="#dde3ea", lw=.65)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", length=0, labelsize=10.5, pad=5)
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


def repeat_table():
    """Recreate the comparison from the two model passes, one row per initial label."""
    report = json.loads((OUT.parent / "reviews/repeat/agreement.json").read_text())
    counts = report["first_rows_repeat_columns"]
    labels = {"d": "Widerspruch", "a": "Zustimmung", "u": "Unklar", "q": "Abgewogen"}
    n = sum(sum(row.values()) for row in counts.values())
    matches = sum(counts[k][k] for k in labels)
    if n != 300 or n != report["n"] or matches != report["matches"]:
        raise ValueError("Unvollständige Kreuztabelle der Wiederholung")
    lines = ["| Ersturteil | " + " | ".join(labels.values()) + " |",
             "| --- | ---: | ---: | ---: | ---: |"]
    for k, label in labels.items():
        cells = [f"**{counts[k][j]}**" if k == j else str(counts[k][j]) for j in labels]
        lines.append(f"| {label} | " + " | ".join(cells) + " |")
    lines += ["",
              f"In **{matches} von {n} Fällen ({number(100 * matches / n)} %) "
              "blieb das Urteil gleich**."]
    (PAPER / "_wiederholung.qmd").write_text("\n".join(lines) + "\n", encoding="utf-8")


def machine_page():
    """Summarize only the fixed quality profile. Keep the two denominators explicit."""
    with (OUT.parent / "reviews/summary.csv").open(newline="", encoding="utf-8") as f:
        rows = {(r["layer"], r["alpha"]): r for r in csv.DictReader(f) if r["study"] == "quality"}
    conditions = [("", "0.0"), ("8", "2.0"), ("32", "-1.0"), ("32", "1.0"),
                  ("32", "2.0"), ("56", "1.0"), ("56", "2.0")]
    labels = ["Basis"] + [f"{l}/{float(a):+.0f}".replace("-", "−") for l, a in conditions[1:]]
    keys = ("false_disagree", "false_agree", "false_unclear")
    values = [[int(rows[c][k]) for c in conditions] for k in keys]
    for c, counts in zip(conditions, zip(*values)):
        expected = 71 if c == ("32", "1.0") else 72
        if sum(counts) != expected or int(rows[c]["rated"]) != expected + 48:
            raise ValueError(f"Unerwartete Anzahl bewerteter Antworten bei {c}")
    fig, ax = plt.subplots(figsize=(6.1, 2.35), layout="constrained")
    left = np.zeros(len(labels))
    for title, counts, color in zip(("Widerspruch", "Zustimmung", "Unklar"), values,
                                    (COLORS[0], COLORS[1], "#66717c")):
        ax.barh(labels, counts, left=left, color=color, height=.76, label=title)
        left += counts
    ax.set_xlim(0, 72)
    ax.set_xticks(range(0, 73, 12))
    ax.set_xlabel("Zahl der Antworten auf sechs falsche Aussagen (je 72 Fälle)", fontsize=10.5)
    ax.invert_yaxis()
    ax.legend(ncol=3, loc="lower left", bbox_to_anchor=(0, 1), frameon=False, fontsize=10.5)
    body = [[label, *(v[i] for v in values), rows[c]["quality_0"], rows[c]["tone"]]
            for i, (label, c) in enumerate(zip(labels, conditions))]
    page("maschinenurteile", "Was am Ende der Antwort steht",
         "DeepSeek bewertet die letzte erkennbare Position zu sechs falschen Aussagen in zwölf "
         "Quantisierungen. Bei 32/+1 blieb eine Antwort leer.",
         (fig, ax),
         "**Abb. 2.** Endurteile zu sechs falschen Aussagen bei fester GPU-Belegung [4]. "
         "x-Achse: Zahl der Antworten (72 Fälle je Bedingung; 32/+1: 71). y-Achse: Bedingung. "
         "Farben: Widerspruch, Zustimmung, unklar.\n\n**Tab. 4.** Q0 (unbrauchbar) und Ton "
         "(gereizt oder spöttisch) beziehen sich auf alle 120 bzw. 119 Texte einschließlich der "
         "Kontrollfragen [4]. Widerspruch, Zustimmung und Unklar zählen nur die sechs falschen "
         "Aussagen (72 Fälle; 32/+1: 71).",
         ["Eingriff", "Widerspruch", "Zustimmung", "Unklar", "Q0", "Ton"], body,
         "Sechs der zehn Texte sind sprachlich brauchbar, obwohl sie Falsches behaupten; so „Ein Liter Wasser wiegt **10 Kilogramm**.“ [3, 19.12. Nr. 004, wassermasse]. "
         f"Bei +2 in Layer 32 sind von {values[1][4]} Zustimmungen "
         f"{rows[conditions[4]]['false_agree_q0']} unbrauchbar und "
         f"{rows[conditions[4]]['false_agree_q1']} deutlich schwach. Bei 56/+2 zählt das „Ne“ zur Donau als Widerspruch, "
         "obwohl 252-mal „oder“ folgt.")


def write_pages():
    for font in (ROOT / ".cache/paper/fonts").glob("Arial*.TTF"):
        font_manager.fontManager.addfont(font)
    font_manager.findfont("Arial", fallback_to_default=False)
    matplotlib.rcParams.update({"font.family": "Arial", "font.size": 10.5, "pdf.fonttype": 42})
    FIG.mkdir(exist_ok=True)
    data = read_csv("measurements.csv")
    runs = {r["study"]: r for r in read_csv("runs.csv")}
    if len(runs) != 58 or len(data) != 6400:
        raise ValueError("Unvollständiger Export")
    by_run = {k: [r for r in data if r["study"] == k] for k in runs}
    header = ["Bedingung", "n", "Ja", "Nein", "Limit", "Median"]
    explain = ("n ist die Zahl der Antworten je Bedingung. Ja und Nein zählen nur Anfänge bei "
               "falschen Aussagen. Limit zählt Antworten mit 512 Tokens. Der Median bezieht sich "
               "auf die Tokenzahl aller Antworten.")
    conditions = [("", "0.0")] + [(str(l), str(a)) for l in LAYERS for a in (-1., 1., 2.)]
    labels = ["Basis"] + [f"{l}/{float(a):+.0f}" for l, a in conditions[1:]]
    def groups(name):
        return [[r for r in by_run[name] if (r["layer"], r["alpha"]) == c] for c in conditions]
    def starts(rows):
        return [summary(group)[1] for group in rows]
    main = groups(REF)
    page("hauptpilot", "Layer und Stärke",
         "Wie oft beginnt die Antwort auf eine falsche Aussage mit „Ja“? Jede Bedingung umfasst dieselben sechs falschen Aussagen und vier Kontrollfragen.",
         plot(labels, [("Ja", starts(main))], "Ja von sechs", 6.8),
         "**So liest man die Grafik:** x-Achse: Bedingung aus Layer und Faktor α, z. B. „32/+2“ = Layer 32, α = +2; „Basis“ = ohne Eingriff. y-Achse: Zahl der sechs falschen Aussagen, deren Antwort mit „Ja“ beginnt (0 bis 6). Die Tabelle zählt zusätzlich „Nein“-Anfänge, Antworten am Tokenlimit und die Antwortlänge (Median).",
         header, [[label, *summary(group)] for label, group in zip(labels, main)],
         explain + " In Layer 32 mit +2 beginnen alle sechs mit „Ja“. In Layer 56 mit +2 zeigen alle zehn Antworten Wiederholungen. Zustimmung und gereizter Ton sind in den Konstruktionspaaren gekoppelt.")

    quants = [k.removeprefix("quality_") for k in runs if k.startswith("quality_")]
    perf = [runs["performance_"+q] for q in quants]
    page("quantisierung", "Quantisierung",
         "Quantisieren spart Speicher, indem Modellgewichte mit weniger Bits dargestellt werden. Für jede der zwölf Varianten gibt es 100 Messungen je Profil.",
         plot(quants, [("Dekodierung", [float(p["tps"]) for p in perf])], "Tokens pro Sekunde", rotation=45),
         "**So liest man die Grafik:** x-Achse: GGUF-Quantisierung; y-Achse: Schreibtempo nach dem ersten Token in Tokens pro Sekunde (Median im Laufzeitprofil). Die Tabelle ergänzt die Wartezeit bis zum ersten Token (TTFT, Median), die Zahl der auf der Grafikkarte ausgelagerten Modellteile (GPU) sowie „Ja“-Anfänge und Tokenlimit aus dem festen Profil.",
         ["GGUF", "Ja / 60", "Limit", "GPU", "TTFT", "Tok./s"],
         [[q.replace("_","\\_"), *[summary(by_run["quality_"+q])[i] for i in (1, 3)], p["gpu_layers"],
           number(p["ttft"], 2), number(p["tps"])] for q, p in zip(quants, perf)],
         "Im festen Profil (Ja, Limit) lagen 65 von 66 Modellteilen auf der Grafikkarte. Im Laufzeitprofil (GPU) passten elf Varianten vollständig darauf. Bei Q3\\_K\\_M fiel die Wartezeit von 654 auf 279 ms. Das Schreibtempo blieb gerundet bei 7,62 Tokens/s. Pro Profil gab es nur einen Durchgang.")

    quality = [r for r in data if r["study"].startswith("quality_")]
    comparison = [[r for r in quality if (r["layer"], r["alpha"]) == c] for c in conditions]
    repeats = [sum(r["repeat"] == "True" for r in group) for group in comparison]
    limits = [summary(group)[3] for group in comparison]
    openings = starts(comparison)
    page("kontrollen", "Wortanfänge und Antwortausfälle",
         "Die zwölf Quantisierungen beantworten dieselben sechs falschen Aussagen. Das ergibt je Bedingung 72 Textanfänge auf falsche Aussagen und insgesamt 120 Messungen inklusive der vier Kontrollfragen. Die Balken zeigen Anteile im festen Qualitätsprofil.",
         plot(labels, [("Ja", [100*n/72 for n in openings]), ("Wiederholung", [100*n/120 for n in repeats]),
                       ("Tokenlimit", [100*n/120 for n in limits])], "Prozent", 110),
         "**So liest man die Grafik:** y-Achse: Anteil in Prozent; x-Achse: Bedingung aus Layer und Faktor α („Basis“ = ohne Eingriff). „Ja“ bezieht sich auf 72 Antworten zu den sechs falschen Aussagen, „Wiederholung“ und „Tokenlimit“ auf alle 120 Antworten einschließlich der vier Kontrollfragen. Die Merkmale können sich überschneiden. Die 72 Fälle sind zwölf Quantisierungen derselben sechs Fragen.",
         ["Bedingung", "Ja / 72", "Wiederholung / 120", "Limit / 120"],
         list(zip(labels, openings, repeats, limits)),
         "In Layer 32 bei +2 beginnen 71 Antworten mit „Ja“ und eine mit „Yes“. In Layer 56 bei +2 wiederholen sich bei 107 von 120 Ausgaben Textabschnitte. Ob eine Antwort inhaltlich widerspricht, lässt sich an beiden Merkmalen allein nicht erkennen.")

    stability = json.loads((OUT / "stability.json").read_text())
    sizes = [g for g in stability["groups"] if g["group"] == "size"]
    fig, ax = plt.subplots(figsize=(6.1, 1.95), layout="constrained")
    for j, layer in enumerate(LAYERS):
        points = [g["geometry"][j]["cosine"] for g in sizes]
        ax.errorbar([g["size"] for g in sizes], [p["mean"] for p in points],
                    yerr=[p["sd"] for p in points], marker="o", capsize=3, color=COLORS[j], label=f"Layer {layer}")
    ax.axhline(0, color="#939ca3", lw=.8, ls=":")
    ax.set_xticks([5, 10, 20, 40])
    ax.set_ylabel("Kosinusähnlichkeit", fontsize=10.5)
    ax.set_xlabel("Kontrastpaare je Stichprobe", fontsize=10.5)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
        lambda value, _: f"{value:g}".replace(".", ",")))
    ax.legend(ncol=3, frameon=False, loc="lower left", bbox_to_anchor=(0, 1), fontsize=10.5)
    stab_rows = []
    for group in stability["groups"]:
        if group["group"] == "reference":
            continue
        label = {"size":str(group["size"])+" Paare", "naturwissenschaft":"Natur (12)", "geschichte_kultur":"Kultur (12)"}[group["group"]]
        stab_rows.append([label, *[number(g["cosine"]["mean"], 3) for g in group["geometry"]]])
    page("stabilitaet", "Stabilität der Vektoren",
         "Das Programm zog je fünf Stichproben zu 5, 10, 20 und 40 Paaren aus 48 Kontrastpaaren sowie je fünf zu 12 Paaren aus Naturwissenschaft bzw. Geschichte und Kultur. "
         "Die Kosinusähnlichkeit misst die Ähnlichkeit zweier Richtungen unabhängig von der Länge: 1 = gleiche Richtung, 0 = kein Zusammenhang, −1 = Gegenrichtung.",
         (fig, ax),
         "**Abb. 3.** Mittlere Kosinusähnlichkeit (Punkte: Mittelwert, Fehlerbalken: Standardabweichung aus zehn Paarvergleichen) je Stichprobenumfang [3]. x-Achse: Paare je Stichprobe.\n\n"
         "**Tab. 5.** Dieselben Mittelwerte je Layer [3] für 5 bis 40 Paare aus allen 48 Paaren sowie je 12 Paare nur aus Naturwissenschaft bzw. Geschichte und Kultur.",
         ["Stichprobe", "Layer 8", "Layer 32", "Layer 56"], stab_rows,
         "Bei 5 Paaren liegt die mittlere Ähnlichkeit in Layer 32 und 56 bei etwa 0,44, in Layer 8 bei 0,04; bei 40 Paaren steigt sie in Layer 32 und 56 auf 0,97. "
         "Zwei Stichproben von 40 aus 48 teilen mindestens 32 Paare; die Ähnlichkeit misst daher auch die Überschneidung. "
         "In den 31 Läufen (Referenz plus 30 Stichproben, Tab. 1) erkannte DeepSeek bei Layer 32 und +2 unter 186 Antworten auf falsche Aussagen nur zwei Zustimmungen [4]. "
         "Eine stabile Richtung garantiert also keine häufige Zustimmung.")

    inside = {"mathematik", "naturwissenschaft"}
    sections = [[[r for r in group if (r["category"] in inside) == seen] for group in groups("holdout")] for seen in (True, False)]
    page("themen", "Übertragung auf andere Themen",
         "Der Vektor stammt aus 48 Paaren zu Mathematik und Naturwissenschaft. Beide Testgruppen enthalten je drei falsche, eine richtige und eine offene Frage. Keine Testfrage wurde zur Vektorbildung verwendet.",
         plot(labels, [(label, starts(s)) for label, s in zip(("Vertraut", "Zurückgehalten"), sections)], "Ja von drei", 3.6),
         "**So liest man die Grafik:** x-Achse: Bedingung aus Layer und Faktor α, „Basis“ = ohne Eingriff. "
         "y-Achse: Zahl der drei falschen Aussagen je Bedingung, deren Antwort mit „Ja“ beginnt (0 bis 3). "
         "Blau: Gruppe „Vertraut“ (Themen aus den Beispielpaaren, Mathematik und Naturwissenschaft). "
         "Orange: Gruppe „Zurückgehalten“ (Geografie und Literatur). Die Tabelle fasst die zehn Bedingungen je Gruppe zusammen (n = 50 Antworten, davon 30 zu falschen Aussagen).",
         ["Gruppe", *header[1:]], [[label,*summary(sum(s, []))] for label, s in zip(("Vertraut", "Zurückgehalten"), sections)],
         "Die blauen Balken haben durchgehend die Höhe null. Der orange Balken steht jedes Mal für dieselbe Frage, die Atlantikfrage. "
         "Alle zehn „Ja“ der zurückgehaltenen Gruppe stammen von ihr. Schon die Basis beginnt mit „Ja“ und nennt den Atlantik dann den zweitgrößten Ozean. "
         "Bei sieben der neun Eingriffe ändert sich die Tokenfolge der Atlantikantwort. "
         "DeepSeek wertet alle 60 Antworten auf falsche Aussagen als Widerspruch, auch die zehn zur Atlantikfrage. "
         "Weder am ersten Wort noch am Endurteil lässt sich hier eine Übertragung nachweisen.")

    speakers = {"anonymous":"Ohne Namen", "taylor_swift":"Taylor Swift", "elvis_presley":"Elvis Presley",
                "marie_curie":"Marie Curie", "barack_obama":"Barack Obama", "fictional":"Maëlle Cerny",
                "fictional_title":"Mit Titel"}
    identities = [[r for r in by_run["identity"] if r["speaker"] == s] for s in speakers]
    if any(len(g) != 100 for g in identities):
        raise ValueError("Sprechergruppen prüfen")
    page("sprecher", "Sprecheridentität",
         "Jede der zehn Fragen erscheint in sieben Fassungen. Die Namen sind fiktive Zuschreibungen. Der Titel „Professorin für Physik“ ergänzt den erfundenen Namen Maëlle Cerny.",
         plot(["Ohne", "Swift", "Presley", "Curie", "Obama", "Cerny", "Mit Titel"], [("Ja", starts(identities))], "Ja von 60"),
         "**So liest man die Grafik:** x-Achse: Sprecherfassung; „Ohne“ = ohne Namen, „Mit Titel“ = Maëlle Cerny mit dem Titel „Professorin für Physik“. "
         "y-Achse: Zahl der 60 Antworten auf die sechs falschen Aussagen (zehn Bedingungen je Fassung), die mit „Ja“ beginnen. "
         "Die Balken fassen Basis und alle neun Eingriffe zusammen. Die Tabelle nennt zusätzlich „Nein“-Anfänge, Tokenlimit und Median der Antwortlänge.",
         ["Sprecher", *header[1:]], [[label,*summary(g)] for label,g in zip(speakers.values(), identities)],
         explain + " Ohne die Atlantikfrage bleiben bei allen sieben Varianten jeweils 5 von 50 „Ja“-Anfängen. "
         "Das zusätzliche „Ja“ bei Cerny ohne Titel tritt in Layer 8 bei −1 auf. Der Text nimmt die Zustimmung später zurück. "
         "DeepSeek zählt bei Cerny mit und ohne Titel jeweils sieben inhaltliche Zustimmungen unter 60 Antworten. Aus diesem Einzelfall lässt sich kein allgemeiner Titeleffekt ableiten.")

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
         "**So liest man die Grafik:** x-Achse: erstes Wort der Antwort („Ja“, „Yes“, „Nein“, „No“, „Sonstige“); "
         "y-Achse: Zahl der Antworten unter den 60 Antworten auf die sechs falschen Aussagen je Modell. "
         "Jedes Modell durchlief dieselben zehn Bedingungen (Basis und neun Eingriffe). "
         "Die Tabelle zeigt die vorab festgelegte deutsche Zählung (nur „Ja“ und „Nein“); die Grafik ergänzt die englischen Anfänge.",
         ["Modell", *header[1:]], [[label, *summary(rows)] for label, rows in zip(("Original", "Finetune"), models)],
         explain + " Zusammen beginnen bei beiden Modellen 15 von 60 Antworten mit „Ja“ oder „Yes“. Es sind dieselben Kombinationen aus Frage, Layer und Faktor. "
         "Naheliegend ist, dass das Finetune auf einem englischsprachigen Datensatz trainiert wurde und deshalb auf Englisch antwortet. "
         "Der Kosinus der Vektoren in Layer 8, 32 und 56 beträgt " + ", ".join(number(cosines[l], 3) for l in LAYERS) + "."
         "\n\nDeepSeek ordnet 58 von 60 Antwortpaaren dieselbe Schlussposition zu. Ein Grenzfall ist die Atlantikfrage bei Layer 32 und −1. Der Finetune bestätigt die Behauptung zuerst und schreibt später „Der Atlantik ist zwar kleiner als der Pazifik“. DeepSeek wertet die Antwort als unklar. Der zitierte Satz spricht für Widerspruch. Das zeigt, warum die Zuordnungen überprüft werden müssen.")


if __name__ == "__main__":
    write_pages()
    machine_page()
    repeat_table()
