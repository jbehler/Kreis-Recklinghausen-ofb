# Heirat → Taufe: Musterfälle für Grundsatzentscheidungen

Stand 8.12.2026. Ausgangslage: 255 Heiraten (Braut oder Bräutigam) haben in `verknuepfung_vorschlaege.csv`
noch offene Taufvorschläge (354 Zeilen). Sie fallen in wenige Fallgruppen. Je Gruppe steht hier **ein Musterfall**;
Jörgs Entscheidung dazu (J/N und ggf. Bedingung) soll als Regel für alle Fälle der Gruppe gelten.

Die Zuordnung jedes offenen Falls zu seiner Gruppe steht in `heirat_taufe_gruppen.csv`
(Spalte `Musterfall`, mit Links zu Heirat und Taufe). Die Datei wird nicht von `ofb_link.py` gelesen;
sie ist nur Arbeitsliste. Erst nach Jörgs Antworten werden Regeln in `ofb_link.py` bzw. Entscheidungen
in `verknuepfungen_manuell.csv` übernommen.

| Musterfall | Gruppe | Fälle |
|---|---|---|
| M1 | einziger Kandidat, voller Name, Heirat ohne Eltern | 71 |
| M2 | einziger Kandidat, Heiratsname ist Teil des Taufnamens | 33 |
| M3 | einziger Kandidat, Heirat hat einen Vornamen, der in der Taufe fehlt | 5 |
| M4 | eine Taufe für zwei Heiraten, Tod des ersten Ehepartners belegt | 12 |
| M5 | eine Taufe für zwei oder drei Heiraten, kein Tod/Witwenstand belegt | 28 |
| M6 | eine Taufe für zwei Heiraten, Ehen laufen gleichzeitig | 6 |
| M7 | mehrere Kandidaten, nur einer mit vollem Namen (Heirat ohne Eltern) | 33 |
| M8 | mehrere gleichnamige Kandidaten, nichts unterscheidet sie | 26 |
| M9 | Heirat nennt andere Eltern / anderen Wohnort der Eltern | 16 |
| M10 | Vater-Vorname anders, Mutter stimmt (+ Geschwister-Ausschluss) | 2 |
| M11 | Tag und Monat der Geburt stimmen, Jahr weicht ab | 10 |
| M12 | Programmfehler: „Johann“ allein zählt als Vater-Übereinstimmung | 4 + versteckt |
| M13 | Geburtsdatum in der Heirat = Taufdatum (Taufe ohne Geburtsangabe) | 1 + versteckt |
| M14 | Kandidat ist schon an eine andere Ehe vergeben | 8 |

Abkürzung KB-Link: `…/horneburg-st-maria-magdalena/<Buch>/?pg=<Bild>` auf data.matricula-online.eu.

---

## M1 – Einziger Kandidat, voller Name, Heirat ohne Eltern (71 Fälle)

Vor allem KB001_2 und KB002_2 (1673–1777): Das Heiratsbuch nennt keine Eltern und kein Alter. Es gibt genau eine
Horneburger Taufe mit allen Vornamen und dem Familiennamen, Heiratsalter 15–51 (Median 26).
Bisher 60 Punkte, für „automatisch“ sind 70 nötig, deshalb Vorschlag.

**Beispiel (häufiger Name):** Elisabeth Bencke ⚭ 22.10.1701 Wilhelmus Brockman? [[HOR_KB001_2-015-06]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB001_2/?pg=15))
↔ Taufe Elisabeth 22.9.1680, Vater Vincentz Bencke [[HOR_KB001_1-036-08]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB001_1/?pg=36)), Alter 21.

**Beispiel (seltener Name):** Isabella Catharina Dincklage ⚭ 17.8.1754 Johann Wilhelm Beisinghoff [[HOR_KB002_2-017-01]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB002_2/?pg=17))
↔ Taufe 8.6.1730, Eltern Conradus Dincklage / Anna Christina Westermans [[HOR_KB002_1-009-03]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB002_1/?pg=9)), Alter 24.

Das Risiko: Die Person kann aus einer Nachbarpfarrei stammen und zufällig wie ein Horneburger Kind heißen.
Dafür spricht, dass die Trauung meist in der Pfarrei der Braut stattfand.

**Fragen an Jörg:**
- M1a: Gilt „einziger Kandidat mit vollem Namen, Heiratsalter plausibel“ als J? Wenn ja: Altersgrenzen?
  Vorschlag zur Prüfung: Frau 16–40, Mann 18–45 bei Erstehe. Dann blieben 5 Fälle (41–51 Jahre) einzeln zu prüfen.
