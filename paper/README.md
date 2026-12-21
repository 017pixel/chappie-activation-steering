# Projektarbeit zu CHAPPiE Activation Steering

Die Quarto-Quellen enthalten die Fragestellung, den Messplan und sechs Ergebnisseiten plus eine gemeinsame Kontrollseite für den ersten Pilot. Die automatischen Tabellen beschreiben Rohdaten. Die inhaltliche Bewertung nach Rubrik 2 und die abschließende Diskussion stehen aus.

## Reproduzieren

Die Eingaben und das Laufprotokoll stehen im [Versuchsordner](../studies/first/README.md). Der [Laufindex](../studies/first/verified.json) verbindet jeden Versuch mit den eingefrorenen Rohdaten unter [runs](../runs/). Die Messwerte stammen ausschließlich aus dieser Serie. Das IQ4-Referenzmodell liefert gleichzeitig die Vergleichswerte des Hauptpiloten. Dadurch zählt der Referenzlauf nur einmal.

Vom Projektstamm aus nach abgeschlossener Prüfung ausführen.

```bash
.venv/bin/python3 -m scripts.first_export
python3 -m scripts.first_paper
quarto render paper
```

Der erste Befehl liest die Vokabulare der 13 GGUF-Dateien. Der zweite benötigt NumPy und Matplotlib und erzeugt die sieben Ergebnisdateien und ihre Diagramme neu. Manuelle Änderungen an diesen Seiten gehören in die Vorlage in [first_paper.py](../scripts/first_paper.py). Titel und Einleitung bleiben separat bearbeitbar. Die PDF liegt lokal unter `_build/projektarbeit.pdf` und wird nicht committet.

Für diesen Stand wurden Quarto 1.11.9, TinyTeX 2026.12.04 und Matplotlib 3.11.2 separat im lokalen Projektcache eingerichtet. Die Modellumgebung blieb unverändert. Die Bilddateien sind Vektor-PDFs. Die letzte Seite ergänzt die vorab festgelegte deutschsprachige Wortzählung um einen nachträglichen Sprachvergleich. Keine automatische Zählung ist als menschliches Urteil zu verstehen.
