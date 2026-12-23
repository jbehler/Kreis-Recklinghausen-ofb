# Verzeichnisübersicht und bisherige Arbeitsabläufe

Stand Dezember 2026. Aktuelle Bildstände immer aus den Fortschrittsdateien ermitteln.

## Hinweise für Modelle mit wenig Kontext
- Arbeite immer nur an einem Paket. Lies `fortschritt.txt`, nicht alle Rohdateien.
- Große Dateien (`dubletten_vorschlaege.csv`, `vorkommen.csv`, GEDCOM) nicht komplett lesen, sondern gezielt filtern.
- Ändere `ofb_link.py` nur mit anschließendem `pruefe.py`-Lauf und vergleiche `verknuepfungen_auto.csv` vorher/nachher.

## Aufbau
```
entscheidungsseite/        Standard und Vorlage für Jörgs Entscheidungsseiten (STANDARD.md, vorlage.html, seite.py, ergebnis.py)
querverweise.csv           Verweise zwischen den Büchern/Pfarreien (Semikolon-getrennt, 10 Spalten), Prüfung: pruefe_querverweise.py
horneburg/                 OFB Horneburg (St. Maria Magdalena) – vollständig erfasst
  taufen.csv, heiraten.csv, sterbefaelle.csv     Kirchenbücher (Matricula), eine Zeile je Eintrag
  standesamt_heiraten.csv, standesamt_sterbefaelle.csv   Standesamt Waltrop (LAV NRW OWL, P 9/13), nur Horneburg
  verknuepfungen_manuell.csv   Jörgs Entscheidungen (J/N/VERBOTEN) mit Begründung  ← wichtigste Handarbeit
  verknuepfungen_auto.csv, verknuepfung_vorschlaege.csv   erzeugt von ofb_link.py
  offene_faelle.md             ungeklärte Zuordnungen mit Quellen und Einschätzung (z. B. Fall 17 Schwarzhof 1815)
  ofb_personen.csv, ofb_familien.csv, horneburg_ofb.ged   Ergebnis (erzeugt)
  ofb_unstimmigkeiten.csv, ofb_konflikte.csv              Prüfergebnis (erzeugt, Ziel: leer)
  berufe.py, berufe_nennungen.csv   Berufsangaben aus Taufen/Heiraten/Sterbefällen je Person (für die Website), Zuordnung in website/berufe_gruppen.csv
  beruf_dubletten.py, beruf_dubletten_vorschlaege.csv   mögliche Doppelpersonen über gleichen Namen + Beruf (K1 gleiches Paar, K2 Witwer, K3 unklar), Spalte Entscheidung J/N für Jörg; läuft automatisch mit ofb_link.py, J/N werden beim nächsten Lauf mit Begründung nach verknuepfungen_manuell.csv übernommen
  vornamen_kurzformen.csv      bekannte Kurzformen (Dina = Bernardina, Lena = Helena/Magdalena, Billa = Sibilla, Fritz = Friedrich, Louise = Aloysia/Ludovica), von ofb_link.py beim Vornamenvergleich genutzt; neue Kurzform nur mit Beleg im Hinweis
  netz_luecken.py, netz_luecken_vorschlaege.csv   getrennte Teilbäume des Familiennetzes mit gleichem Familiennamen: Wurzel (Person ohne Eltern) des einen Baums = Täufling im anderen Baum bzw. Taufe in Datteln (Kategorie A eindeutig, B einziger Kandidat, C mehrere, D Datteln), Spalte Entscheidung J/N für Jörg; läuft automatisch mit ofb_link.py, J/N werden beim nächsten Lauf als Person=Person nach verknuepfungen_manuell.csv übernommen (D nach querverweise.csv)
  mutter_kind_tod_pruefung.csv Mütter, die kurz vor/nach ihrem Neugeborenen starben (mutter_kind_tod.py), Spalte Entscheidung J/N für Jörg
  wikitree_*.csv/.txt          WikiTree-Abgleich und Begründungstexte
  auswaertige_eintraege.csv    Kirchenbucheinträge anderer Pfarreien (bisher Eickel), von uns im Original gelesen, nur Links. ofb_link.py macht daraus auswärtige Personen A… und Familien FA… (Spalte Auswaertig = J, GEDCOM `_AUSW`): sie verbinden nur Teilbäume, sind im Familiennetz gestrichelt und zählen in keiner Statistik. Eickeler Elternpaare werden untereinander automatisch zusammengeführt; Verbindungen nach Horneburg nur über Person=Person (J) mit Erwähnungen `A:<ID>:K/V/M` (Taufe), `A:<ID>:B/F` (Heirat), `A:<ID>:BV/BM/FV/FM` (Eltern von Bräutigam/Braut). Auswärtige ohne Verbindung zu einer Horneburger Person fallen weg.
  wikitree_ids_manuell.csv     WikiTree-ID von Hand je Erwähnung (z. B. `H:<Heirat-ID>:F` für eine Braut ohne Taufe), wird von ofb_link.py übernommen
  zeitung/                     Ergebnisse der Zeitungssuche (DDB)
  agenten/                     Transkriptions-Anleitungen und Rohdateien der Agenten
  scans/<Buch>/index.csv       Bildliste mit Matricula-/LAV-URLs (Bilder selbst nicht im Repo)
datteln/                   Taufen Datteln St. Amandus (in Arbeit), eigener Bestand
  taufen_datteln.csv           zusammengeführt aus agenten/*.txt (datteln2csv.py)
  agenten/ANLEITUNG_TAB.md     Transkriptionsanleitung (verbindlich)
  agenten/fortschritt.txt      erledigte Bilder, je Zeile „<Buch> <Bild> fertig“
  status.py                    zeigt Stand und nächstes offenes Paket
waltrop/                   Waltrop St. Peter – angelegt, Erfassung noch nicht begonnen
  buecher.csv                  alle 50 Matricula-Bücher (Art, Zeitraum, Bildzahl)
  scans/<Buch>/index.csv       Bildlisten aller Bücher (Bilder nicht geladen)
  agenten/ANLEITUNG_TAB.md     Entwurf der Transkriptionsanleitung (Abweichungen zu Datteln)
  agenten/fortschritt.txt, status.py, waltrop2csv.py   wie Datteln
  bekannte_eintraege.csv       aus Horneburg schon zitierte Waltroper Einträge (bei Erfassung gegenprüfen)
  familie_seidenpfennig_becker.md   sechs Tauffunde, Quellenprüfung zur Braut von 1798 und 1802
ahsen/                     Ahsen St. Marien – angelegt 12/2026, Erfassung durch Gemini beginnt mit KB015
  buecher.csv                  alle 25 Matricula-Bücher (Art, Zeitraum, Bildzahl)
  scans/<Buch>/index.csv       Bildlisten aller Bücher (Bilder nicht geladen)
  agenten/ANLEITUNG_TAB.md, AUFTRAG_GEMINI.md, RUECKMELDUNGEN.md, fortschritt.txt
  status.py, bilder_laden.py, ahsen2csv.py   wie Waltrop (taufen_ahsen.csv)
oer/                       Oer St. Peter und Paul – angelegt 12/2026, Beginn mit KB003_1 (Anleitung: oer/agenten/ANLEITUNG.md)
website/                   öffentliche Übersicht über alle OFBs (GitHub Pages), Anleitung: website/LIESMICH.md
  seite/                       HTML/JS/CSS der Seite (hier gestalten)
  bauen.py                     erzeugt Datensätze und Wortwolken nach website/_site/ (nicht eingecheckt)
  quellen_stamm.csv, namensgruppen.csv, vornamen_formen.csv   von Hand gepflegte Zuordnungen
```

## Arbeitsabläufe
**Transkription Datteln (Taufen)**
1. `python3 datteln/status.py` → nächstes offenes Paket (Reihenfolge KB028, KB024, KB022, KB019, KB016, …).
2. Scans laden, falls nicht vorhanden: `PFARREI=datteln-st-amandus python3 horneburg/matricula_dl.py KB024 datteln/scans`
3. Nach `datteln/agenten/ANLEITUNG_TAB.md` 2–3 Bilder erfassen → `datteln/agenten/<Buch>_<von>-<bis>.txt`, nach jedem Bild Zeile in `fortschritt.txt`.
4. `python3 datteln/datteln2csv.py` prüft Feldanzahl (kein `|` im Text)/doppelte IDs und schreibt `taufen_datteln.csv`. Kontrolle: laufende Nummern je Jahrgang lückenlos (siehe Jahresabschlüsse in `*_sonstiges`).
