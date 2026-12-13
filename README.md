# Ortsfamilienbücher Kreis Recklinghausen

Rekonstruktion der katholischen Familien aus Kirchenbüchern und Standesamtsregistern.

- **Horneburg** (St. Maria Magdalena): Taufen, Heiraten, Sterbefälle aus den Kirchenbüchern (Matricula) und den Zweitschriften des Standesamts Waltrop (LAV NRW OWL, P 9/13); verknüpft zu Personen und Familien, Ausgabe als CSV und GEDCOM (`horneburg/horneburg_ofb.ged`).
- **Datteln** (St. Amandus): Transkription der Taufbücher in Arbeit (`datteln/taufen_datteln.csv`).
- **Waltrop** (St. Peter): angelegt (Bücherliste, Bildlisten, Anleitungsentwurf), Erfassung noch nicht begonnen.

Arbeitsweise, Regeln und aktueller Stand: siehe [AGENTS.md](AGENTS.md).
Ausführliche Projektbeschreibung Horneburg: [horneburg/LIESMICH.md](horneburg/LIESMICH.md).

## Lizenz

Die eigene Arbeit dieses Projekts – Abschriften, Tabellen, Verknüpfungen, GEDCOM, Auswertungen, Texte, Skripte und die Website – steht unter **CC0 1.0 Universell** ([LICENSE](LICENSE)): Sie darf ohne Bedingungen genutzt, verändert und weitergegeben werden, auch kommerziell. Eine Quellenangabe ist erwünscht, aber nicht Pflicht. Die Pflichten gegenüber den Quellen (unten) bleiben davon unberührt.

Ausgenommen sind Inhalte Dritter:
- **Zeitungsauszüge** in `horneburg/zeitung/` (Feld `kontext_ocr` in `zeitungsfunde.jsonl`, Spalte `Belegzitat_OCR`): OCR-Text aus dem Deutschen Zeitungsportal; Rechte je Ausgabe laut Rechteangabe des Datenpartners. Die Nachweise selbst (Titel, Datum, Seite, Bereitsteller) sind Metadaten der DDB und stehen dort unter CC0. Ebenso ausgenommen sind die Zitate aus zeit.punkt NRW in `horneburg/zeitung/ereignisse_*.md` (gemeinfreie Artikel sind frei; bei gezeichneten Artikeln gilt das Urheberrecht der Verfasser).
- **WikiTree:** Im Repository stehen nur WikiTree-IDs und Links. Die Profilangaben werden nicht eingecheckt (`horneburg/wikitree_treffer_wt.csv` bleibt lokal), weil die WikiTree-Bedingungen (§ 6) Kopien nur für die eigene Forschung erlauben.
- **d3** (`website/seite/lib/`): ISC-Lizenz, siehe `d3-LICENSE.txt`.

## Quellen

- **Matricula** (Bistumsarchiv Münster): Bilder CC BY-NC-ND 2.0, deshalb nicht im Repository, nur Links. Daten dürfen nur nach Personenstands- und Datenschutzrecht genutzt werden; Veröffentlichungen sind dem Archiv bzw. Bistum mitzuteilen, bei Online-Veröffentlichungen genügt der Link ([Nutzungsbedingungen](https://data.matricula-online.eu/de/nutzungsbedingungen/)).
- **Landesarchiv NRW Abteilung Ostwestfalen-Lippe** (LAV NRW OWL), P 9/13, Standesamt Waltrop: Digitalisate CC BY-SA, Erschließungsinformationen CC0. Bei jeder Verwendung die Archivsignatur nennen, im Internet zusätzlich den beständigen Verweis aus dem Findmittel.
- **Deutsches Zeitungsportal** – Powered by Deutsche Digitale Bibliothek; Rechte je Ausgabe beim Datenpartner.
- **zeit.punkt NRW** (https://zeitpunkt.nrw, ULB Münster/Bonn) – digitalisierte Zeitungen NRW; gemeinfreie Artikel frei nutzbar, bei namentlich oder mit Kürzel gezeichneten Artikeln Urheberrecht der Verfasser beachten (70 Jahre nach Tod).

Scans sind nicht enthalten; die Bildlisten (`scans/*/index.csv`) verweisen auf die Originale.
