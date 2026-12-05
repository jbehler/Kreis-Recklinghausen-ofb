#!/usr/bin/env python3
"""Schreibt die mit Jörg besprochenen Entscheidungen (Nov. 2026) samt Begründung nach verknuepfungen_manuell.csv.
Begründungstexte: [[ID]] = Quellenverweis (wird von begruendung.py zu <ref> mit Digitalisat-Link)."""
import csv, os
D = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(D, "verknuepfungen_manuell.csv")
FELDER = ["Entscheidung", "Typ", "Quelle", "Ziel", "Grund", "Person", "Begruendung"]

B_SCHULTE = ("Es gibt in Horneburg zwei Männer mit dem vollen Namen Bernhard Wilhelm Heinrich Schulte, beide Leineweber. "
 "Der 1790 getaufte Sohn von Bernhard Schulte und Christina Schencke [[HOR_KB003-015-08]] heiratete am 22.11.1814 Anna Maria Catharina Spieckerbaum; "
 "dort werden genau diese Eltern genannt [[HOR_KB004-017-05]]. Im Alltag hieß er Henrich: Als 'Henrich Schulte' und 'Anna Maria Spickerbohm' "
 "ließen die Eheleute 1822–1832 fünf Kinder taufen [[HOR_KB003-045-09]] [[HOR_KB003-048-07]] [[HOR_KB003-052-01]] [[HOR_KB003-055-11]] [[HOR_KB003-058-08]]; "
 "beim Tod des Sohnes Franz Henrich 1841 heißt der Vater 'Henrich Schulte, Leineweber' [[HOR_KB006_3-013-05]], beim Tod der Ehefrau 1846 ebenso [[HOR_KB006_3-019-02]]. "
 "Der zweite Bernhard Wilhelm Heinrich Schulte heiratete am 20.1.1818 Anna Maria Buestedde; er wird dort ausdrücklich 'Jüngling' (unverheiratet) genannt, "
 "sein Vater war bereits verstorben und die Mutter hatte wieder geheiratet [[HOR_KB004-020-01]] – beides passt nicht zum Mann von 1814, dessen Ehefrau bis 1846 lebte. "
 "Dieses Paar ließ als 'Wilhelm Schulte' und 'Maria Buerstedde' 1821–1835 sechs Kinder taufen [[HOR_KB003-045-05]] [[HOR_KB003-047-08]] [[HOR_KB003-051-02]] [[HOR_KB003-055-03]] [[HOR_KB006_1-003-03]] [[HOR_KB006_1-005-09]]. "
 "Die Taufe des Bräutigams von 1818 (um 1790) ist in Horneburg nicht verzeichnet.")

B_PLANCK = ("Johann Bernhard Planckerman heiratete am 11.11.1788 Anna Maria Möller; als Eltern werden Joseph Planckerman und Mechtild Muesfeldt genannt [[HOR_KB004-010-01]]. "
 "Getauft wurde er am 1.7.1761 als Joannes Franciscus Bernardus, Sohn von Joannes Adolphus Planckerman und Anna Mechtildis Muesfeld [[HOR_KB002_1-038-04]]. "
 "Das Paar ließ 1789–1805 Kinder taufen [[HOR_KB003-014-18]] [[HOR_KB003-020-03]] [[HOR_KB003-021-07]] [[HOR_KB003-024-05]] [[HOR_KB003-026-16]]. "
 "Anna Maria Plankerman starb am 11.10.1807 [[HOR_KB005-013-13]]. Am 10.1.1809 heiratete Johann Bernhard Planckerman, Sohn von Johann Adolph Planckerman und Anna Mechtild Musfeld, "
 "erneut, und zwar Anna Margaretha Schulte aus Herne [[HOR_KB004-015-14]]; aus dieser Ehe stammen Kinder von 1809 und 1811 [[HOR_KB003-029-12]] [[HOR_KB003-033-07]], "
 "Anna Margaretha starb 1812 als 'Ehefrau des Bernard Plankermann' [[HOR_KB005-014-19]]. Bei der Heirat seiner Tochter Maria Mathilde Josepha 1815 wird er "
 "als Bernhard Planckermann mit der verstorbenen Ehefrau Anna Maria Möller genannt [[HOR_KB004-017-09]]. Beide Heiraten betreffen also denselben Mann (Wiederheirat nach dem Tod der ersten Frau).")

