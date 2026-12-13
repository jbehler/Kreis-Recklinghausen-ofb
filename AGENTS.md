# AGENTS.md – Arbeitsanweisung für KI-Modelle und Helfer

Dieses Repository enthält Ortsfamilienbücher (OFB) für Orte im Kreis Recklinghausen, aufgebaut aus Kirchenbüchern (Matricula) und Standesamtsregistern (Landesarchiv NRW). Projektleitung: Jörg Behler (WikiTree: Behler-24). Sprache aller Dateien und Antworten: Deutsch.

Lies diese Datei vollständig, bevor du etwas änderst.

## Grundregeln (immer gültig)
1. **Nie raten.** Unsicheres beim Lesen direkt am Wort mit `?` markieren (`Schmidt?`), Unleserliches als `?`, betroffene Felder in der Spalte `Unsicher` nennen.
2. **Quellengetreu.** Namen nicht normalisieren, keine Schreibweisen „verbessern“. Normalisierung passiert nur in Auswertungsskripten.
3. **Jede Identifizierung braucht eine Begründung mit Quellenverweis.** Manuelle Entscheidungen stehen in `horneburg/verknuepfungen_manuell.csv` mit Begründungstext; Verweise als `[[ID]]` (z. B. `[[HOR_KB004-017-05]]`). Daraus entsteht Biografietext für WikiTree.
4. **Eindeutiges wird automatisch verknüpft, alles andere ist ein Vorschlag** für Jörg (J/N). Johann, Maria und Anna sind häufig nur Taufnamen-Zusätze; hat nur ein Kandidat den vollen Namen bzw. Rufnamen, gilt das als eindeutig.
5. **Originalbilder zeigen.** Bei jeder Rückfrage an Jörg den Bildausschnitt bzw. Matricula-/DFG-Link angeben (Spalten `Link`, `Ausschnitt`).
6. **Nichts löschen, was manuell entschieden wurde.** Zeilen mit `J`, `N` oder `VERBOTEN` in `verknuepfungen_manuell.csv` bleiben erhalten.
7. **Kleine Arbeitspakete nacheinander** (2–3 Bilder je Paket), Fortschritt nach jedem Bild sichern (siehe unten). Nicht stark parallelisieren.
8. **Ausgeschlossen:** KB014 Horneburg (Aldekerk). Nur katholische Bücher. Horneburg: Sterbefälle bis 1938, Standesamts-Heiraten 1874–1899.
9. Bei Software-Updates immer Doku und Release Notes (Breaking Changes) prüfen; wenn nicht auffindbar: nachfragen.
10. **Trennzeichen nie im Text.** In `querverweise.csv` kein Semikolon in Hinweis, Begründung usw. (Trennzeichen `;`, sonst verschieben sich die Spalten), stattdessen Komma oder Gedankenstrich; nach jeder Änderung `python3 pruefe_querverweise.py` (muss „0 fehlerhaft“ melden). In den Transkriptionsdateien (`*.txt`, Pipe-getrennt) kein `|` im Feldtext, stattdessen `/` oder Komma.

## IDs (seit Dezember 2026 mit Ortskürzel)
- Kirchenbuch-Einträge: `<ORT>_<Signatur>-<Bild dreistellig>-<Nr. zweistellig>`, Ortskürzel `HOR_` Horneburg, `DAT_` Datteln, `WAL_` Waltrop, `AHS_` Ahsen (z. B. `HOR_KB007-046-03`, `DAT_KB024-071-05`, `WAL_KB022_1-062-11`). Die Spalte `Signatur` und die Ordner `scans/<Signatur>/` bleiben ohne Kürzel (Matricula-Signatur, daraus entstehen die Links).
- Standesamt: `STA_H_<Jahr>-<Nr>`, `STA_S_<Jahr>-<Nr>` ohne Ortskürzel (Register Standesamt Waltrop, gilt für alle Orte des Amts).
- Zuordnung alte → neue IDs: `id_umstellung_2026-12.csv`.
- `horneburg/taufen.csv` wird direkt gepflegt; `erfassung2csv.py` nicht mehr ohne Not ausführen (überschreibt Lesungskorrekturen, deshalb nur mit `--erzwingen`).

