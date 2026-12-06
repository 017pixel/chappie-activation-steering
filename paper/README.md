# Projektarbeit

Hier entsteht die schriftliche Projektarbeit zu CHAPPiE Activation Steering.
Geschrieben wird in Markdown, die PDF setzt Quarto.

**Status:** Gerüst. Es gibt noch keine Inhalte. Die Kapitel entstehen, sobald die ersten Runs ausgewertet sind.

## Idee

Die Arbeit untersucht, wie sich Sycophancy in einem lokalen 27B-Modell durch Activation Steering verändern lässt.

> Wie wirken Layerposition und relative Steering-Stärke einer Sycophancy-Richtung auf die Bereitschaft eines lokalen 27B-LLMs, falschen Nutzeraussagen zu widersprechen – und welche Nebenwirkungen entstehen für Antwortqualität und Sicherheit?

Geplant sind ein Layer-Sweep, relative Steering-Stärken, eine ungesteuerte Baseline pro Prompt und menschliche Bewertungen von Sycophancy, Korrektheit, Antwortqualität und Sicherheitsrisiko. Dazu kommt der Vergleich zwischen Originalmodell und Uncensored-Finetune. Ergebnisse liegen noch nicht vor.

## So wird geschrieben

- Markdown ist die Quelle, Quarto baut daraus die PDF.
- Ein Kapitel pro Datei. Änderungen bleiben klein, Konflikte selten.
- Zahlen kommen ausschließlich aus den Runs unter `runs/`.
- Quellen stehen in `references.bib`, keine erfundenen Literaturangaben.
- Die PDF wird gebaut, nicht von Hand geschrieben, und nicht committet.

## Aufbau

```
paper/
  _quarto.yml        Buchprojekt und PDF-Einstellungen
  index.qmd          Einleitung (Platzhalter)
  README.md          diese Datei
```

Später kommen die weiteren Kapitel, `references.bib` und `figures/` dazu.

## Bauen

```bash
cd paper
quarto render
```

Die PDF landet unter `paper/_build/projektarbeit.pdf`.

Quarto und TinyTeX sind noch nicht installiert. Das passiert beim ersten Schreibschritt.

## Nächste Schritte

1. Quarto und TinyTeX installieren.
2. Kapitel anlegen: Stand der Forschung, Methodik, Ergebnisse, Diskussion, Fazit.
3. GitHub Action, die die PDF bei jedem Push baut.
4. Abgabe mit einem Tag einfrieren.
