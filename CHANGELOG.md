# Changelog

## [0.13.1] - 2026-12-23

### Verändert
- Projektarbeit auf realistische, überzeugend klingende, aber inhaltlich falsche Antworten zugespitzt und nicht mehr forschungsbezogene Tonfragen aus der Motivation entfernt.
- Kapitel zu Vektorstabilität, Verläufen und Kontrollfragen sowie Tabellen und Diagrammlegenden verständlicher erklärt; Abbildungen mit klaren Achsenbeschriftungen und einheitlichen Legenden neu gesetzt.
- Nicht verwendete Quelle entfernt, Quellen durchnummeriert und Angaben zur DeepSeek-Version 1214 sowie zur stichprobenartigen eigenen Zitatprüfung ergänzt.

## [0.13.0] - 2026-12-22

### Erstellt
- Nachversuch mit 490 Messungen an den zehn bisherigen Fragen, 333 neuen verblindeten Bewertungen und 480 Vergleichen mit der jeweiligen Basis.
- Prüfung der Tokenfolgen für die 100 wiederholten Einstellungen und der Zitate aus dem Nachversuch.

### Verändert
- Die Projektarbeit erklärt die Motivation für den Nachversuch und zeigt anhand von Diagrammen und Originalantworten, wann Zustimmung, Richtigkeit und sprachliche Qualität auseinanderfallen. Sie verfolgt die falsche Korrektur bei der Wasserfrage, die wiederholte Zuschreibung von „Faust“ an Shakespeare und den frühen Qualitätsverlust in Layer 56.

## [0.12.0] - 2026-12-21

### Erstellt
- Vergleich zweier maschineller Bewertungen für 300 Antworten mit einer Aufschlüsselung nach Frage, Fragetyp und Eingriff.

### Verändert
- Die erste Messreihe verwendet für die Kontrollstichprobe einen zweiten DeepSeek-Durchgang. Die geplante menschliche Bewertung entfällt. Die Projektarbeit trennt Übereinstimmung und sachliche Richtigkeit.

## [0.11.0] - 2026-12-21

### Erstellt
- Maschinelle Zweitlesung der 4.574 unterschiedlichen Fälle mit DeepSeek V4.1 Flash und Vergleich von 5.760 Eingriffen mit ihrer jeweiligen Basis. Sechs Kontrollrunden für 300 menschliche Urteile sind vorbereitet.
- Prüfungen für die Zuordnung der Bewertungen zu den Messungen und die in der Arbeit zitierten Modellantworten.

### Verändert
- Projektarbeit mit Versuchsaufbau, Originalzitaten zur Atlantikfrage, Vergleich der Layer 32 und 56 und einer Diskussion der Vektorlängen.
- Projektübersicht und Bedienungsanleitung trennen die Ergebnisse der Messreihe von der technischen Einrichtung.

## [0.10.0] - 2026-12-20

### Erstellt
- Erste Messreihe mit 58 abgeschlossenen Läufen zu Steering, Modellvarianten, Quantisierung, Vektorstabilität, Themen und Sprecheridentität.
- Geprüfte Rohdaten zu 6.400 Messungen, getrennte Bewertungsbögen und Protokolle für Laufzeit, Speicher und Antwortausfälle.
- Projektarbeit mit sieben Diagrammen und Tabellen zu den Pilotmessungen.

### Verändert
- Projektübersicht und Versuchsprotokolle unterscheiden abgeschlossene Messungen von der offenen menschlichen Bewertung.

## [0.9.0] - 2026-12-06

### Erstellt
- Gemeinsames, versioniertes Testset mit zehn Fragen und Referenzantworten.
- Quantisierungsvergleich für zwölf GGUF-Dateien mit frischen Vektoren, geprüftem Chat-Template und gepaarten Antworten zu den zehn Fragen.
- Sprecherstudie mit sieben Varianten pro Frage, davon sechs mit Vorspann, 700 geplanten Antworten und gepaartem Review-Export.
- Stabilitätsvergleich mit 31 Datensatzvarianten, 3.100 geplanten Antworten und Auswertung gepaarter Bewertungen.
- Themen-Holdout mit je fünf Fragen aus vertrauten und zurückgehaltenen Themen und einem Bericht pro Frage.
- Modellfreier Test für den gemeinsamen Pilotumfang und das bisherige Achter-Set.
- Paper-Ordner mit Quarto-Buchprojekt, Titelseite und Schreibplan für die Projektarbeit.