B_MOELLER = ("Anna Maria Agnes Möller, Tochter von Heinrich Möller und Maria Clara Ellinghaus, heiratete am 18.11.1788 Johann Melchior Halstrick [[HOR_KB004-010-02]] "
 "und am 3.6.1794 Johann Wilhelm Joseph Schulte zu Meckinghoven [[HOR_KB004-011-08]] – beide Male mit denselben Eltern. Johann Melchior Halstrick starb am 2.2.1793 [[HOR_KB005-009-05]], "
 "es handelt sich also um eine Wiederheirat derselben Frau. Von den Töchtern des Paares Möller/Ellinghaus (Taufen 1761, 1763, 1766 [[HOR_KB002_1-037-10]] [[HOR_KB002_1-040-02]] [[HOR_KB002_1-042-01]]) "
 "trägt nur die am 29.4.1766 getaufte Joanna Maria Agnes den Namen Agnes; die Mutter Clara starb 1767 [[HOR_KB002_3-026-10]], weitere Kinder gibt es nicht.")

B_BEISING = ("Joseph Beisinghof, Sohn von Vincent Beisinghof und Anna Catharina Grölken, heiratete am 26.1.1795 Maria Bernardina Sternemann [[HOR_KB004-011-09]] und am 21.2.1806 "
 "Elisabeth Jäger [[HOR_KB004-015-07]] – beide Male mit denselben Eltern. Die Kinder aus erster Ehe wurden 1795–1804 getauft [[HOR_KB003-020-02]] [[HOR_KB003-021-01]] [[HOR_KB003-022-13]] [[HOR_KB003-024-13]] [[HOR_KB003-025-14]], "
 "die aus zweiter Ehe ab 1807 [[HOR_KB003-028-05]] [[HOR_KB003-029-11]]; die Ehen überschneiden sich nicht. Am 23.9.1805 starb Bernardina Beisinghof [[HOR_KB005-011-28]] "
 "(die gleichnamige Tochter von 1797 lebte bis 1829, also wohl die Ehefrau); die zweite Heirat folgte fünf Monate später mit Dispens. Joseph starb 1812 als 'Ehemann der Elisabetha Jäger' [[HOR_KB005-015-06]]. "
 "Es handelt sich daher um denselben Mann. Von den Söhnen des Paares Beisinghof/Grölken mit dem Namen Joseph starb Joannes Henricus Josephus (getauft 1767 [[HOR_KB002_1-043-03]]) "
 "bereits 1770 als Kind [[HOR_KB002_3-027-14]]; der Bräutigam ist daher sehr wahrscheinlich Josephus Antonius Maria, getauft 19.9.1771 [[HOR_KB002_1-047-03]] "
 "(weniger wahrscheinlich: Franciscus Hermannus Josephus, getauft 1763 [[HOR_KB002_1-039-09]]).")

B_BERNARDINA = ("Maria Bernardina Wilhelmina Beisinghof wurde am 11.3.1797 getauft, Tochter von Joseph Beisinghof und Bernardina Sternemann [[HOR_KB003-021-01]]. "
 "Sie heiratete am 18.9.1823 mit 26 Jahren Johann Bäcker aus Castrop; als Vater wird Joseph Beisinghoff genannt [[HOR_KB004-022-06]]. Johann Bäcker starb am 5.6.1825 [[HOR_KB005-028-10]]. "
 "Am 19.9.1827 heiratete sie als Witwe mit 27 Jahren Franz Berfort [[HOR_KB004-024-03]]; sie starb am 13.12.1829 als 'Bernadina Beisinghoff genannt Berforth', 29 Jahre [[HOR_KB005-031-05]]. "
 "Die Halbschwester Bernardina Amalia (getauft 1809 aus der zweiten Ehe des Vaters mit Elisabeth Jäger [[HOR_KB003-029-11]]) wäre 1823 erst 14 Jahre alt gewesen und kommt daher nicht in Frage.")