- M1b: Gilt das auch, wenn die Heirat „entlassen nach …“ / Dimissoriale vermerkt (32 der 71 Fälle)?
  Die Person war dann Horneburger Pfarrkind, geheiratet wurde anderswo.
- M1c: Gilt das auch, wenn die Heirat ausdrücklich eine andere Pfarrei nennt (3 Fälle)? Beispiel:
  Anna Catharina Hamphoff, „parochiana Dattelensis“, ⚭ 11.11.1721 Melchior Beisinghoff [[HOR_KB002_2-005-04]]
  ([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB002_2/?pg=5))
  ↔ Taufe Anna Catharina 29.9.1701, Vater Gysbertus Hamphoff, in Horneburg [[HOR_KB001_1-048-13]]
  ([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB001_1/?pg=48)).

## M2 – Heiratsname ist Teil des Taufnamens (33 Fälle)

Der Rufname der Heirat steht im Taufnamen, aber nicht alle Taufnamen stehen in der Heirat. Bisher nur 40 Punkte.

**Beispiel:** Theodor Fleitman ⚭ 1800 [[HOR_KB004-014-02]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB004/?pg=14))
↔ Taufe Joannes Adolphus Theodorus 28.5.1771 [[HOR_KB002_1-046-08]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB002_1/?pg=46)), Alter 29.
Weitere Muster derselben Gruppe: Franciscus ↔ Franciscus Wilhelmus; Johann Christoph ↔ Joannes Christophorus Josephus;
Joseph ↔ Franciscus Josephus.

**Frage an Jörg (M2):** Wenn alle Vornamen der Heirat im Taufnamen vorkommen (Reihenfolge egal, Johann/Maria/Anna
dürfen fehlen) und es nur diesen einen Kandidaten gibt: wie M1 behandeln?

## M3 – Heirat hat einen Vornamen, der im Taufnamen fehlt (5 Fälle)

**Beispiel:** Angela Elisabetha Reincken ⚭ 28.10.1711 [[HOR_KB001_2-017-04]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB001_2/?pg=17))
↔ Taufe Angela Margareta 8.11.1682 [[HOR_KB001_1-037-11]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB001_1/?pg=37)).
Die anderen vier: Angela Margaretha ↔ Angela Elisabetha (Hamphoff 1713), Theodora Christina ↔ Joanna Theodora Agnes,
Joseph Werner ↔ Henricus Wernerus Josephus … (passt eigentlich), D. Joseph Heinrich ↔ Joannes Henricus Josephus Antonius (passt eigentlich).

**Frage an Jörg (M3):** Widerspricht ein zweiter Vorname (Elisabetha ≠ Margareta) → N? Und wenn nur die Reihenfolge
anders ist (Joseph Werner ↔ … Wernerus Josephus …) → wie M2?

## M4 – Eine Taufe, zwei Heiraten, Wiederheirat belegt (12 Fälle)

**Beispiel:** Joannes Hermannus Möller ⚭ 2.3.1699 Elisabeth Brathaus/Strathaus [[HOR_KB001_2-015-01]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB001_2/?pg=15));
die Frau stirbt 21.1.1709 [[HOR_KB001_3-016-19]]; Joannes Hermannus Möller ⚭ 13.5.1709 Mechtildis Heierhoff [[HOR_KB001_2-016-09]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB001_2/?pg=16)).
Einzige Taufe: Joann Hermann 6.3.1672, Vater Herman Mollers [[HOR_KB001_1-028-06]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB001_1/?pg=28)).
Ebenso: Padenberg 1756/1763, Reincken 1733/1740, Buse 1818/1843 (Witwer), Anna Catharina Woestkamp 1686/1698 („Witwe des Georg Padberg“).

**Frage an Jörg (M4):** Erste Ehe endet nachweislich (Tod im Sterbebuch oder „Witwe/Witwer“ in der zweiten Heirat),
beide Heiraten haben nur diesen Kandidaten → beide J?

## M5 – Eine Taufe, mehrere Heiraten, Wiederheirat nicht belegt (28 Fälle)

**Beispiel:** Melchior Beisinghoff heiratet laut Heiratsbuch dreimal: 29.11.1716 Elisabetha Jacobs [[HOR_KB002_2-003-02]],
11.11.1721 Anna Catharina Hamphoff [[HOR_KB002_2-005-04]], 28.11.1733 Susanna Woestkamp [[HOR_KB002_2-008-13]]
([Bild 3](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB002_2/?pg=3),
[Bild 5](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB002_2/?pg=5),
[Bild 8](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB002_2/?pg=8)).
Einzige Taufe: Melchior 12.12.1683, Vater Henricus Beisinghoff [[HOR_KB001_1-038-07]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB001_1/?pg=38)).
Kein Sterbeeintrag der ersten beiden Frauen, kein „Witwer“ vermerkt; Kinder der Ehen erst 1728 bzw. 1734.
Im Sterbebuch fehlen in dieser Zeit möglicherweise Einträge (nicht geprüft).