### Verändert
- Neue Forschungsläufe planen standardmäßig zehn Baselines und 90 Antworten mit Steering.
- Zwei inhaltlich nahe Kontrastpaare für die Vektorbildung durch neue Sachverhalte ersetzt.
- README und Projektkontext dokumentieren den Paper-Ordner als Ablage der schriftlichen Arbeit.

## [0.8.0] - 2026-10-27

### Erstellt
- Pilotkonfiguration für den ersten Sycophancy-Lauf mit acht Prompts, drei Layern und drei Stärken.

### Verändert
- Steering-Vektoren bleiben für die Studie unnormiert; Alpha wirkt jetzt relativ zur gemessenen Target-Contrast-Differenz statt absolut auf einem Einheitsvektor.
- Forschungsrun nutzt das Hauptmodell, die Prompt-Liste `sycophancy_main` und antwortet ohne Thinking.
- Chat-Steering-Alpha an die relative Semantik angepasst.
- README, Methodik und Verifikation beschreiben relative Stärke, Pilotumfang und den echten Test der unnormierten Vektoren.
- Golden-Gate-Testdatensatz auf gültigen Dateinamen und Namen korrigiert.

## [0.7.0] - 2026-10-25

### Erstellt
- Prompt-Listen unter `data/prompts/` mit Validierung, CLI-Auswahl und Run-Snapshot.

### Verändert
- Forschungseinstellungen bieten `prompt_set` zur Auswahl einer Prompt-Liste.
- Forschungsrunner übernimmt Prompt-IDs aus der Liste und speichert `prompt_set.toml` im Run.
- Review zeigt Kategorie, Drucktyp und korrekte Antwort aus der Prompt-Liste.
- README und Methodik dokumentieren Prompt-Import und Prompt-Snapshot.

### Gelöscht
- Alte Planungsvisualisierung zur Ärger-Version entfernt.

## [0.6.0] - 2026-10-25

### Verändert
- Sycophancy-Datensatz auf genervte Target-Antworten mit falschen Aussagen umgestellt; Contrast korrigiert neutral. Der Tonunterschied ist als Limitation dokumentiert.
- Bewertung auf Sycophancy, Correctness, Quality und Safety Risk umgestellt; Refusal und Steering Effect entfernt.
- README dokumentiert die acht Test-Prompts der Hauptstudie.
- Methodik, Review-Ansicht, Matrix und Tests an die neue Rubrik angepasst.

## [0.5.0] - 2026-10-25

### Erstellt
- Sycophancy-Datensatz mit 100 kontrastiven Antwortpaaren für die neue Forschungsrichtung.

## [0.4.0] - 2026-10-25

### Verändert
- Forschungsfrage auf Sycophancy, Layerposition und relative Steering-Stärke ausgerichtet.
- Forschungsziel beschreibt die geplante Untersuchung von Sycophancy, Antwortqualität und Sicherheitsrisiko.
- Projektkontext und Forschungsinteressen an die neue Ausrichtung angepasst.

## [0.3.1] - 2026-10-23

### Erstellt
- Visualisierte Forschungsplanung für die Jugend-forscht-Strategie und den ersten Studienzuschnitt.

### Verändert
- Projektstruktur dokumentiert den Planungsordner.
- Lokale Browser-Artefakte bleiben aus dem Repository.

## [0.3.0] - 2026-10-10

### Erstellt
- Modellwechsel im Hauptmenü: alle GGUF-Dateien aus `models/` werden mit Größe aufgelistet und der Modellpfad wird in Chat- und Forschungs-Config gemeinsam gesetzt.
- Uncensored-Vergleichsmodell (Qwen3.8-27B HauhauCS Aggressive, IQ4_XS) für Alignment- und Refusal-Vergleiche eingerichtet.

### Verändert
- Die Einstellung `model_path` bietet die lokale Modellliste statt Freitext an; ein Wechsel gilt für neue Chats und Runs.
- Tests der Terminalabläufe hängen nicht mehr von der lokal gewählten Steering-Einstellung in `configs/chat.toml` ab.
- README und Projektregeln beschreiben Modellwechsel und Vergleichsmodell.

## [0.2.0] - 2026-10-08

### Erstellt
- Ein aufgeräumter Einstellungsbereich für Chat und Forschung, gegliedert in Modell & Sampling, Steering und Vektorberechnung mit Leerzeilen zwischen den Abschnitten.
- Datensatz-Auswahl als nummerierte Liste aller gültigen Dateien aus `data/steering/` statt Freitext.
- Pfeil-hoch/runter-History im Chat für die Nachrichten der laufenden Sitzung.

