# Projektarbeit zu CHAPPiE Activation Steering

Die Arbeit trennt die beobachteten Antwortanfänge von der inhaltlichen Bewertung. Der [Messplan](messplan.qmd) erklärt die Kontrastpaare und den Eingriff. Der [Versuchsaufbau](messungen.qmd) zeigt, wie die 6.400 Messungen zustande kommen. Die Kapitel zum [Atlantik](atlantik.qmd) und zu [Layer 32 und 56](layervergleich.qmd) zitieren vollständige Sätze und Ausschnitte aus dem [Rohdatensatz](../studies/first/export/measurements.csv). Die [Diskussion](diskussion.qmd) vergleicht auch die tatsächlichen Vektorlängen.

## Daten und Bearbeitung

Die unter [Laufindex](../studies/first/verified.json) verzeichneten 58 Läufe bilden die erste Messreihe. Die [Erstfassung im Archiv](https://github.com/017pixel/chappie-activation-steering/releases/tag/pilot-2026-12-01) dokumentiert den Stand vor der maschinellen Zweitlesung. Der aktuelle Entwurf enthält die spätere [Bewertungsmethode](bewertung.qmd) sowie die Ergebnisse zur [Atlantikfrage](atlantik-urteile.qmd) und zum [Layervergleich](maschinenurteile.qmd). Die [Wiederholung](../studies/first/reviews/repeat/agreement.json) betrifft die Schlussposition bei 300 Antworten. Beide Durchgänge stammen von DeepSeek. Es gibt keine menschlichen Vergleichsurteile.

Die [Diagrammvorlage](../scripts/first_paper.py) erzeugt acht Kapitel mit Diagrammen zu Hauptpilot, Kontrollen, Quantisierung, Stabilität, Themen, Sprecher, Modellvergleich und maschinellen Urteilen. Die Vorlage erzeugt außerdem die Kreuztabelle für das Kapitel zur Bewertung aus dem [Vergleich](../studies/first/reviews/repeat/agreement.json). Die letzte Abbildung verwendet die [Auszählung der Zweitlesung](../studies/first/reviews/summary.csv). Änderungen an diesen Seiten gehören in die Vorlage. Die übrigen Texte werden direkt in Quarto bearbeitet.

## PDF erstellen

Für die vorhandenen Messwerte sind keine Modellgewichte nötig. Die lokale Umgebung verwendet Quarto 1.11.9, XeLaTeX, Python 3.12, NumPy und Matplotlib. Arial muss für XeLaTeX und Matplotlib verfügbar sein. Die Schriftdateien sind nicht Teil des Projekts.

```bash
python3 -m scripts.first_review prepare
python3 -m scripts.first_review export
python3 -m scripts.first_review repeat
python3 -m scripts.first_paper
quarto render paper
```

Auf dem Forschungsserver stehen die Programme im lokalen Projektcache. Dort lauten die letzten beiden Befehle `.cache/paper/tools/bin/python3 -m scripts.first_paper` und `bash .cache/paper/render.sh`. Das lokale Startskript stellt Arial für XeLaTeX bereit.

Der zweite Befehl prüft die bereits vorliegenden Einzelurteile. Der dritte erstellt die Vergleichstabelle aus den gespeicherten Bewertungen. Die Befehle rufen kein Sprachmodell auf. Wer die Messwerte selbst aus den Rohdaten rekonstruieren möchte, benötigt vorab die 13 GGUF-Dateien für die Tokenprüfung mit `python3 -m scripts.first_export`.

Der lokale Build schreibt nach `_build/projektarbeit.pdf`. Die geprüfte Fassung umfasst 19 PDF-Seiten, davon 15 Seiten Hauptteil. Vor einer Veröffentlichung die Verfasserangaben der persönlichen Fassung prüfen. Das [Regelwerk](https://www.jugend-forscht.de/teilnehmen/vorbereitung-auf-den-wettbewerb/schriftliche-arbeit/) begrenzt den Hauptteil auf 15 Seiten einschließlich Abbildungen und Tabellen. Titel, Überblick, Inhaltsverzeichnis und Quellen zählen separat. Die Angaben zur [KI-Unterstützung](https://www.jugend-forscht.de/teilnehmen/vorbereitung-auf-den-wettbewerb/ki-nutzung/) sind vor Abgabe vom Verfasser zu prüfen und auch beim Hochladen einzutragen.