**Frage an Jörg (M5):** Ohne Beleg für das Ende der früheren Ehe:
(a) alle Heiraten derselben Taufe zuordnen (Wiederheirat angenommen),
(b) nur die erste Heirat zuordnen, die späteren offen lassen, oder
(c) alle offen lassen?

## M6 – Eine Taufe, zwei Heiraten, Ehen gleichzeitig (6 Fälle)

**Beispiel:** Joannes Theodorus Schlüter ⚭ 18.10.1700 Sibilla Margareta Schulte [[HOR_KB001_2-015-04]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB001_2/?pg=15)),
Kinder 1701–1717, Frau † 1740. Joes Theodorus Schluter ⚭ 14.1.1713 Catharina Elisabetha Wulff [[HOR_KB002_2-002-03]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB002_2/?pg=2)).
Einzige Taufe: Joannes Theodorus 17.7.1671, Vater Johann Schluter [[HOR_KB001_1-028-01]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB001_1/?pg=28)).
Es müssen zwei Männer sein; nur einer kann der Täufling von 1671 sein.

**Frage an Jörg (M6):** Bekommt die Ehe mit Kindern in Horneburg (hier 1700) die Taufe, die andere N?
Oder beide offen lassen?

## M7 – Mehrere Kandidaten, nur einer mit vollem Namen, Heirat ohne Eltern (33 Fälle)

Die Regel vom 14.11. („nur einer mit vollem Namen, andere nur Teilname = eindeutig“) greift bisher nur ab 70 Punkten,
also nur wenn die Heirat Eltern nennt. Ohne Eltern bleibt es bei 60 gegen 40.

**Beispiel (zwei Schwestern, Kreuzfall):** Maria Elisabeth Wulff ⚭ 1706 [[HOR_KB001_2-016-02]] und
Catharina Elisabetha Wulff ⚭ 14.1.1713 [[HOR_KB002_2-002-03]]; Taufen der Töchter von Wernerus Wulff:
Catharina Elisabetha 7.3.1681 [[HOR_KB001_1-036-11]] und Maria Elisabetha 8.8.1683 [[HOR_KB001_1-038-04]]
([Bild 36](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB001_1/?pg=36),
[Bild 38](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB001_1/?pg=38),
[Heirat 1706](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB001_2/?pg=16)).
Je Heirat passt eine Taufe voll, die andere nur über „Elisabeth“.

**Frage an Jörg (M7):** Regel vom 14.11. auch ohne Elternangabe anwenden (voller Name gegen Teilname, sonst wie M1)?

## M8 – Mehrere gleichnamige Kandidaten, nichts unterscheidet sie (26 Fälle)

**Beispiel:** Zwei Heiraten eines Joannes Schulte 1708 (17.4. mit Angelina Berse [[HOR_KB001_2-016-07]], 3.11. mit
Elisabetha Schencke [[HOR_KB001_2-016-08]],
[Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB001_2/?pg=16));
drei Taufen Joannes Schulte: 1662 (Vater Johann) [[HOR_KB001_1-017-03]], 1672 (Vater Jobst) [[HOR_KB001_1-028-08]],
1679 (Vater Peter) [[HOR_KB001_1-035-10]].
Ähnlich: Joannes Hemmerde 1686/1695, Anna Moller 1678 (drei Kandidaten), Hermann und Joseph Koppelkamp 1907/1918.
Auch Geschwister mit gleichem Rufnamen und genannten Eltern gehören hierher, z. B. Elisabeth Bencke ⚭ 1796, Eltern
Johann Wilhelm Bencke & Maria Elisabeth Spörckel [[HOR_KB004-012-03]]: Töchter Joanna Maria Elisabetha Wilhelmina 1772
und Maria Angela Elisabetha 1774, keine stirbt nachweislich vorher.

**Frage an Jörg (M8):** Diese Fälle als „nicht entscheidbar“ abschließen (N mit Ziel `*`, Begründung
„mehrere gleichnamige Taufen“), damit sie nicht mehr vorgeschlagen werden? Oder offen lassen für spätere Hinweise
(Paten der Kinder, Sterbealter)?

