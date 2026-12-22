# Projektarbeit zu CHAPPiE Activation Steering

Die [Kurzfassung](kurzfassung.qmd) stellt die Frage und die wichtigsten Ergebnisse vor. Der [Messplan](messplan.qmd) erklärt die Vektoren. Auf den [Versuchsaufbau](messungen.qmd) und die [Bewertung](bewertung.qmd) folgen der [Atlantikfall](atlantik.qmd) und die [Originalantworten aus Layer 32 und 56](layervergleich.qmd).

Der [Nachversuch](nachversuch.qmd) untersucht die Lücke zwischen +1 und +2. Die [Verlaufsgrafik](verlauf.qmd), die [Zwischenstufen](zwischenstufen.qmd) und die [Kontrollfragen](kontrolldaten.qmd) zeigen, wie sich Widerspruch, Qualität und Richtigkeit unterscheiden. [Diskussion](diskussion.qmd) und [Fazit](fazit.qmd) ordnen die Befunde und ihre Grenzen ein.

## Daten und Bearbeitung

Die [erste Messreihe](../studies/first/README.md) umfasst 58 Läufe. Der [veröffentlichte Stand](https://github.com/017pixel/chappie-activation-steering/releases/tag/pilot-2026-12-01) entstand vor der [Zweitlesung](../studies/first/reviews/README.md). Der [Nachversuch](../studies/alpha/README.md) umfasst einen weiteren Lauf. DeepSeek hat die inhaltlichen Urteile abgegeben. Die Wiederholung an 300 Fällen stammt ebenfalls von DeepSeek und bezieht sich nur auf die erste Reihe.

Die [Buchkonfiguration](_quarto.yml) legt die Kapitel fest. Die [Vorlage der ersten Reihe](../scripts/first_paper.py) erzeugt die Kapitel zu maschinellen Urteilen und Stabilität, die Kreuztabelle im Bewertungskapitel sowie weitere Einzelseiten und Diagramme für das Projektarchiv. Änderungen an den erzeugten Seiten gehören in die Vorlage. Die übrigen Buchkapitel sind direkt in Quarto bearbeitet. Die [zweite Vorlage](../scripts/alpha_figures.py) zeichnet den Eingriff und die Kurven aus der [Auszählung](../studies/alpha/summary.csv).

## PDF erstellen

Mit den vorhandenen Exporten und Diagrammen genügt der letzte Befehl. Die lokale Umgebung verwendet Quarto 1.11.9, XeLaTeX, Python 3.12, NumPy und Matplotlib. Arial muss für XeLaTeX und Matplotlib verfügbar sein. Schriftdateien sind nicht Teil des Projekts.

```bash
python3 -m scripts.first_paper
python3 -m scripts.alpha_figures
quarto render paper
```

Auf dem Forschungsserver steht für beide Vorlagen `.cache/paper/tools/bin/python3` zur Verfügung. Dort führt `bash .cache/paper/render.sh` den letzten Schritt mit den lokalen Schriften aus. Die Auswertung der Messungen ist getrennt in den beiden Versuchsprotokollen beschrieben.

Die [Projektarbeit](projektarbeit.pdf) umfasst 20 Seiten. Die Seiten 4 bis 18 bilden die 15 Seiten Hauptteil einschließlich Tabellen und Abbildungen. Nach jeder Bearbeitung den Umbruch erneut mit den [Vorgaben für die schriftliche Arbeit](https://www.jugend-forscht.de/teilnehmen/vorbereitung-auf-den-wettbewerb/schriftliche-arbeit/) abgleichen. Vor der Abgabe Aussagen, Quellen, Eigenanteil und alle Unterstützungsleistungen persönlich prüfen. Die [KI-Unterstützung](https://www.jugend-forscht.de/teilnehmen/vorbereitung-auf-den-wettbewerb/ki-nutzung/) ist auch in der Wettbewerbsverwaltung einzutragen. Die öffentliche Fassung enthält keinen Verfassernamen.