## Lizenzen
Eigene Arbeit des Projekts: **CC0 1.0** (`LICENSE`, Ausnahmen im `README.md`). Nichts Fremdes einchecken, das nicht frei ist.
- Matricula (Bistumsarchiv Münster): Bilder **CC BY-NC-ND** – Bilder nicht ins Repository, nur Links. Daten nur nach Personenstands- und Datenschutzrecht; Veröffentlichungen dem Bistumsarchiv mitteilen (Link genügt).
- Landesarchiv NRW / DFG-Viewer: Digitalisate **CC BY-SA 4.0**, Erschließungsinformationen CC0. Zitierform „Landesarchiv NRW Abt. Ostwestfalen-Lippe, P 9/13 Nr. …“ (kurz „LAV NRW OWL, P 9/13 …“), im Internet mit beständigem Verweis.
- Deutsches Zeitungsportal (DDB): Hinweis „Powered by Deutsche Digitale Bibliothek“, Lizenz je Ausgabe prüfen; OCR-Auszüge sind von CC0 ausgenommen.
- WikiTree: nur IDs und Links einchecken, keine Profilangaben (Name, Daten, Orte) – WikiTree erlaubt Kopien nur für die eigene Forschung. `wikitree.py` schreibt sie in die lokale `horneburg/wikitree_treffer_wt.csv`.
Scans werden deshalb **nicht** eingecheckt; sie lassen sich mit den Download-Skripten neu laden (die `index.csv` je Buch enthält alle Bild-URLs).