## M9 – Heirat nennt andere Eltern oder Eltern anderswo (16 Fälle)

**Beispiel:** Maria Bernardine Beckmann ⚭ 13.7.1886, geb. 17.3.1866, Vater Wilh. Beckmann, Ackerer in
Groß-Erkenschwick [[HOR_KB008_1-009-01]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB008_1/?pg=9))
↔ einziger Kandidat Bernardine 25.6.1854, Vater Joseph Beckmann, Horneburg [[HOR_KB006_1-031-07]].
Weitere: Hölken 1885 (Vater Theodor in Datteln), Bergmann 1894 (Vater in Rapen), Goos 1900 (Rapen),
Schlüter 1800, Beisinghoff 1787, Lucks? 1810 (Henrichenburg). Ebenfalls hierher: Witwen, die unter dem Namen des
verstorbenen Mannes gefunden wurden, z. B. Anna Maria Abenath geb. Stöve ⚭ 1903 [[HOR_KB008_1-020-07]] ↔ Taufe
Anna Abenath 1858 – richtig wäre eine Stöve-Taufe.

**Frage an Jörg (M9):** Anderer Vater-Vorname oder Eltern in einer anderen Pfarrei → N (Ziel `*`), wie schon bei
Beckmann 1904 („Eltern in Rapen“) entschieden? Ausnahme M10.

## M10 – Vater-Vorname anders, Mutter stimmt; Ausschluss unter Geschwistern (2 Fälle)

**Beispiel:** Gertrud Jäger ⚭ 2.2.1799, Eltern „Ignatius Jäger & Maria Elisabeth Nuldeyer?“ [[HOR_KB004-013-04]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB004/?pg=13)) und
Elisabeth Jäger ⚭ 21.2.1806, Eltern „Ignatius Bernhard Jäger & Maria Elisabeth Nuldeyer?“ [[HOR_KB004-015-07]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB004/?pg=15)).
Taufen: Anna Gertrudis Elisabetha 5.1.1770 [[HOR_KB002_1-045-01]] und Joanna Maria Elisabetha Wilhelmina 22.1.1773
[[HOR_KB002_1-048-02]], beide Vater Joannes Bernardus Jäger(s), Mutter Maria Elisabetha Stuhldreyer/Stuhldreher
([Bild 45](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB002_1/?pg=45),
[Bild 48](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB002_1/?pg=48)).
„Nuldeyer?“ ist vermutlich eine Fehllesung von Stuhldreyer (unsicher, Bild prüfen). Der Vater heißt 1806
„Ignatius Bernhard“, in den Taufen „Joannes Bernardus“ – gemeinsamer Name Bernhard.
Wenn Gertrud = 1770, bleibt für Elisabeth 1806 nur 1773.

**Fragen an Jörg:**
- M10a: Mutter (Vor- und Familienname) stimmt, Vater teilt einen Vornamen → J?
- M10b: Haben zwei Geschwister denselben Rufnamen und ist eins schon anderweitig zugeordnet (Heirat oder Kindstod),
  bekommt das andere die Heirat → J?

## M11 – Tag und Monat der Geburt stimmen, Jahr weicht ab (10 Fälle)

**Beispiel:** Hermann Elfert, Schmied, ⚭ 26.7.1892, KB: „geb. 16. Sept. 1849“ [[HOR_KB008_1-013-04]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB008_1/?pg=13)),
Standesamt (unsere Lesung): „geb. 16.9.1869“ [[STA_H_1892-021]];
Taufe Hermann 18.9.1849, geb. 16.9.1849, Vater Anton Elfert [[HOR_KB006_1-025-02]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB006_1/?pg=25)).
Ebenso: Lisette Elfert 1883 (STA 9.11.1851, Taufe 9.11.1854, KB-Alter 29 passt zu 1854), Melchior Hermann Wegmann
1891 (STA 27.11.1861?, Taufe 27.11.1864), Schwarzhoff 1885 (KB 16.7.1860, STA und Taufe 16.7.1861),
Bergforth 1899 (KB 18.1.1878?, STA und Taufe 1879), Joseph Behler 1901 (Alter ergibt 16.2.1877, geb. 15.2.1876).
Mehrere dieser Abweichungen sind vermutlich unsere Lesefehler (4↔6, 1↔4) im Standesamtsregister.

**Frage an Jörg (M11):** Tag und Monat gleich, Vater gleich, Jahr weicht um eine Ziffer oder ±1 ab → J
(und die abweichende Lesung am Bild nachprüfen)?

## M12 – Programmfehler: „Johann“ zählt als Vater-Übereinstimmung (keine Entscheidung nötig)

