# Anleitung: Heiratsbücher Horneburg (kath. St. Maria Magdalena), Matricula

Scans: horneburg/scans/<SIG>/<SIG>_<NNN>_<Label>.jpg (NNN = Bildnummer = ?pg=NNN).
Bücher: KB001_2 (1650–1711, Latein/Deutsch, Mischbuch), KB002_2 (1712–1778, Latein), KB004 (1779–1832; enthält auch Gebete, Circulare – nur Heiraten erfassen), KB006_2 (1833–1876, Tabelle), KB008_1 (1877–1903, Tabelle), KB009_1 (1904–1922, Tabelle; Sperrfrist beachten – gesperrte/abgedeckte Teile auslassen).

## Ausschnitte
    python3 horneburg/tile.py <bild.jpg> <ausgabe.jpg> x0 y0 x1 y1 1000
Fließtext-Doppelseite: linke Seite x 0.02–0.52, rechte 0.48–0.98, je Seite 3 Bänder (y 0–0.36, 0.32–0.68, 0.64–1.0). Tabellen über die Doppelseite: GLEICHE y-Bänder links (x 0–0.52) und rechts (x 0.48–1.0), 4 Bänder. Erst Übersicht des ganzen Bildes ansehen, Seitengrenzen prüfen. Nach tiles/<deinname>/. NIE raten, Unsicheres mit ? markieren.

## Ausgabeformat (Pipe-getrennt, eine Zeile pro Heirat, 20 Felder)
ID|Bild|KB_Seite|Datum_Quelle|Datum_ISO|Br_VN|Br_NN|Br_Herkunft_Stand|Br_Eltern|Braut_VN|Braut_NN|Braut_Herkunft_Stand|Braut_Eltern|Zeuge1|Zeuge2|Zeuge3|Witwenstand|Unsicher|Bemerkung|Ausschnitt
- ID = HOR_<SIG>-<Bild dreistellig>-<lfd. Nr. zweistellig>, z. B. HOR_KB002_2-005-03
- Br = Bräutigam. Herkunft_Stand: Hof/Ort, Beruf, Alter, wenn genannt (z. B. „ex Meckinghoven; Leinweber; 28 J.“). Eltern: „Vater VN NN & Mutter VN NN“ wie genannt.
- Witwenstand: z. B. „Br Witwer der Anna X“ / „Braut Witwe des Y“.
- Datum_ISO = Trauungsdatum (YYYY-MM-DD; Teildaten YYYY-MM oder YYYY). Proklamationen (Aufgebote) und Dispens in Bemerkung. „dimissi/entlassen“ = Trauung anderswo: trotzdem erfassen, in Bemerkung „entlassen nach …“.
- Unsicher: kommagetrennte Feldnamen.
- Ausschnitt (PFLICHT): Lage des Eintrags im ganzen Bild als Anteile „x0 y0 x1 y1“ (zwei Nachkommastellen), Tabellenzeile x 0.00–1.00.
- Latein: „copulati sunt / matrimonio juncti … juvenis/viduus … et virgo/vidua … testes …“; Genitiv in Nominativ setzen.
- Namenshilfe (häufige Familien): Bencke/Benke, Fleitman, Woestkamp, Plankerman, Spörckel, Lugge, Behler, Berse, Schulte (zu Meckinghoven, Hubbert, gen. Dirks/Wilms), Wulff, Hemerde, Averbeck, Steinkuhle, Rombeck, Wegmann, Elfert, Hasselberg, Seidenpfennig, Stehmann, Huxel, Sindern, Keus, Kiep(e), Stöve, Halstrick, Borneman, Schwarzhoff, Bröß, Stirman, Middeldorp, Fabritius, Heidtfeldt, Klauerkamp, Hoffzumberge, Debbe. Orte: Horneburg, Meckinghoven, Becklem, Erkenschwick, Rapen, Hagem, Datteln, Henrichenburg, Suderwich, Oer, Recklinghausen, Waltrop, Flaesheim, Ahsen.

## Ergebnis
Heiraten nach horneburg/agenten/H_<SIG>_<von>-<bis>.txt (erste Zeile „# …“), Nicht-Heirats-Einträge (Taufen, Sterbefälle, Notizen, Circulare) kurz nach horneburg/agenten/H_<SIG>_<von>-<bis>_sonstiges.txt. Nach jedem Bild anhängen. Falls Datei existiert: anhängen, erfasste Bilder überspringen.
Antwort (kurz): Heiraten je Bild, Zeitraum, Besonderheiten, 10 wichtigste unsichere Stellen.
