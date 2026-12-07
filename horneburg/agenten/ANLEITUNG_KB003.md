# Anleitung: Taufbuch Horneburg KB003 transkribieren

Quelle: kath. Pfarrei St. Maria Magdalena, Horneburg (Vest Recklinghausen, Kurköln), Taufbuch KB003 (1779–1835), Latein, später evtl. Deutsch, Matricula.
Scans: horneburg/scans/KB003/KB003_<NNN>_<Label>.jpg  (NNN = Bildnummer = ?pg=NNN im Matricula-Link).
Jedes Bild ist eine Doppelseite: linke Seite ca. x 0.03–0.50, rechte Seite ca. x 0.48–0.97 (relativ). Oben links auf jeder Seite steht eine Bleistift-Seitenzahl (unterstrichen) – das ist KB_Seite. Eine zweite Tintenzahl oben rechts ignorieren.

## Ausschnitte erzeugen und lesen
    python3 horneburg/tile.py <bild.jpg> <ausgabe.jpg> x0 y0 x1 y1 700
KB003-Scans sind groß (ca. 2700 px breit, Doppelseite): linke Seite x 0.0–0.52, rechte Seite x 0.48–1.0. Pro Seite 3 Abschnitte (y 0–0.36, 0.32–0.68, 0.64–1.0) mit Zielbreite 1000, also 6 Ausschnitte pro Bild. Am Rand stehen oft Ortsvermerke (z. B. „Meckinghoven“, „Horneburg“, „Becklem“) – diese als Vater_Ort_Hof erfassen. Die ersten Bilder enthalten gedruckte Verordnungen (nicht erfassen, nur in „sonstiges“ notieren). Prüfe am ersten Bild die Seitengrenzen. Ausschnitte nach tiles/<deinname>/ schreiben und mit dem Read-Tool ansehen. Für schwierige Wörter einen engeren Ausschnitt in höherer Breite (z. B. 900) erzeugen.

## Was erfassen
Jeden Taufeintrag. Das Buch ist ein Mischbuch: Heiraten, Sterbefälle, Firmungen, Notizen NICHT als Taufe erfassen, sondern je eine Zeile in die Datei „sonstiges“ (Bild, Seite, Art, Datum, Kurzinhalt).
Schreibweise quellengetreu (Joannes, Diethericus, Dochter …), Vornamen nicht normalisieren. Latein ebenso (Genitiv/Dativ in den Nominativ setzen: „Joannis Schulte“ → Vater Joannes Schulte; „Patrini Joanne Westkamp“ → Joannes Westkamp).
Typische Formeln: „ist N.N. sein Sohn / seine Dochter getaufft worden und genandt X; die taufpatten / gevattern / Zeugen sind gewesen A und B“; lateinisch „baptizatus/a est … filius/filia legitimus/a … patrini / susceptores / levantes …“.
Titel/Ämter (D., Dn., Dna., Fraw, Pastor, Kellner, Cellarius, Rentmeister, „zu/zur/auf der/im <Hof/Ort>“) in Bemerkung bzw. Ort aufnehmen.
NIE raten. Unsicheres mit „?“ direkt am Wort markieren (Schmidt?), ganz Unleserliches als „?“; die betroffenen Felder in Spalte Unsicher nennen.

## Datum
Datum_Quelle wörtlich. Datum_ISO: 7bris=September, 8bris=Oktober, 9bris=November, Xbris=Dezember. Wenn 7/8/9bris nicht sicher unterscheidbar: aus der Reihenfolge der Nachbareinträge erschließen und im Feld Unsicher „Monat“ angeben. Festtage (Michaelis 29.9., Simonis et Judae 28.10., Heilige Drei Könige 6.1., Ostern/Pfingsten berechnen – gregorianischer Kalender) in Datum_ISO umrechnen und in Bemerkung „Datum aus Festtag“.

## Ausgabeformat (Pipe-getrennt, eine Zeile pro Taufe, UTF-8)
ID|Bild|KB_Seite|Datum_Quelle|Datum_ISO|Kind|Geschl|Vater_VN|Vater_NN|Vater_Ort_Hof|Mutter_VN|Mutter_NN|Pate1|Pate2|Pate3|Unsicher|Bemerkung|Ausschnitt
- Ausschnitt (18. Feld, PFLICHT): Lage des Eintrags im Bild, damit man ihn später zur Kontrolle ausschneiden kann: „x0 y0 x1 y1“ als Anteile des GANZEN Bildes (0–1, zwei Nachkommastellen), z. B. „0.03 0.41 0.50 0.58“. Aus den Koordinaten deines Ausschnitts umrechnen (Zeilenposition im Ausschnitt anteilig). Bei Tabellen über beide Seiten x 0.00–1.00 und nur den y-Bereich der Zeile. Lieber etwas großzügig (±0.02).
- ID = HOR_KB003-<Bild dreistellig>-<laufende Nr. zweistellig im Bild>, z. B. HOR_KB003-011-01
- Geschl m/w (Sohn/filius = m, Dochter/filia = w)
- Paten: „Vorname Nachname [zu Ort]“; mehr als 3 Paten → weitere in Bemerkung
- Unsicher: kommagetrennt, z. B. „Vater_NN, Pate2, Monat“
Beispielzeilen (aus den Bildern 3–10, schon erfasst):
T1653-02|5|7|Anno 1653 den 14 Aprilis|1653-04-14|Laurentius|m|Albert|Heidtfeldt||||Theodorus Middeldorp|Elisabeth Schluters|||Pate Pastor Horneburgensis
T1656-05|8|12|Anno 1656 den 26 Martij|1656-03-26|Margaretha|w|Caspar|Schulte||||Margaretha Schulte|Johan Plumbe zu Klep?||Pate2|
T1652-01|4|5|Anno 1652 auf der heiligen drey Koenigen tag|1652-01-06|Catharina|w|||||Elisabeth|Richters?|Amandt Deyte? zu Meckinghoven|Anna Brandts||Mutter_NN, Pate1|nur Mutter genannt; Datum aus Festtag