B_HEMERDE = ("Maria Sibilla Hemerde heiratete am 23.7.1766 Joseph Werner Spörckel [[HOR_KB002_2-022-06]]. Am 28.11.1796 heiratete sie als 'Witwe Spörckel' Johann Hauve; "
 "dort werden ihre Eltern Nicolaus Hemerde und Anna Catharina Wiesman genannt [[HOR_KB004-012-05]]. Das entspricht der Taufe von Maria Sybilla am 24.2.1747, "
 "Tochter von Joannes Nicolaus Hemerde und Anna Catharina Wißman [[HOR_KB002_1-023-04]]. Beide Heiraten betreffen dieselbe Frau.")

B_SCHULTE1816 = ("Franz Adolph Joseph Schulte, Schuster zu Horneburg, Witwer, 41 Jahre alt, Sohn des verstorbenen Johann Adolph Schulte, heiratete am 26.11.1816 "
 "Anna Angela Elisabeth Winckelmann [[HOR_KB004-018-03]]. Das Alter passt zur Taufe von Franciscus Josephus am 16.10.1775 (Monat nach Lesung von Jörg 12/2026), Sohn von Joannes (Adolph) Schulte und Isabella Hemer… [[HOR_KB002_1-051-06]]. "
 "Der ebenfalls in Frage kommende Bruder Adolphus Josephus (getauft 1768 [[HOR_KB002_1-044-04]]) wäre 48 Jahre alt gewesen; er heiratete 1808 Gertrud Bröss [[HOR_KB004-015-13]].")

B_HENRICH1850 = ("Henrich Schulte, Leinweber, 28 Jahre, Sohn des Leinwebers Henrich Schulte, heiratete am 12.11.1850 Friderica Sibilla Böhmer [[HOR_KB006_2-010-02]]. "
 "Das passt zur Taufe von Henrich Wilhelm am 8.4.1822, Sohn von Henrich Schulte und Anna Maria Spickerbohm [[HOR_KB003-045-09]]; "
 "der Vater ist der Leineweber Bernhard Wilhelm Heinrich ('Henrich') Schulte, verheiratet seit 1814 mit Anna Maria Catharina Spieckerbaum [[HOR_KB004-017-05]].")

B_BENKE = ("Joseph Benke, Gastwirt, heiratete am 28.10.1862 im Alter von 55 Jahren, 8 Monaten und 16 Tagen Maria Elisabeth Mersmann genannt Mangels; sein Vater Joseph Benke, Gastwirt, war verstorben [[HOR_KB006_2-016-05]]. "
 "Das passt zur Taufe von Joannes Hermannus Josephus am 12.1.1807, Sohn von Joseph Benke und Magdalena Matena [[HOR_KB003-027-12]]. "
 "Es ist seine zweite Ehe: 1838 hatte er Agnes Möller geheiratet [[HOR_KB006_2-005-03]], die 1854 als 'Ehefrau des Gastwirths Joseph Benke' starb [[HOR_KB006_3-027-04]].")

B_BERGFORT = ("Laut Standesamt Waltrop heiratete am 12.7.1886 der Ackerer 'Heinrich' Bergfort, geboren am 1.9.1857 in Horneburg, Sohn des verstorbenen Holzschuhmachers Franz Bergfort genannt Küper "
 "und der Anna Maria Burstedde [[STA_H_1886-010]]; die kirchliche Trauung am Tag darauf nennt den Bräutigam Friedrich Bergfort genannt Küper [[HOR_KB008_1-009-01]]. "
 "Getauft wurde am 3.9.1857 Friedrich, Sohn von Franz Küper genannt Bergfort und Anna Maria Burstedde [[HOR_KB006_1-037-05]] – Eltern und Geburtsdatum passen; "
 "der Vorname 'Heinrich' im Standesamtsregister ist vermutlich ein Lese- oder Schreibfehler.")