## Aufbau
```
querverweise.csv           Verweise zwischen den Büchern/Pfarreien (Semikolon-getrennt, 10 Spalten), Prüfung: pruefe_querverweise.py
horneburg/                 OFB Horneburg (St. Maria Magdalena) – vollständig erfasst
  taufen.csv, heiraten.csv, sterbefaelle.csv     Kirchenbücher (Matricula), eine Zeile je Eintrag
  standesamt_heiraten.csv, standesamt_sterbefaelle.csv   Standesamt Waltrop (LAV NRW OWL, P 9/13), nur Horneburg
  verknuepfungen_manuell.csv   Jörgs Entscheidungen (J/N/VERBOTEN) mit Begründung  ← wichtigste Handarbeit
  verknuepfungen_auto.csv, verknuepfung_vorschlaege.csv   erzeugt von ofb_link.py
  offene_faelle.md             ungeklärte Zuordnungen mit Quellen und Einschätzung (z. B. Fall 17 Schwarzhof 1815)
  ofb_personen.csv, ofb_familien.csv, horneburg_ofb.ged   Ergebnis (erzeugt)
  ofb_unstimmigkeiten.csv, ofb_konflikte.csv              Prüfergebnis (erzeugt, Ziel: leer)
  mutter_kind_tod_pruefung.csv Mütter, die kurz vor/nach ihrem Neugeborenen starben (mutter_kind_tod.py), Spalte Entscheidung J/N für Jörg
  wikitree_*.csv/.txt          WikiTree-Abgleich und Begründungstexte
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
ahsen/                     Ahsen St. Marien – angelegt 12/2026, Erfassung durch Gemini beginnt mit KB015
  buecher.csv                  alle 25 Matricula-Bücher (Art, Zeitraum, Bildzahl)
  scans/<Buch>/index.csv       Bildlisten aller Bücher (Bilder nicht geladen)
  agenten/ANLEITUNG_TAB.md, AUFTRAG_GEMINI.md, RUECKMELDUNGEN.md, fortschritt.txt
  status.py, bilder_laden.py, ahsen2csv.py   wie Waltrop (taufen_ahsen.csv)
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

**Website** (alle Agenten dürfen sie ändern, Regeln in `website/LIESMICH.md`)
1. Seite in `website/seite/` bzw. Auswertungen in `website/bauen.py` ändern, keine Zahlen von Hand.
2. `python3 website/bauen.py` muss fehlerfrei laufen, Seite lokal ansehen (`cd website/_site && python3 -m http.server`).
3. Pull Request auf `main`; nach dem Merge baut `.github/workflows/website.yml` die Seite neu und veröffentlicht sie.
4. Ist ein Buch fertig erfasst, in `website/quellen_stamm.csv` den Stand auf `erfasst` setzen.

**Verknüpfung Horneburg** (im Ordner `horneburg/`)
1. `python3 ofb_link.py` (erzeugt Personen, Familien, GEDCOM, Vorschläge)
2. `python3 pruefe.py` → muss `0 -> ofb_unstimmigkeiten.csv` melden
3. Vorschläge ansehen: `python3 vorschlag.py next`; Entscheidungen speichern mit `entscheidung_add.py` (immer mit Begründung)
   Typ `Heirat=Heirat` (Quelle/Ziel `<Heirat-ID>:B` bzw. `:F`) führt dieselbe Person in zwei Heiratseinträgen zusammen, z. B. Witwer ohne Horneburger Taufe.
   Typ `Person=Person` (Quelle/Ziel als Erwähnung `T:<Taufe>:K/V/M`, `H:<Heirat>:B/F`, `S:<Tod>:D`) führt zwei beliebige Erwähnungen zusammen, z. B. Vater einer Taufe = Täufling, wenn die Heirat fehlt.
4. `python3 begruendung.py` → `wikitree_begruendungen.txt`
5. `python3 mutter_kind_tod.py` → `mutter_kind_tod_pruefung.csv` neu (Entscheidungen bleiben erhalten); die Website rechnet die Kategorie bei jedem Bau selbst neu.
Benötigt: Python 3.10+, Pillow (für tile.py), python-gedcom (nur zur GEDCOM-Prüfung).

## Stand (Dezember 2026)
- Horneburg: Kirchenbücher und Standesamt erfasst und verknüpft; ca. 8.280 Personen, 2.130 Familien, Prüfung 0 Unstimmigkeiten.
- Offene Fälle mit konkurrierenden Zuordnungen stehen in `horneburg/offene_faelle.md` (Fall 17: Taufe Anna Maria Franziska Schwarzhof 1815 = Ehefrau Ketteler † 1893 oder Ehefrau Veidt † 1899 Hörde?).
- Offene Entscheidungen für Jörg: Wesener (Tod 1852 = Ehemann Füsting; Taufe 1771), Pühs/Püks gleiche Familie, Werner Bencke 1795; ca. 360 Heirat→Taufe- und 290 Tod→Person-Vorschläge, 75 STA-Tod=Tod-Vorschläge (Standesamt = Kirchenbuch bei abweichender Schreibweise, z. B. Inkmann/Jackmann).
- Heirat→Taufe (Dez. 2026): die 255 offenen Fälle sind in 14 Musterfälle gruppiert (`horneburg/heirat_taufe_musterfaelle.md`, Zuordnung je Fall in `horneburg/heirat_taufe_gruppen.csv`). Jörgs Grundsatzentscheidungen M1–M14 stehen noch aus; danach Regeln in `ofb_link.py` bzw. `verknuepfungen_manuell.csv` übernehmen.
- Horneburg 1640–1700 (Dez. 2026): Fehllesung „Schmidt/Schmedt/Rhaidt“ mit Jörg Bild für Bild korrigiert → Familien **Schenck(e)** und **Rheidt** (Churf. Kornschreiber), dazu Sontag; bewusst geblieben: „Rhaidt“ 1642 (lat.), „Schmedes?“ zu Waltrop (evtl. Schmehrs), „Schmidt“ [[HOR_KB001_1-035-04]] (unlesbar). Schencke-Heiraten entschieden (drei Witwen mit zweiter Ehe: Wetterkamp/Mues, Schulte/Kötter, Schulte/Trottenberg). **Offen, nach den übrigen Prüfungen erneut ansehen:** Theodorus ⚭ 1684 [[HOR_KB001_2-012-13]] und ⚭ 1690 [[HOR_KB001_2-013-10]] (zwei Theodor Schencke gleichzeitig? Taufe 1655 oder unbekannt), Wilhelmus ⚭ 1690 Hockenbrink [[HOR_KB001_2-013-09]] (Taufe 1652 oder 1658), Familie Wilhelmus Schencke ⚭ Anna Catharina Gerlings (Kinder 1706–1716, Heirat nicht in Horneburg; Vater evtl. Taufe 1682).
- Datteln Taufen: KB028 (1878–1897) fertig, 2.411 Taufen, Nummern lückenlos. KB024 (1854–1877) fertig (Bilder 1–241), 2.583 Taufen, Nummern je Jahrgang lückenlos, Jahresabschlüsse in `*_sonstiges`. KB022 (1840–1853, 144 Bilder, 10 Einträge je Doppelseite): Bilder 1–10 fertig (1840 Nr. 1–79), weiter ab Bild 11. Danach KB019, KB016 …
- Arbeitsweise ab KB022 (mit Jörg abgestimmt): Pakete zu 5 Bildern; je Doppelseite nur 4 Ausschnitte (y 0.12–0.58 und 0.54–1.0, jeweils links x 0–0.52 und rechts x 0.48–1.0, Zielbreite 900) mit `horneburg/tile.py`. Nummerierte Nottaufen/Totgeburten ohne Namen stehen in `*_sonstiges` mit „Nr. x/Jahr“ (für die Lückenprüfung mitzählen). Taufender 1840: Hackfurth Pfr., vertretungsweise Lephoff? (Horneburg).
- Bekannte Leseunsicherheiten Datteln: Stand „Weber?“ (evtl. Maler) und „Höfner?“ (evtl. Kötter) einheitlich markiert, später gesammelt prüfen; Namensvarianten (Pflips/Philips, Joemann/Jömann, S/L/T-Anfangsbuchstaben).
- Waltrop St. Peter (Dez. 2026 angelegt): Bildlisten aller Bücher, Anleitungsentwurf für KB022_1 (Taufen 1855–1874). ID-Schema `WAL_…`, Reihenfolge KB022_1, KB026, dann rückwärts (mit Jörg abgestimmt). Nur Bildliste laden: `NUR_INDEX=1 PFARREI=waltrop-st-peter python3 horneburg/matricula_dl.py <Buch> waltrop/scans`.
- Ahsen St. Marien (Dez. 2026 angelegt): Matricula-Pfarrei `ahsen-st-marien`, 25 Bücher in `ahsen/buecher.csv`, Bildlisten geladen. Taufen in der Reihenfolge KB015 (1860–1901), dann rückwärts KB012, KB009, KB005_1, KB004, KB003, KB001 (mit Jörg abgestimmt). Erstlesung durch Gemini auf Branch `antigravity/ahsen-kb015` nach `ahsen/agenten/AUFTRAG_GEMINI.md`, nach Paket 1 (Bilder 1–5) Halt für Jörgs Prüfung. Offen: Verhältnis der sich überschneidenden Taufbücher KB003/KB004/KB005_1. Bilder je Paket: `python3 ahsen/bilder_laden.py <SIG> <von> <bis>`.
- Querverweise zwischen den Kirchenbüchern (Dez. 2026): `querverweise.csv` im Hauptordner. Je Verweis auf ein anderes Buch oder eine andere Pfarrei (Randvermerk „getraut in …“, Wohnort Horneburg/Datteln) eine Zeile mit Quelle_ID, Ziel_ID, Status (eindeutig/vorschlag/offen/wohnort), Begründung und Spalte Entscheidung für Jörg (10 Spalten, kein Semikolon im Text, Prüfung mit `python3 pruefe_querverweise.py`). Horneburg und Datteln werden dabei nicht geändert. Für Waltrop gibt es dazu `waltrop/erwaehnungen_in_horneburg_datteln.csv`. Auftrag an ChatGPT zur Erfassung der Waltroper Taufen: `waltrop/agenten/AUFTRAG_CHATGPT.md`, Bilder je Paket mit `python3 waltrop/bilder_laden.py <SIG> <von> <bis>`.
- Familie Peler/Behler (Dez. 2026): Bernardus Henricus Peler ⚭ Horneburg 24.4.1736 mit Dimissoriale (Heimatpfarrei unbekannt), = Joannes Bernardus Behler ⚭ 1747 (Witwer), verknüpft 12/2026 (J): Taufe 1745 „Joannes Bernardus Belers“, Tod der Frau 1745 „Gysenbergs conducta Belers“, Tod der Tochter aus 1. Ehe 9/1747 „Bernardi Behlers et A. M. Gysenbergs“; Tochter Anna Maria ⚭ 1761 Niehaus in Waltrop (Fall 26/27). Ihre Kinder in Waltrop (Dez. 2026, über Register R001 Bild 97 gefunden, Originale gelesen, in querverweise.csv): 8 Taufen 1762–1783 (KB005_1 bis 1779, danach KB008, Abschrift KB014_1), Mutter-NN schwankt Belers/Biels?/Christ. … bemers?/Belers?/Behnen/Beller?; Paten u. a. Stiefmutter Maria Cathar. Belers 1769 und Halbbruder Joes Adolphus Beller 1783; zwei Kinder † 1766/1767 (KB006_2). Ehemann „Joes Petrus Niehus maritus“ † Sept. 1787 (KB010 Bild 14); Tod der Frau nicht gefunden (KB010 1783–1811 und KB015_1 1809–1832 vollständig gelesen), keine Wiederheirat in KB009 Sept. 1787–Feb. 1811 (Ende des Buchs). Heiraten von Töchtern in KB009: 2.7.1803 Elisabetha Neuhauß × Petrus Vollman, Eltern „Petrus Neuhauß, Anna Maria Behmer“ (Bild 40, offen, keine Taufe einer Elisabeth bekannt) und 20.10.1807 Anna Maria Niehauß × Bernardus Wilhelmus Storckbaum? aus Niederaden, Eltern „Petrus Niehauß, Anna Maria Beiler“ (Bild 50, wohl Joanna Maria *1780); KB009 vermerkt verstorbene Eltern nicht, daher kein Hinweis auf ihr Todesjahr. Enkel-Taufen in KB011 (Jan. 1803–Dez. 1816, Bilder 80–155 vollständig): 6 Taufen Vollman × (Catharina) Elisabetha Niehauß ex Elmenhorst 1804–1816 (offen wie die Heirat 1803, 1807 Vater „Joannes Henricus“ Vollman), 3 Taufen Storck(enbaum) × Anna Maria Niehauß 1809–1814 (vorschlag, Paten Onkel Joannes Henricus und Tante Elisabetha Niehauß); die Großmutter ist nie Patin. Konkurrenz offen: Franciscus Holtkotte × Anna/Joanna Maria Niehauß ex Leveringhausen (Kinder 1803, 1808, 1811), Herkunft der Frau unbekannt. KB016 (ab 1820) noch nicht gelesen. Waltroper Heiraten fehlen Mai 1762–Aug. 1769 (KB006_1 und Abschrift KB014_2). Herkunft weiter offen. Dispens 16.2.1747 im Generalvikariatsprotokoll Köln GVP080 Bl. 37 gefunden (`quellen/gvp/`), ohne Herkunft. GVP-Bände haben vorne nur ein Sachregister (keine Namen); GVP069 (1736) Januar–Mai vollständig gelesen: kein Peler/Behler, keine Horneburger Lizenz (Ergebnis in `quellen/gvp/README.md`). Suche nach seiner Taufe in **Datteln KB006 (Taufen 1695–1712, lateinischer Fließtext)**: Anleitung `datteln/agenten/ANLEITUNG_KB006.md`, Bilder 1–50 fertig (bis Feb. 1704, Pakete zu 3 Bildern `KB006_<von>-<bis>.txt`), **weiter ab Bild 51** vollständig (mit Jörg abgestimmt), danach KB007 (1712–1736). Funde: 20.2.1695 Henricus, Eltern Joes Poëler et Margaretha [[DAT_KB006-004-01]]; 11.3.1696 Kind von Joan Poeler und Margaretha Poelers [[DAT_KB006-010-04]] (Vorname auch für Jörg unlesbar); danach bis 1702 kein Poeler/Peler mehr; 29.4.1703 Joes Theodorus, Eltern Joannes Moller? (zuerst Poler gelesen, Jörg: Poller oder Moller, M wie in Margaretha) und Elisabetha Leve [[DAT_KB006-047-10]] (querverweise.csv offen), bis Feb. 1704 kein weiterer Poler. Familie Moller/Möller in Datteln 1703/04 (Hinrich, Vincentius, Conradus, Joes Mollor) ist eine andere Familie (deutliches M). **Achtung:** Die maschinenschriftliche Abschrift AS001 (Taufen 1643–1712, KB006 = Bilder 155–214) liest den Eintrag 29.4.1703 als „Joanne Moller et Elisabetha Leve“, 1697 tauft „Jois Moller et Elisabetha Raulff“ – Poler 1703 ist damit wieder offen. AS001 bestätigt dagegen Poeler 1695 (Paten Henricus Stimberg, Mechtildis Dreishoff) und 1696 (Kind „Jorg. Bap.“), 1711 ist ein Georgius Pöller Pate (AS001 Bild 209, evtl. das Kind von 1696). Texterkennungs-Suche (tesseract) in AS001 1704–1712 fand keine weitere Poeler/Peler-Taufe und keinen Bernardus Henricus Peler (Texterkennung lückenhaft, also kein sicherer Ausschluss). Heiratsabschrift AS002 (1643–1710, 1712–1753, 1781–1831, Lücken 14.1.1710–8.1.1712 und 1753–1781) per Texterkennung durchsucht: keine Heirat eines Poeler/Pöller/Peler/Behler bis 1753 (Pöhler erst ab 1780er), kein Georgius Pöller, keine Heirat Moller × Raulff. Aber: 3.11.1701 heiraten Joan **Friehoff** und Elisabeth Leve (Original KB004 Bild 99 deutlich Friehoff, AS002 Bild 54) – vermutlich die Eltern von 1703 (Moller = Beiname/Müller?, nicht belegt). Datteln-Bücher: `datteln/buecher.csv` (u. a. KB004 Heiraten 1668–1710, KB005 Sterbefälle 1682–1737, Abschriften AS001–AS005). Namen mit -peler (Winpeler/Vrnipelers 1696–1700) und „Bernardus Henricus“ anderer Familien (Os(ten?) 1698, Ho?derman 1699) in `*_sonstiges` vermerkt, nicht als Treffer gewertet. Familie Thorhove (Thor Hove, deutlich ab 1700) = Hove ex Meckinghove (12.10.1702 [[DAT_KB006-044-08]], gleiches Paar mit Anna Gantefort) und im-Hove-Spuren 1695–1702 in querverweise.csv. Jahresabschlüsse: 1695 „63“ (erfasst 69), 1696 „82“ (stimmt), 1697 „70“ (stimmt), 1698 „67?“ (erfasst 69), 1699 „56“ (stimmt), 1700 „64“ (erfasst 65), 1701 „75“ (stimmt ohne den später nachgetragenen Eintrag [[DAT_KB006-039-13]]), 1702 „89“ (erfasst 85, Ausschnitte lückenlos, Differenz offen), 1703 „68“ (stimmt). Kopfzahl „1696“ auf Bild 6 ist irrig. Pfarrer: Joes Wernerus Fabritius. Helfer für Ausschnitte: je Seite 3 Bänder (y 0.02–0.36, 0.34–0.68, 0.66–1.0, x 0.04–0.52 / 0.48–0.98), Graustufen mit Autokontrast, Breite 1100. Scans laden: `PFARREI=datteln-st-amandus python3 horneburg/matricula_dl.py KB006 datteln/scans`.
- Website (Dez. 2026): ersetzt das Claude-Artefakt „Ortsfamilienbuch Horneburg – Übersicht“, damit Claude, ChatGPT und Gemini sie pflegen können. Quelle `website/`, Veröffentlichung über GitHub Pages (Workflow `website.yml`). Vor dem Start muss Jörg das Repository öffentlich schalten und unter Settings → Pages die Quelle „GitHub Actions“ wählen.
- Todesursachen (Dez. 2026): Kirchenbücher nennen 1810–1909 meist eine Ursache (989 Einträge), davor/danach kaum, das Standesamt nie. Zuordnung der 226 Schreibweisen zu Gruppen in `website/todesursachen_gruppen.csv` (Vorschlag, Jörg prüft noch). Mit Jörg abgestimmt: ganze Pfarrei, Auszehrung und Schwindsucht getrennt, „Schwäche“ nach Alter geteilt (unter 1 Lebensschwäche, ab 50 Altersschwäche), bei mehreren Ursachen zählt die erste. Website-Abschnitt „Todesursachen nach Jahrzehnt und Alter“ mit Zusatzzeile „Mutter starb um eine Geburt“: Frauen ±42 Tage um den Tod ihres Kindes unter 1 Jahr oder ≤42 Tage nach einer Geburt, dazu alle mit Ursache Kindbett; gezählt werden OFB-Verknüpfung, Name der Mutter im Sterbeeintrag des Kindes oder J von Jörg, nur gleicher Nachname = Vorschlag (`horneburg/mutter_kind_tod_pruefung.csv`). Kinder ohne Taufe sind im OFB nie mit einer Familie verknüpft, deshalb findet die reine OFB-Auswertung nur wenige Fälle.
- **Offen, später abarbeiten (Jörg, Dez. 2026): Familie Jansen in Rapen.** Rosa Jansen geb. Berger, 27 J., † 5.11.1904 im Wochenbett [[HOR_KB009_2-004-05]], Kind Maria † 2½ Std. nach Nottaufe, „im Arm der Mutter“ begraben [[HOR_KB009_2-004-06]]. Vorname des Ehemanns (Bergmann) nicht genannt. Nottaufe nicht im Horneburger Taufbuch (Rapen gehörte zur Pfarrei Datteln), Heirat nicht in Horneburg und nicht in den erfassten Standesamtsheiraten 1874–1899. Suchen: Heirat um 1897–1902 in Datteln KB031 (Heiraten 1894–1913) bzw. Standesamt Datteln, Herkunft der Rosa Berger (geb. um 1877, nicht in den Dattelner Taufen 1876–1878). Zu prüfen, ob Antonia († 1907, 4 M., Rapen [[HOR_KB009_2-013-04]]), Franziska († 1910, 2 J., Rapen [[HOR_KB009_2-025-04]]) und Heinrich Jansen (Bergmann, † 1908 Erkenschwick [[HOR_KB009_2-014-08]]) dazugehören.
- Tod→Familie (Dez. 2026, mit Jörg abgestimmt): `ofb_link.py` ordnet Verstorbene ohne Taufe im OFB (Kinder nach 1904, ungetaufte Kinder, Auswärtsgeborene) der Familie ihrer Eltern zu. Automatisch nur, wenn der Sterbeeintrag (Kirchenbuch und Standesamt zusammen) Vater mit Vor- und Familienname und Mutter mit Vor- und Geburtsname nennt, das Alter angegeben ist, das Geburtsjahr in die Zeit der Familie fällt und genau eine Familie passt. Sonst Vorschlag (Typ `Tod->Familie`, Ziel = eine Heirat- oder Taufe-ID der Familie), ebenso wenn die Familie ein Taufkind ohne Sterbeeintrag mit ähnlichem Vornamen/±4 Monate Geburt hat (dann eher Tod→Person, z. B. Ludowica/Louise Saarmann 1896) oder schon einen Todesfall am selben Datum. Vorschläge nur bei genau einer Kandidatenfamilie oder starken Kandidaten (mit Jörg abgestimmt). Stand nach Zusammenführung mit main: 41 automatisch, 230 Vorschläge zu 223 Sterbefällen. Dazu 20 Sterbefälle über Eltern, Vorname und Alter mit ihrer Taufe verknüpft (Tod→Person J, von Jörg pauschal bestätigt) sowie Clementine und Ludowica Saarmann.
- `ofb_link.py` ist ohne festen `PYTHONHASHSEED` nicht deterministisch (Tod→Person-Zuordnungen wechseln); für Vorher/Nachher-Vergleiche `PYTHONHASHSEED=0` setzen.
- Test lokaler Modelle (Open WebUI, „Inkling 2 Mini“) für Kurrent-Rohlesung läuft separat; Referenz: 30 geprüfte Zeilen aus KB028.
- Modelltest (Dez. 2026): `modelltest/` – Prompt für ChatGPT u. a. (`PROMPT_CHATGPT.md`), 10 Testbilder 1651–1885 mit 102 Referenz-Taufen (`testbilder.csv`), Antworten unter `antworten/<modell>/`, Aufwand in `protokoll.csv`, Auswertung `python3 modelltest/vergleich.py <modell>`. Für Modelle, die selbst im Repository arbeiten (z. B. ChatGPT mit GitHub-Verbindung): `modelltest/ANLEITUNG_AGENT.md` (Bilder laden mit `python3 modelltest/bilder_laden.py`, blind lesen – vorhandene Lesungen nicht öffnen).
- Offene Fragen zum Gegenlesen durch ein zweites Modell: `modelltest/offene_fragen/FRAGEN.md` (F1 Bencke-Braut 1796, F2 Wesener-Alter, F3 Pühs/Püks, F4 Pate 1666), Bilder mit `bilder_laden.py`, Antworten unter `antworten/<modell>.md`. Nicht blind; das Modell ändert keine Daten, entschieden wird nur von Jörg.

## Hinweise für Modelle mit wenig Kontext
- Arbeite immer nur an einem Paket. Lies `fortschritt.txt`, nicht alle Rohdateien.
- Große Dateien (`dubletten_vorschlaege.csv`, `vorkommen.csv`, GEDCOM) nicht komplett lesen, sondern gezielt filtern.
- Ändere `ofb_link.py` nur mit anschließendem `pruefe.py`-Lauf und vergleiche `verknuepfungen_auto.csv` vorher/nachher.