## Namenshilfe
1) Alphabetisches Register (20. Jh., Täuflinge = Familienname des Kindes/Vaters, mit Bleistift-Seitenzahl). Es ist in den Scans unvollständig (nur A bis Hilberg), für KB003 siehe register_KB003.txt in diesem Ordner (Register KB003_RT, Seitenzahlen beziehen sich auf KB003). Wenn deine Lesung eines Vater-Nachnamens auf einer Seite zu einem Registereintrag mit derselben Seitenzahl passt, nimm die Registerform und schreibe in Bemerkung „Nachname lt. Register R001_RT“.
2) Häufige Familiennamen im Vorgängerbuch 1690–1712: Fleitman, Bencke, Woestkamp, Planckerman, Borneman, Hamphoff, Horst, Hemmerde, auff der Becke, Dinklage, Wetterkamp, Asbeck, Wulff, Schencke, Schneider, Aleman, Schulte, Gysenberg, Stemkuhl/Steinkuhl, Kremers, Overbeck, Plass, Berse, Schlüter, Füsting, Kosters, Heidtfeldt, Padberg, Hilberg, Bauman, im Hove, Roxel, Ellinghaus(en), Moller, Kolcken, Cüster, Cruse, Huberting, Sondag, Sibben, Rudtman, Schimmel, Panhoff, Horsters, Bitter, Fischer, Welpers, Hömeling, Edelkirchen, Bredenbag, Thole, Brot, Hüls. Weitere aus 1642–1712: Heidtfeldt, Klauerkamp, Westkamp, Schmidt, Schulte (zu Meckinghoven), Schlüter/Schluter, Fabritius (kurfürstl. Kellner zur Horneburg), Rive (Wilhelmus Bartholdus Rive), Middeldorp (Theodorus, Pastor), Otto, Deichman, Hemmerde, Hugo, Holtbrinck, Stuckele?, Sontag(s), Linde (zu Meckinghoven), Hoffzumberge, Debbe, Mollers, Overbeck, Wulff, Wißman(s), Liphaus, Dinklage, Brauckman, Bitter, Berse, Groe, Becker, Buerhaus, Cruse, Plumbe, im Hove, Jochims, Stockbrock, Sterneman, Rhaidt, Winckelman, Brockman, Hollrath?.
Orte/Höfe der Gegend: Horneburg, Meckinghoven, Henrichenburg, Suderwich, Datteln, Recklinghausen, Waltrop, Ahsen, Flaesheim, Oer, Buer, Loburg, Berge, Klep?, Becklem?.

## Ergebnis
Schreibe deine Taufen nach horneburg/agenten/KB003_<von>-<bis>.txt (erste Zeile ein Kommentar „# Bilder von–bis“), sonstige Einträge nach horneburg/agenten/KB003_<von>-<bis>_sonstiges.txt. Schreibe nach jedem Bild (anhängen), damit bei Abbruch nichts verloren geht.
Antwort am Ende (kurz): Anzahl Taufen je Bild, Zeitraum, Besonderheiten (Sprachwechsel, Schreiberwechsel, Lücken, leere Seiten, Nicht-Tauf-Einträge), und die 10 wichtigsten unsicheren Stellen.

## Hinweise speziell KB003
- Latein: „Die X baptizatus/a est N. filius/filia legitimus/a <Vater> et <Mutter> conjugum, patrini/levantes <A> et <B>“. Mutter erfassen, wenn genannt (Mutter_VN/Mutter_NN; „dicta/genannt“ in Bemerkung).
- Oft steht das Jahr nur als Überschrift („1751“, „Novus Annus“) – Datum aus Überschrift + Eintrag bilden.
- Wasserschäden/Flecken auf den ersten Bildern: Unleserliches als „?“; nicht raten.
- Achte auf Konsistenz bei wiederkehrenden Namen innerhalb deiner Bilder.
- Häufige Familien 1750–1778: Bencke, Fleitman, Woestkamp, Plankerman, Spörckel, Lugge, Behler, Berse, Schulte (zu Meckinghoven), Wulff, Hemerde, Averbeck, Steinkuhle, Rombeck, Wilman, Kremer, Sterneman, Beisinghoff, Kipe, Krämer (Pastor), Ketteler (Pastor ab 1777).
- Datum steht oft als „18 Junij baptizata …“ unter einer Jahresüberschrift; Jahr aus Überschrift übernehmen.
- Das Register KB003_RT deckt nur ca. 1779–1791 (KB003-Seiten 1–23) ab.
- Laut Register enthält das Buch später auch Taufen der Pfarrei Datteln zu Horneburg (1835–1846), eine Trauung 1838, Circulare und Verordnungen. Taufen anderer Pfarreien trotzdem erfassen, aber in Bemerkung kennzeichnen (z. B. „Taufe Pfarrei Datteln“); Trauungen/Circulare/Verordnungen nur in „sonstiges“.
