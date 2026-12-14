# Hinweise aus der Weihnachtszeitung (Dezember 2026)

Beim Zusammenstellen der privaten Weihnachtszeitung („Horneburger Weihnachtsbote 2026“) aus `zeitungsfunde.jsonl` aufgefallen. Alles hier ist **Vorschlag für Jörg**; Lesungen und Verknüpfungen sind nicht geändert. Eingetragen sind nur die fünf von Jörg bestätigten WikiTree-IDs in `horneburg/wikitree_ids_manuell.csv` (Kindermann-25, Stiene-4, Schulte-1849, Berens-322, Wieland-635). Sie wirken beim nächsten Lauf von `ofb_link.py`.

## 1. Lesung „Steine“ → Stiene (erledigt, von Jörg bestätigt 12/2026)
- [[HOR_KB008_2-056-10]] Tod 2.9.1901, Pfarrer in Horneburg, gelesen „Franz Steine“. Bild: https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB008_2/?pg=56
- Zeitungsfund A048–A051 (Glocke 5.9.1901 u. a.): „Franz Stiene, Pfarrer zu Horneburg … geboren 1839 zu Warendorf“.
- Passend dazu STA_S_1895-129 „Theresia Stiene geb. Leder“ (im Kirchenbuch-Bemerkungsfeld als Mutter „Theresia Reder“ vermutet).
- Jörg bestätigt „Stiene“ (12/2026), in `sterbefaelle.csv` und der Rohdatei korrigiert. Offen: Eintrag der Mutter [[HOR_KB008_2-050-11]] („Theresia Reder“, „Pfarrer Steine“) am Bild prüfen, vermutlich ebenfalls Stiene, geb. Leder (STA_S_1895-129). Bild: https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB008_2/?pg=50

## 2. Verlobung Maria Tigges × Heinrich Elfert (Weihnachten 1907): welcher Heinrich?
- Zeitung A058 (Glocke 27.12.1907) Verlobung, A063/A064 (Glocke 19.5.1910) Tod der Ehefrau „nach kaum zweijähriger Ehe“ bei einem Besuch im Elternhaus.
- Aufgebot [[HOR_KB009_1-011-03]] „Heinrich Elfert?“ × Maria Tigges, 1908, „entlassen nach Beckum?“, Tod [[HOR_KB009_2-024-06]].
- Ein Heinrich Gottfried Elfert hat ein eigenes Aufgebot 27.4.1909 mit Auguste Michels [[HOR_KB009_1-012-04]]. Das WikiTree-Profil Elfert-24 gehört zu dieser Ehe. Elfert-24 also **nicht** für die Tigges-Ehe verwenden.
- Im OFB gibt es mehrere Heinrich Elfert ohne Zuordnung (Taufe 1880 [[HOR_KB007-034-05]], Ehemann 1908, Ehemann 1909, Ehemann 1920 [[HOR_KB009_1-022-08]]). Zu klären ist, ob der Witwer Tigges 1920 erneut heiratete.

## 3. Pühs/Püks (Frage F3): Zeitungsartikel 1941
- Zeitungsfund A194 (Tremonia 18.1.1941): Johanna Theresia Schulte, geb. 19.1.1860 in Horneburg, Witwe des Anton Puß (geb. 1.4.1855 in Hopsten, Kr. Tecklenburg, † 27.2.1918 in Horneburg), 7 Kinder, 4 Knaben und 3 Mädchen.
- OFB: Anton Pühs † 27.2.1918 (Datum stimmt), Ehefrau als „Theresia Schütte“ gelesen. Zwei Familien: Pühs mit 7 Kindern (4 Söhne, 3 Töchter, passt genau) und Püks mit 4 Kindern (1893–1896).
- Auffällig: Heinrich Püks, getauft 26.12.1894, und Heinrich Pühs, † 13.3.1895, könnten dasselbe Kind sein. Das spräche für eine einzige Familie; dann wäre die Zahl 7 nicht vollständig.
- In den Horneburger Taufen gibt es im Januar und Februar 1860 keine Theresia Schulte bzw. Schütte (nur zwei Taufen, [[HOR_KB006_1-044-01]] und [[HOR_KB006_1-044-02]]). Sie ist vielleicht anderswo getauft oder trägt einen anderen Namen.
- Neue Fakten (nicht belegt im Kirchenbuch): Geburtsort Hopsten des Ehemanns, Geburtsdatum der Frau.