B_KOERVER = ("Anna Maria Catharina Körver, Tochter von Johann Theodor Körver und Maria Sibilla Aleman, heiratete am 29.1.1793 Johann Gottfried Döhne [[HOR_KB004-011-03]]. "
 "Das Paar Körver/Aleman ließ zwei Töchter mit diesen Namen taufen: Anna Maria Catharina am 17.12.1747 [[HOR_KB002_1-024-04]], die am 25.9.1748 als Kind starb [[HOR_KB002_3-015-19]], "
 "und Maria Catharina am 1.10.1753 [[HOR_KB002_1-030-04]]. Die Braut ist daher die 1753 Getaufte. Sie starb am 20.5.1797 als 'Mar. Cath. Körver condicta Doene' [[HOR_KB005-009-34]].")

N = lambda q, g, p, b="": ("N", "Heirat->Taufe", q, "*", g, p, b)
J = lambda typ, q, z, g, p, b="": ("J", typ, q, z, g, p, b)
NEU = [
    J("Taufe->Heirat", "HOR_KB003-045-09", "HOR_KB004-017-05", "Mutter 'A. Maria Spickerbohm' = Anna Maria Catharina Spieckerbaum", "Bernhard Wilhelm Heinrich (Henrich) Schulte 1790", B_SCHULTE),
    N("HOR_KB004-020-01:B", "Bräutigam 1818 ist nicht der 1790 getaufte", "Bernhard Wilhelm Heinrich (Wilhelm) Schulte ⚭ 1818 Buestedde", B_SCHULTE),
    J("Tod->Person", "HOR_KB005-009-34", "H:HOR_KB004-011-03:F", "Mar. Cath. Körver condicta Doene = Braut 1793", "Maria Catharina Körver 1753", B_KOERVER),
    J("Tod->Person", "HOR_KB002_3-015-19", "T:HOR_KB002_1-024-04:K", "Kindstod 1748 = Taufe 1747", "Anna Maria Catharina Körver 1747", B_KOERVER),
    J("Heirat->Taufe", "HOR_KB004-011-03:F", "HOR_KB002_1-030-04", "ältere Schwester 1748 gestorben", "Maria Catharina Körver 1753", B_KOERVER),
    J("Heirat->Taufe", "HOR_KB002_2-022-06:F", "HOR_KB002_1-023-04", "1796 als Witwe Spörckel mit Eltern Hemerde/Wiesman", "Maria Sibilla Hemerde 1747", B_HEMERDE),
    J("Heirat->Taufe", "HOR_KB004-010-01:B", "HOR_KB002_1-038-04", "Wiederheirat 1809 nach Tod der Frau 1807, gleiche Eltern", "Johann Bernhard Planckerman 1761", B_PLANCK),
    J("Heirat->Taufe", "HOR_KB004-011-08:F", "HOR_KB002_1-042-01", "Wiederheirat nach Tod Halstrick 1793; einzige Tochter Agnes", "Anna Maria Agnes Möller 1766", B_MOELLER),
    J("Heirat->Taufe", "HOR_KB004-011-09:B", "HOR_KB002_1-047-03", "Bruder Joannes Henricus Josephus 1770 gestorben", "Joseph Beisinghof 1771", B_BEISING),
    J("Heirat->Taufe", "HOR_KB004-015-07:B", "HOR_KB002_1-047-03", "Wiederheirat 1806 nach Tod der Frau 1805", "Joseph Beisinghof 1771", B_BEISING),
    J("Tod->Person", "HOR_KB002_3-027-14", "T:HOR_KB002_1-043-03:K", "infans 1770 = Taufe 1767", "Joannes Henricus Josephus Beisinghof 1767", B_BEISING),
    J("Heirat->Taufe", "HOR_KB004-018-03:B", "HOR_KB002_1-051-06", "Alter 41 passt nur zu 1775", "Franz Adolph Joseph Schulte 1775", B_SCHULTE1816),
    J("Heirat->Taufe", "HOR_KB004-022-06:F", "HOR_KB003-021-01", "Alter 26, Vater Joseph", "Maria Bernardina Wilhelmina Beisinghof 1797", B_BERNARDINA),
    J("Heirat->Taufe", "HOR_KB004-024-03:F", "HOR_KB003-021-01", "Witwe Bäcker, 27 J.; Halbschwester 1809 zu jung", "Maria Bernardina Wilhelmina Beisinghof 1797", B_BERNARDINA),
    J("Tod->Person", "HOR_KB005-031-05", "H:HOR_KB004-024-03:F", "Bernadina Beisinghoff gen. Berforth, 29 J.", "Maria Bernardina Wilhelmina Beisinghof 1797", B_BERNARDINA),
    J("Heirat->Taufe", "HOR_KB006_2-010-02:B", "HOR_KB003-045-09", "28 J., Vater Henrich Schulte Leinweber", "Henrich Wilhelm Schulte 1822", B_HENRICH1850),
    J("Heirat->Taufe", "HOR_KB006_2-016-05:B", "HOR_KB003-027-12", "Alter 55 J. 8 M. 16 T., Wiederheirat nach Tod Agnes Möller 1854", "Joseph Benke 1807", B_BENKE),
    J("STA-Heirat=Heirat", "STA_H_1886-010", "HOR_KB008_1-009-01", "gleiches Paar, Kirche 1 Tag nach Standesamt", "Friedrich Bergfort gt. Küper 1857", B_BERGFORT),
    J("Heirat->Taufe", "HOR_KB008_1-009-01:B", "HOR_KB006_1-037-05", "geb. 1.9.1857 = Taufe 3.9.1857", "Friedrich Bergfort gt. Küper 1857", B_BERGFORT),
    N("HOR_KB004-024-06:B", "Hermann Stöve, 49 J.: keine Taufe um 1780 in Horneburg", "Hermann Stöve ⚭ 1829"),
    N("HOR_KB006_2-003-07:F", "Elisabeth Schulte, 25 J., Vater Adolph Schulte Schuster: keine passende Taufe um 1810", "Elisabeth Schulte ⚭ 1835"),
    N("HOR_KB006_2-027-01:F", "geb. 25.4.1857, Vater in Meckinghoven (Pfarrei Datteln)", "Sibilla Sindern ⚭ 1876"),
    N("HOR_KB008_1-012-05:B", "geb. 15.4.1864, Geburtsdatum passt zu keiner Taufe", "Otto Heinrich Müller ⚭ 1891"),
    N("HOR_KB008_1-016-04:B", "geb. 12.1.1873, Vater in Klein-Erkenschwick", "Heinrich Havermann ⚭ 1898"),
    N("HOR_KB009_1-003-01:B", "23 J., Eltern in Rapen", "Franz Joseph Beckmann ⚭ 1904"),
    N("HOR_KB009_1-003-02:B", "Eltern in Raesfeld", "Heinrich Paus ⚭ 1904"),
    N("HOR_KB009_1-005-04:B", "Eltern Hermann und Sibilla Sinder: keine passende Taufe", "Wilhelm Sinder ⚭ 1905"),
    N("HOR_KB009_1-005-09:B", "akatholisch", "Wilhelm Stratmann ⚭ 1905"),
]
alt = list(csv.DictReader(open(F, encoding="utf-8-sig"), delimiter=";")) if os.path.exists(F) else []
schluessel = {(r[1], r[2], r[3]) for r in NEU}
zeilen = [r for r in alt if (r["Typ"], r["Quelle"], r["Ziel"]) not in schluessel]
zeilen += [dict(zip(FELDER, r)) for r in NEU]
with open(F, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, FELDER, delimiter=";", extrasaction="ignore"); w.writeheader(); w.writerows(zeilen)
print(len(zeilen), "Entscheidungen in", F)
