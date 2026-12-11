# Anleitung: Taufbuch Datteln St. Amandus KB006 (1695–1712), lateinischer Fließtext

Quelle: kath. Pfarrei St. Amandus, Datteln (Vest Recklinghausen, Kurköln), Taufbuch KB006, Matricula (Bistumsarchiv Münster).
Scans: datteln/scans/KB006/KB006_<NNN>_<Label>.jpg (NNN = Bildnummer = ?pg=NNN im Matricula-Link), laden mit
    PFARREI=datteln-st-amandus python3 horneburg/matricula_dl.py KB006 datteln/scans
Bilder klein (1237 × 2016 px). Jedes Bild = Doppelseite eines schmalen Buches: linke Seite x 0.00–0.52, rechte Seite x 0.48–1.00.
Bild 1–2 Umschlag/leer, Bild 3 links leer, rechts Seite 1 (Beginn Januar 1695). Seitenzahl oben rechts in Tinte (KB_Seite).

Gilt zusammen mit `ANLEITUNG_TAB.md` (Ausgabeformat, fortschritt.txt, sonstiges) und lehnt sich an
`horneburg/agenten/ANLEITUNG_KB002_1.md` (Latein) an. Abweichungen:

## Ausschnitte
Je Seite 5 Bänder (y 0.03–0.24, 0.22–0.44, 0.42–0.64, 0.62–0.82, 0.80–1.00), Zielbreite 1100:
    python3 horneburg/tile.py <bild.jpg> datteln/tiles/<name>.jpg x0 y0 x1 y1 1100
Für einzelne Namen enger schneiden (Breite 1400).

## Eintragsform
„die 14 Febr. baptizata Anna Catharina parentibus Georgio et Gertrud Rüping, patrinis Diderich … et Anna Rüping“.
„Eodem“ = derselbe Tag wie der vorige Eintrag. Jahr steht oben auf der Seite bzw. „Anno 1695“.
Ein Wohnort/Hof fehlt meist; wenn genannt („ex …“, „in …“, „zu …“), in Vater_Ort_Hof bzw. bei der Mutter in Bemerkung.
Namen im Ablativ/Dativ in den Nominativ setzen (Georgio → Georgius, Gertrude → Gertrudis bzw. wie geschrieben „Gertrud“).
Die Familiennamen sind im Original oft später rot unterstrichen – das hilft beim Finden, ändert die Lesung nicht.
Uneheliche Kinder („illegitima“), Nottaufen, Konvertiten → wie üblich, Hinweis in Bemerkung.

## Ausgabe
datteln/agenten/KB006_<von>-<bis>.txt (+ _sonstiges.txt), Format wie ANLEITUNG_TAB.md, ID DAT_KB006-<Bild>-<Nr>.
Ausschnitt = Lage des Eintrags auf der Seite (x 0.00–0.52 links bzw. 0.48–1.00 rechts).
Bemerkung: kein „Nr. x/Jahr“ (Buch nicht nummeriert); bei Einträgen, die über den Seiten- oder Bildwechsel laufen, „Fortsetzung auf Bild NNN“.
Nach jedem Bild „KB006 <Bild> fertig“ in fortschritt.txt.

## Suchauftrag (Dez. 2026)
Gesucht wird die Taufe von **Bernardus Henricus Peler/Pelers/Beler/Behler** (⚭ Horneburg 24.4.1736 [[HOR_KB002_2-009-07]], Dimissoriale
des Bräutigams), auch Pähler/Böhler/Peeler, sowie Taufen mit Paten **im Hove / Meyer(sche) zu Meckinghoven**. Fundstellen zusätzlich in
`querverweise.csv` eintragen (Status „vorschlag“, Entscheidung Jörg). Dort kein Semikolon im Text (Trennzeichen), danach
`python3 pruefe_querverweise.py`. In den Transkriptionsdateien kein `|` im Feldtext.

## Abschrift AS001 (Dez. 2026)
AS001 ist eine maschinenschriftliche Abschrift der Datteln-Taufen 1643–1712 (KB006 = AS001 Bilder 155–214, je Eintrag Datum, Kind, E. = Eltern, P. = Paten, mit Seitenverweis auf das Original). Zum Gegenlesen unsicherer Stellen nutzen, aber nicht ungeprüft übernehmen (der Abschreiber hat sich auch verlesen). Abweichungen in der Bemerkung vermerken („Abschrift AS001 Bild NNN: …“). Bilder laden: Bildliste `datteln/scans/AS001/index.csv`, Texterkennung z. B. `tesseract <bild> <aus> -l deu --psm 6`.