## 4. Veraltete PIDs in `personenzuordnungen.csv`
- Die PIDs in `horneburg/zeitung/personenzuordnungen.csv` stammen aus einem älteren Lauf von `ofb_link.py` und zeigen heute auf andere Personen. Beispiel: I05571 war Wesener † 1852, heute ist es eine Person mit Taufe 1858. Wesener ist jetzt I05401.
- Vorschlag: Die Datei künftig über Erwähnungen (`S:<Tod-ID>:D`, `H:<Heirat-ID>:B` …) statt über PIDs zuordnen, so wie `wikitree_ids_manuell.csv`.

## 5. Weitere kleine Beobachtungen
- Goldene Hochzeit 1934 (A151–A158) ist die Ehe Bernard Joseph Schulte × Maria Elisabeth Schülken: kirchlich 29.11.1884 [[HOR_KB008_1-007-03]], standesamtlich 28.11.1884 (Zeitung feiert am 28.). Nicht verwechseln mit Joseph Schulte × Maria Sibilla Elisabeth Elfert, STA_H_1884-025.
- Silberhochzeit 1934 (A155/A156): Friedrich Karl Berens × Lucia Wieland [[HOR_KB009_1-013-02]], getraut von Pfarrer Kindermann („idem“). Laut Zeitung war Berens langjähriger Chef der Freiwilligen Feuerwehr Horneburg.
- Koppelkamp 1918 (A083): beide † 31.10.1918 um 9 Uhr nachmittags, beerdigt am 4.11.1918 in Reihe XV Nr. 182/183 [[HOR_KB009_2-057-03]], [[HOR_KB009_2-057-04]]. Die Zuordnung der Ehefrau („geb. Haus?“) zu August bestätigt die Zeitung („Eheleute August und Gertrud Koppelkamp“, 64 und 60 J.).
- Wesener † 1852 (A004): Die Zeitung nennt „Nachmittags 2½ Uhr“, das Kirchenbuch „Mittags 1½ Uhr“ [[HOR_KB006_3-025-08]].
- Elisabeth Ohrendorf, 80 Jahre 1930 (A128) = Taufe Licetta Henrietta Möller 15.7.1850 [[HOR_KB006_1-026-02]] (mittel). Die Heirat Ohrendorf ist im OFB nicht gefunden.