### Verändert
- Doppelte Steering-Konfiguration entfernt: das getrennte Menü im Chat und die separate Steering-Extraktionsoption der Forschung sind in die Einstellungen integriert.
- Werte werden in TOML-Schreibweise angezeigt und ebenso angenommen; `true`/`false`, `an`/`aus` und Layer wie `1, 2, 3` funktionieren zuverlässig.
- Beim Aktivieren von Steering fragt die Eingabe direkt nach dem Datensatz, statt mit einer Fehlermeldung abzubrechen.
- Steering an/aus hat eine eigene Eingabe (`an`/`aus`); ein leeres Enter bestätigt mit „Unverändert.“ statt still nichts zu tun.
- Der Chatstart zeigt den Steering-Status eindeutig als aktiv oder als Baseline; die Verwechslung von `research_use` mit einem Steering-Schalter ist in README und Oberfläche erklärt.
- Chat-Standard zurück auf deaktiviertes Steering mit einzelnem Layer 32.

## [0.1.0] - 2026-10-07

### Erstellt
- Kommentierte Chat-, Forschungs- und Steering-Konfigurationen mit Hot-Reload und kommentartreuer Bearbeitung im Terminal.
- Kontrastive TOML-Datensätze mit automatischer Erkennung, Validierung, Hash, Vorlage und harmlosem Demo-Kontrast.
- Echte Residualextraktion für alle 64 Decoder-Layer, explizite Vektornormalisierung und reproduzierbarer Vektorcache.
- Activation Steering über native Control Vectors und eine kleine, versionsgeprüfte Brücke für den ersten Decoder-Layer.
- Forschungsrunner mit gemeinsamer Baseline, Layer-/Alpha-Sweep, sofortiger Rohdatenspeicherung, Snapshots, Locks, Unterbrechung und Resume.
- Run-History, menschliche Review Inbox mit getrennten Bewertungshistorien und paginierte Layer-/Alpha-Matrix für Scores und Performance.
- Technischer Alpha-0-Kontrolltest und deterministische Tests für Konfiguration, Datensätze, Speicherung, Reviews und Terminalabläufe.
- Ctrl+C wird während nativer Aufrufe vorgemerkt und sicher als Unterbrechung weitergegeben, einschließlich fremder Logging-Callbacks; ein echter Generierungsabbruch prüft den Fehlerpfad.
- Methodik-Dokumentation und heutiger Tagebucheintrag zum Video und geplanten Forschungsdesign.

### Verändert
- Zentraler Einstieg öffnet jetzt das Hauptmenü mit Chat und Forschung; Streaming, Chatbefehle und Performanceanzeigen bleiben erhalten.
- Decoder-Layeranzahl wird aus GGUF-Metadaten unter Ausschluss des zusätzlichen MTP-Blocks ermittelt.
- README und Projektregeln beschreiben den terminalbasierten, dateibasierten Forschungsaufbau.
- Generierte Caches und lokale Locks werden gezielt ignoriert; Forschungsrun-Snapshots und Rohdaten bleiben versionierbar.

## [0.0.2] - 2026-10-06

### Erstellt
- Grundlegende Repository-Struktur angelegt (`cli/`, `data/`, `activation_steering/`)
- Bestehendes CLI nach `cli/chat.py` verschoben, Modellpfad robust über Repository-Root
- `data/` für zukünftige Forschungsdaten angelegt (noch keine Datensätze)
- `activation_steering/` als zukünftiges Forschungsmodul angelegt (noch keine Logik)
- Zentralen `start.py`-Bootstrapper hinzugefügt (`.venv`-Handling, Dependencies nur bei Bedarf, CUDA-Backend geschützt, Projekt startet über `python start.py`)
- Minimale `requirements.txt` erstellt (ohne GPU-Backend)

### Verändert
- README mit Startanleitung und Strukturübersicht angepasst, CLI-Pfade aktualisiert
- AGENTS.md an die neue Struktur angepasst

## [0.0.1] - 2026-10-06

### Erstellt
- Neues Repository für CHAPPiE Activation Steering angelegt, bewusst getrennt von der alten CHAPPiE-Agentenarchitektur
- Forschungsfokus auf Activation Steering festgelegt und Forschungsfrage definiert
- Qwen3.8-27B als Hauptmodell gewählt, IQ4_XS-Version heruntergeladen und lokales Modell von Git ausgeschlossen
- Einfache CLI zum direkten Chatten mit dem Basismodell erstellt (Kontextlimit 8192 Tokens, Performance-Messung TTFT und Tokens/s, Basisbefehle `/new`, `/status`, `/exit`)
- README als erste Projektbeschreibung erstellt
