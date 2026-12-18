# Modelltests

Für kurze Erfassungen gilt der [Blindtest mit der Kurzform](../erfassung/README.md#blindtest-und-wartung).
Bei diesem Verfahren wird die erste Lesung direkt als `.kurz` gespeichert. Auswertung und Lesung erfolgen getrennt.
Der [Testbericht zu GPT-6.2 Sol mit mittlerem Denkaufwand](../modelltest/auswertung_gpt-6.2-sol-mittel.md) enthält den Vergleich.

## Stand (Dezember 2026)

- Claude-Blindtest der Kurzform in zwei Varianten (Codex-Kacheln gegen Originalauflösung, `--nativ`): `modelltest/ANLEITUNG_CLAUDE_KURZ.md`. Je Variante eine frische Sitzung, Auswertung erst danach.

- Test lokaler Modelle (Open WebUI, „Inkling 2 Mini“) für Kurrent-Rohlesung läuft separat; Referenz: 30 geprüfte Zeilen aus KB028.

- Modelltest (Dez. 2026): `modelltest/` – Prompt für ChatGPT u. a. (`PROMPT_CHATGPT.md`), 10 Testbilder 1651–1885 mit 102 Referenz-Taufen (`testbilder.csv`), Antworten unter `antworten/<modell>/`, Aufwand in `protokoll.csv`, Auswertung `python3 modelltest/vergleich.py <modell>`. Für Modelle, die selbst im Repository arbeiten (z. B. ChatGPT mit GitHub-Verbindung): `modelltest/ANLEITUNG_AGENT.md` (Bilder laden mit `python3 modelltest/bilder_laden.py`, blind lesen – vorhandene Lesungen nicht öffnen).

- Offene Fragen zum Gegenlesen durch ein zweites Modell: `modelltest/offene_fragen/FRAGEN.md` (F1 Bencke-Braut 1796, F2 Wesener-Alter, F3 Pühs/Püks, F4 Pate 1666), Bilder mit `bilder_laden.py`, Antworten unter `antworten/<modell>.md`. Nicht blind; das Modell ändert keine Daten, entschieden wird nur von Jörg.