## 6. Schulte'sche Kapelle (A015, Kirmes Henrichenburg 1882): Musikantenfamilie Schulte
- Die Kirmes 1882 war in Henrichenburg, nur die Kapelle kam aus Horneburg (Jörg 12/2026). Leiter und Mitglieder nennt die Anzeige nicht.
- Lesung der Anzeige am Original durch Jörg (12/2026), ergänzt die lückenhafte Texterkennung: „… in meinem eigens dazu erbauten und schön dekorirten Zelte Ball statt. Montags, als am 2 Kirmestage, Concert. Die Musik wird ausgeführt von der Schulte'schen Kapelle aus Horneburg. … Hierzu ladet freundlichst ein H. Witte.“ Wirt in Henrichenburg also H. Witte.
- Musikanten namens Schulte in den Horneburger Büchern: die Brüder Vinzenz (Taufe [[HOR_KB002_1-051-05]], Musikant ab 1815, † 1820 [[HOR_KB005-024-08]]) und Henrich (Taufe [[HOR_KB002_1-047-05]], Musikant ab 1824, † 1847 [[HOR_KB006_3-019-10]]), beide verheiratet mit Töchtern des Organisten Franz Fleitmann; Henrichs Sohn Theodor (Taufe [[HOR_KB003-053-01]], ⚭ 1853 Sibilla Predeck [[HOR_KB006_2-011-07]], Musikus bis 1880, ab 1870 auch Krämer); Friderich, Musikant, † 1839 mit 29 J. [[HOR_KB006_3-010-07]]. Um 1882 ist nur Theodor als Musiker belegt, die Kapelle war also wohl seine (nicht belegt).
- **Vorschlag Tod→Person:** Theodor Schulte † 23.1.1908, 79 J., „Musikus & Kaufmann“ [[HOR_KB009_2-014-03]] / STA_S_1908-010 (im OFB eigene Person ohne Taufe) = Franz Theodor Henrich Schulte, Taufe [[HOR_KB003-053-01]]. Begründung: Das Standesamt nennt als Eltern „Heinrich Schulte und Wilhelmine geb. Flitmann?“ (= Familie Schulte × Fleitmann ⚭ 1824 [[HOR_KB004-022-07]]), Alter passt (geb. 21.2.1828), Beruf Musikus wie 1853–1880, Sohn Theodor Wilhelm † 1910 (STA_S_1910-097) nennt als Eltern Musikus Theodor Schulte und Sibilla Predeck. Stand des Vaters in STA_S_1908-010 als „Küster?“ gelesen, am Bild prüfen (evtl. Musiker). Entscheidung J/N: Jörg.
- **Prüfen:** Friderich Schulte, Musikant, † 11.8.1839 mit „29 J. 22 Tage“ [[HOR_KB006_3-010-07]] ist im OFB ohne Taufe. Einziger Kandidat: Fridericus, Sohn von Vinzenz Schulte × Bernardina Horn, getauft 18.7.1811 [[HOR_KB003-033-05]]. Dann wäre er 28 J. 24 Tage alt gewesen (Jahr weicht ab, Tage passen fast). Kein Vorschlag ohne Blick ins Bild (Link: https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB006_3/?pg=10).
- Weitere Musiker um 1880 (ob sie bei Schulte spielten, ist offen): Wilhelm Fimpler († 1897), Heinrich Joseph Fimpler (* 1850), Hermann Inkmann († 1884), Peter Hopmann († 1887).

## 7. Gemeindewahl 1891 (A030): Carl Müschenborn und Jacob Mertens
- **Carl Müschenborn** (ausscheidender Gemeindeverordneter Klasse II, Okt. 1891) = Lohgerber Carl Nicolaus Müschenborn, Taufe 3.3.1839 [[HOR_KB006_1-010-07]], ⚭ 1869 Anna Maria Papenhoff [[HOR_KB006_2-023-01]], † 15.5.1915 [[HOR_KB009_2-047-02]] / STA_S_1915-104. Andere Carl Müschenborn scheiden aus: Vater Carl (Ferdinand) † 1879 [[HOR_KB008_2-030-01]], Sohn Carl Philip * 1869 (1891 erst 22).
- WikiTree: Müschenborn-2 hat gleichen Namen, Geburt 2.3.1839 (Taufe 3.3.) und gleiches Sterbedatum. **Vorschlag** für `wikitree_ids_manuell.csv`: `S:HOR_KB009_2-047-02:D;Müschenborn-2`, Entscheidung J/N: Jörg. Im OFB haben die Müschenborn bisher keine WikiTree-ID, obwohl WikiTree die Familie ab Carl Ferdinand führt (u. a. Müschenborn-1 = Carl Philip, Papenhof-1, Jäger-1324) – Abgleich lohnt sich.
- **Jacob Mertens** („Letzterer inzwischen verstorben“) = Förster Jacob Mertens, Horneburg Nr. 1, ⚭ 1858 Plankermann [[HOR_KB006_2-014-05]], † 6.6.1890 [[HOR_KB008_2-043-06]] / STA_S_1890-107; einziger Jacob Mertens in Horneburg. Alter im Kirchenbuch 52 J., im Standesamt 72 J. 3 M. 10 T. (Heirat 1858 mit 40 J. 3 M. 13 T. passt zu 1818, „52“ im KB am Bild prüfen: https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB008_2/?pg=43). Kein WikiTree-Profil gefunden.