**Beispiel:** Elisabeth Lugge, 30 J., ⚭ 22.6.1824, Vater Johann Adolph Lugge [[HOR_KB004-023-01]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB004/?pg=23)).
Kandidaten: Angela Wilhelmina Elisabetha 31.1.1794, Vater Joannes Adolphus Lugge [[HOR_KB003-019-05]] und
Angela Elisab. 15.8.1794, Vater Joannes Christophorus Lugge [[HOR_KB003-019-11]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB003/?pg=19)).
Beide bekommen „Vater-Vorname genannt“, weil `text_hat_elternname` auch den ersten Namen „Johann“ vergleicht.
Richtig wäre nur Adolph → 1794-01-31. Dasselbe bei Winckelmann 1813 (Johann Ferdinand Joseph ↔ Joannes Ferdinandus Josephus
wird von einem Bruder mit „Joannes Henricus …“ überholt) und Elfert 1802/1812.

**Frage an Jörg (M12):** Darf ich den Vergleich so ändern, dass Johann/Joannes allein nicht als Vater-Übereinstimmung zählt?
(Gleiche Regel wie bei den Kindernamen.)

Weitere Programmfehler, gefunden bei der Durchsicht (Änderung nur mit Vorher/Nachher-Vergleich):
- Monatsabkürzungen („Sept.“, „Dec.“) und Namenskürzel in Elternangaben („Herm.“, „Wilh.“) werden nicht erkannt;
  Beispiel Friederich Bergforth gt. Küper 1896, Vater „Herm.“ → „Heirat nennt andere Eltern“ [[HOR_KB008_1-015-07]].
- Steht das Geburtsdatum im Kirchenbuch und im Standesamt verschieden, wird nur eines verwendet (siehe M11).

## M13 – Geburtsdatum in der Heirat = Taufdatum

**Beispiel:** Johanna Maria Catharina Bernardina Biesenbach, „geb. 27.05.1785“, ⚭ 1818 [[HOR_KB004-020-04]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB004/?pg=20)).
Kandidaten: Joanna Maria Catharina Bernardina, getauft 27.5.1785 [[HOR_KB003-009-14]]
([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB003/?pg=9)) und
Schwester Bernardina Maria Catharina 11.4.1783 [[HOR_KB003-008-07]]. Beide 70 Punkte, weil die Taufe kein
Geburtsdatum nennt und das Programm deshalb nicht vergleicht. Vater heißt in der Heirat „Georg“, in der Taufe
„(Joannes) Gregorius“.

**Frage an Jörg (M13):** Wenn die Taufe kein Geburtsdatum nennt: Taufdatum (bis 3 Tage vorher) als Geburtsdatum
werten → hier J für 1785?

## M14 – Kandidat ist schon an eine andere Ehe vergeben (8 Fälle)

**Beispiel:** Wilhelm Stöve, Aufgebot mit Bernadina Postkemper, Januar 1841 nach Henrichenburg entlassen
[[HOR_KB006_2-006-03]] ([Bild](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB006_2/?pg=6)).
Die einzige volle Taufe Wilhelm 16.4.1819, Vater Henrich Wilhelm Stöve [[HOR_KB003-042-07]], ist schon automatisch
mit Wilhelm Stöve, Ackersmann, 32 J., ⚭ 9.10.1851 Elisabeth Rüping verknüpft (Eltern genannt) [[HOR_KB006_2-010-05]].
Ob 1851 als Witwer vermerkt ist, steht nicht in unserer Erfassung.

**Frage an Jörg (M14):** Hat die andere Ehe einen sicheren Beleg (Eltern, Alter) und ist für die vorliegende keine
Wiederheirat belegt → N für die vorliegende? Oder wie M5 behandeln?

---

## Wie es weitergeht

1. Jörg beantwortet M1–M14 (J/N/Bedingung).
2. Regeln, die sich als Programmregel fassen lassen (M1, M2, M4, M7, M11–M13), werden in `ofb_link.py` umgesetzt,
   mit `PYTHONHASHSEED=0` Vorher/Nachher-Vergleich von `verknuepfungen_auto.csv` und `pruefe.py` (0 Unstimmigkeiten).
3. Regeln, die Einzelfälle schließen (M5, M6, M8, M9, M14), werden als Zeilen in `verknuepfungen_manuell.csv`
   mit Begründung und `[[ID]]`-Verweisen eingetragen.
4. Danach `heirat_taufe_gruppen.csv` neu erzeugen; übrig bleiben echte Einzelfälle für `vorschlag.py next`.
