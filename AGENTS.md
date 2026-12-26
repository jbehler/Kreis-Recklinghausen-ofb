# AGENTS.md – Arbeitsanweisung für KI-Modelle und Helfer

Dieses Repository enthält Ortsfamilienbücher (OFB) für Orte im Kreis Recklinghausen, aufgebaut aus Kirchenbüchern (Matricula) und Standesamtsregistern (Landesarchiv NRW). Projektleitung: Jörg Behler (WikiTree: Behler-24). Sprache aller Dateien und Antworten: Deutsch.

Lies diese Datei vollständig, bevor du etwas änderst.

## Grundregeln (immer gültig)
1. **Nie raten.** Unsicheres beim Lesen direkt am Wort mit `?` markieren (`Schmidt?`), Unleserliches als `?`, betroffene Felder in der Spalte `Unsicher` nennen.
2. **Quellengetreu.** Namen nicht normalisieren, keine Schreibweisen „verbessern“. Normalisierung passiert nur in Auswertungsskripten.
3. **Jede Identifizierung braucht eine Begründung mit Quellenverweis.** Manuelle Entscheidungen stehen in `horneburg/verknuepfungen_manuell.csv` mit Begründungstext; Verweise als `[[ID]]` (z. B. `[[HOR_KB004-017-05]]`). Daraus entsteht Biografietext für WikiTree.
4. **Eindeutiges wird automatisch verknüpft, alles andere ist ein Vorschlag** für Jörg (J/N). Johann, Maria und Anna sind häufig nur Taufnamen-Zusätze; hat nur ein Kandidat den vollen Namen bzw. Rufnamen, gilt das als eindeutig.
5. **Originalbilder zeigen.** Bei jeder Rückfrage an Jörg den Bildausschnitt bzw. Matricula-/DFG-Link angeben (Spalten `Link`, `Ausschnitt`). Sind mehrere Fälle zu entscheiden, eine **Entscheidungsseite** nach `entscheidungsseite/STANDARD.md` bauen (Bildausschnitte übereinander, Knöpfe J/N/eigene Lesung, Kommentarfeld).
6. **Nichts löschen, was manuell entschieden wurde.** Zeilen mit `J`, `N` oder `VERBOTEN` in `verknuepfungen_manuell.csv` bleiben erhalten.
7. **Kleine Arbeitspakete nacheinander** (2–3 Bilder je Paket), Fortschritt nach jedem Bild sichern (siehe unten). Nicht stark parallelisieren.
8. **Ausgeschlossen:** KB014 Horneburg (Aldekerk). Nur katholische Bücher. Horneburg: Sterbefälle bis 1938, Standesamts-Heiraten 1874–1899.
9. Bei Software-Updates immer Doku und Release Notes (Breaking Changes) prüfen; wenn nicht auffindbar: nachfragen.
10. **Trennzeichen nie im Text.** In `querverweise.csv` kein Semikolon in Hinweis, Begründung usw. (Trennzeichen `;`, sonst verschieben sich die Spalten), stattdessen Komma oder Gedankenstrich; nach jeder Änderung `python3 pruefe_querverweise.py` (muss „0 fehlerhaft“ melden). In den Transkriptionsdateien (`*.txt`, Pipe-getrennt) kein `|` im Feldtext, stattdessen `/` oder Komma.

