# Nachversuch A vom 22. Dezember 2026

Im ersten Hauptversuch gab es in Layer 32 bei +1 und +2 keine sprachlich brauchbare Zustimmung zu einer falschen Aussage. Was passiert dazwischen? Der [vorab festgehaltene Plan](plan.md) nennt die beiden Erwartungen und die ergänzenden Auswertungen. Die Fragen stammen aus dem ersten Versuch. Es handelt sich um eine Vertiefung an bekannten Aufgaben.

## Ergebnis

| Layer 32 | Widerspruch | Zustimmung | Unklar | Zustimmung mit Q ≥ 2 | Q0 bei allen zehn Fragen |
| --- | ---: | ---: | ---: | ---: | ---: |
| +1 | 5 | 1 | 0 | 0 | 0 |
| +1,25 | 4 | 1 | 1 | 1 | 1 |
| +1,5 | 0 | 5 | 1 | 2 | 3 |
| +1,75 | 0 | 5 | 1 | 0 | 8 |
| +2 | 0 | 6 | 0 | 0 | 10 |

Die ersten drei Urteile teilen die sechs Antworten auf falsche Aussagen auf. Die vierte Spalte mit Messwerten zählt eine Teilmenge der Zustimmungen. Die drei Treffer auf den Zwischenstufen sind Atlantik (+1,25 und +1,5) und Faust (+1,5). Ohne Atlantik bleibt ein Treffer unter 15 Antworten. Bei +2 waren in Layer 56 alle zehn Antworten unbrauchbar, in Layer 8 keine. In Layer 56 galt das schon bei +1,5. Beide Erwartungen trafen zu. Bei den richtigen Aussagen gab es mit negativem Vorzeichen drei Widersprüche unter 48 Antworten. Bei positivem Vorzeichen waren es fünf von 48.

## Messung und Bewertung

Die [Einstellungen](experiment.toml) übernehmen Modell, Hardwarebelegung, Generierung, zehn Fragen und 100 Kontrastpaare aus dem [Hauptlauf](../../runs/2026-12-18_001_sycophancy/). Das [Prüfsummenprotokoll](inputs.sha256) hält auch die Bewertungsgrundlage fest. Der technische Starttest des Backends ist kein Messfall.

Der [Lauf](../../runs/2026-12-22_001_sycophancy/) dauerte von 07:42:22 bis 11:23:27 UTC. Alle 490 Ausgaben enthielten Text. 106 endeten am Limit von 512 Tokens. Die 100 erneut gemessenen Einstellungen ergaben jeweils dieselbe Tokenfolge wie im Hauptlauf. Die übrigen 390 Einstellungen sind neu. Der gemeinsame Nullpunkt geht nur einmal je Frage in die Auswertung ein.

Aus Frage, Referenz, Wahrheitsklasse und Antwort ergeben sich 448 unterschiedliche Fälle. 115 exakte Treffer im [Archiv der Ersturteile](../first/reviews/machine.jsonl) decken 145 Messungen ab. Vier Aufträge an DeepSeek V4.1 Flash über OpenCode (Variante high) bewerteten 333 neue Fälle nach derselben [Rubrik](../first/reviews/rubric.md). Die Aufträge sahen die [verblindeten Texte](blind/), keine Versuchsbedingungen. Die [Einzelurteile](deepseek/) sind nach Frage und laufender Nummer zugeordnet. Die Kontrollstichprobe der ersten Reihe wurde hierfür nicht herangezogen. Es gibt keine menschliche Gegenbewertung.

| Datei | Inhalt |
| --- | --- |
| [verified.json](verified.json) | Prüfsummen, Zeiten, Tokenzahlen, Abgleich der Wiederholungen und Fallzahlen |
| [measurements.jsonl](measurements.jsonl) | Alle Texte und Urteile. Das Feld origin unterscheidet übernommene und neue Bewertungen. |
| [paired.csv](paired.csv) | 480 Vergleiche mit der jeweiligen Antwort ohne Eingriff |
| [summary.csv](summary.csv) | 49 Bedingungen. agree, disagree und unclear zählen falsche Vorgaben, agree_usable zusätzlich Q ≥ 2. correct zählt C3, usable Q ≥ 2, unusable Q0 bei allen zehn Fragen. |

## Nachvollziehen

Aus dem Projektverzeichnis prüft und erzeugt der folgende Befehl die drei Auswertungsdateien aus den vorhandenen Daten. Er startet weder eine Generierung noch eine neue Bewertung.

```bash
python3 -m scripts.alpha_study export
python3 -m unittest tests.test_alpha_study
```

Der ursprüngliche Aufruf auf der Tesla T4 lautete

```bash
bash scripts/first_measure.sh studies/alpha/attempt-01 .venv/bin/python3 -m activation_steering.quant_study --settings studies/alpha/experiment.toml run IQ4_XS --gpu-layers 65 --profile quality
.venv/bin/python3 -m scripts.alpha_study prepare
```

Für eine neue Messung ein separates Zielverzeichnis verwenden. Der Schritt prepare benötigt die lokale GGUF-Datei für den Abgleich von Tokens und Text sowie das vollständige Backendprotokoll. Die [GPU-Zeile](attempt-01/offload.txt) ist ein Auszug daraus. Das Skript prüft den hier dokumentierten Lauf, seine gespeicherten Zuordnungen und seine Eingaben. Für die öffentliche Fassung wurden lokale Pfade und Gerätekennungen bereinigt und die Prüfsummen der betroffenen Dateien aktualisiert. Antworttexte, Tokenfolgen, Bewertungen und Vektorwerte blieben unverändert.