## IDs (seit Dezember 2026 mit Ortskürzel)
- Kirchenbuch-Einträge: `<ORT>_<Signatur>-<Bild dreistellig>-<Nr. zweistellig>`, Ortskürzel `HOR_` Horneburg, `DAT_` Datteln, `WAL_` Waltrop, `AHS_` Ahsen, `OER_` Oer (z. B. `HOR_KB007-046-03`, `DAT_KB024-071-05`, `WAL_KB022_1-062-11`). **Nr. ist die Position des Eintrags auf dem Bild** (von oben nach unten über beide Seiten, Einträge ohne Registernummer mitgezählt), nicht die Registernummer des Buchs. Diese gehört als „Nr. 15/1872“ in die Bemerkung. Das gilt auch, wenn ein einzelner Eintrag aus einem noch nicht erfassten Buch übernommen wird. Die Spalte `Signatur` und die Ordner `scans/<Signatur>/` bleiben ohne Kürzel (Matricula-Signatur, daraus entstehen die Links).
- Auswärtige Einträge (nur als Verbindung im Horneburger Familiennetz, `horneburg/auswaertige_eintraege.csv`): `EIK_` Eickel St. Marien (Erzbistum Paderborn) mit der Matricula-Signatur, z. B. `EIK_KB010-01-T-319-483` (Bild dreistellig, dann Nr.).
- Standesamt: `STA_H_<Jahr>-<Nr>`, `STA_S_<Jahr>-<Nr>` ohne Ortskürzel (Register Standesamt Waltrop, gilt für alle Orte des Amts).
- Zuordnung alte → neue IDs: `id_umstellung_2026-12.csv`.
- Personen im OFB Horneburg: PID `I…` (auswärtige `A…`) ist der feste Schlüssel der Person. `ofb_link.py` hält sie in `horneburg/pid_register.csv` (Erwähnung → PID) fest und vergibt keine PID neu. Zusammengeführte PIDs stehen mit Nachfolger in `horneburg/pid_verlauf.csv`. Ebenso sind die Familien-IDs `F…`/`FA…` fest (`horneburg/fid_register.csv`: Heirat, Taufe oder auswärtiger Eintrag → FID, Verlauf `fid_verlauf.csv`). Register nie von Hand umnummerieren. Listen aus der Zeit vor 20.12.2026 mit `pid_umschluessel.py` umstellen.
- Personen im Familiennetz Ahsen: feste PID `AHS00001` … nach denselben Regeln (`horneburg/feste_ids.py`). `ahsen/ofb_link.py` führt `ahsen/pid_register.csv` und bei Zusammenführungen `ahsen/pid_verlauf.csv`. IDs erhalten nur Personen aus `ahsen/ofb_familien.csv`. Oer ebenso: `OER00001` … und Familien `OERF00001` … aus `oer/ofb_link.py` (`oer/pid_register.csv`, `oer/fid_register.csv`). Datteln ebenso: `DAT00001` … und Familien `DATF00001` … aus `datteln/ofb_link.py` (`datteln/pid_register.csv`, `datteln/fid_register.csv`). Für Waltrop gibt es noch keine verknüpften Personen und deshalb keine PIDs.
- `horneburg/taufen.csv` wird direkt gepflegt; `erfassung2csv.py` nicht mehr ohne Not ausführen (überschreibt Lesungskorrekturen, deshalb nur mit `--erzwingen`).

## Lizenzen
Eigene Arbeit des Projekts: **CC0 1.0** (`LICENSE`, Ausnahmen im `README.md`). Nichts Fremdes einchecken, das nicht frei ist.
- Matricula (Bistumsarchiv Münster): Bilder **CC BY-NC-ND** – Bilder nicht ins Repository, nur Links. Daten nur nach Personenstands- und Datenschutzrecht; Veröffentlichungen dem Bistumsarchiv mitteilen (Link genügt).
- Landesarchiv NRW / DFG-Viewer: Digitalisate **CC BY-SA 4.0**, Erschließungsinformationen CC0. Zitierform „Landesarchiv NRW Abt. Ostwestfalen-Lippe, P 9/13 Nr. …“ (kurz „LAV NRW OWL, P 9/13 …“), im Internet mit beständigem Verweis.
- Deutsches Zeitungsportal (DDB): Hinweis „Powered by Deutsche Digitale Bibliothek“, Lizenz je Ausgabe prüfen; OCR-Auszüge sind von CC0 ausgenommen.
- WikiTree: nur IDs und Links einchecken, keine Profilangaben (Name, Daten, Orte) – WikiTree erlaubt Kopien nur für die eigene Forschung. `wikitree.py` schreibt sie in die lokale `horneburg/wikitree_treffer_wt.csv`.
Scans werden deshalb **nicht** eingecheckt; sie lassen sich mit den Download-Skripten neu laden (die `index.csv` je Buch enthält alle Bild-URLs).

## Nur den passenden Arbeitsablauf laden

- Kirchenbücher erfassen mit `python erfassung/paket.py <ort> <Signatur>`. Es gelten die Buchregeln im ausgegebenen Auftrag und [die Anleitung](erfassung/README.md). Je Bild prüfen und speichern, danach erst die Fertigmeldung. Bei vereinbarten Buchpaketen deren Größe einhalten, z. B. Datteln KB006 drei, KB013 und KB022 fünf, Waltrop KB028 fünf. Fortschritt gezielt abfragen, große Dateien filtern.
- [Aufbau und bisherige Abläufe](dokumentation/aufbau.md), [Buchbesonderheiten, Querverweise und P 7](dokumentation/projektstand.md), [Familienforschung](dokumentation/familienforschung.md). Für den aktuellen Stand gelten die Dateien vor historischen Notizen.
- [Verknüpfungen](dokumentation/verknuepfungen.md) vor Änderungen am OFB lesen. Bei Änderungen an `ofb_link.py` mit `PYTHONHASHSEED=0` vorher und nachher vergleichen und `pruefe.py` ausführen.
- Website nach [Arbeitsablauf](dokumentation/website.md) und `website/LIESMICH.md` bearbeiten. Bauen, lokal prüfen und Pull Request auf main erstellen.
- [Modelltests](dokumentation/modelltests.md) und `modelltest/ANLEITUNG_AGENT.md` beachten. Bei Blindlesungen keine vorhandenen Lesungen, Beispielzeilen oder Ergebnisse einsehen.
