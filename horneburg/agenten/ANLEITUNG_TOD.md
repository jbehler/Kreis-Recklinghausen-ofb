# Anleitung: Sterbebücher Horneburg (kath. St. Maria Magdalena), Matricula

Scans: horneburg/scans/<SIG>/<SIG>_<NNN>_<Label>.jpg (NNN = Bildnummer = ?pg=NNN).
KB014 gehört zu Aldekerk und liegt separat in `aldekerk/`. Für Horneburg ausgeschlossen.

Bücher: KB001_3 (1650–1718, Mischbuch), KB002_3 (1712–1779, Latein), KB005 (1779–1832), KB006_3 (1833–1866, Tabelle), KB008_2 (1866–1903, Tabelle, Mischbuch), KB009_2 (1904–1933, Tabelle; gesperrte/abgedeckte Teile auslassen).

## Ausschnitte
    python3 horneburg/tile.py <bild.jpg> <ausgabe.jpg> x0 y0 x1 y1 1000
Erst Übersicht des ganzen Bildes ansehen (Format: Doppelseite oder Hochformat mit zwei Seiten, Seitengrenzen prüfen). Fließtext: je Seite 3–4 Bänder. Tabellen über die Doppelseite: GLEICHE y-Bänder links und rechts. Nach tiles/<deinname>/. NIE raten, Unsicheres mit ? markieren. Blasse Seiten ggf. mit Kontrastverstärkung (PIL ImageOps.autocontrast) ansehen.

## Ausgabeformat (Pipe-getrennt, eine Zeile pro Sterbefall, 18 Felder)
ID|Bild|KB_Seite|Datum_Quelle|Datum_Tod|Datum_Begraebnis|VN|NN|Geschl|Alter|Stand_Beruf_Ort|Eltern|Ehepartner|Todesursache|Sakramente|Unsicher|Bemerkung|Ausschnitt
- ID = HOR_<SIG>-<Bild dreistellig>-<lfd. Nr. zweistellig>
- Datum_Tod / Datum_Begraebnis als YYYY-MM-DD (Teildaten YYYY-MM oder YYYY); was nicht genannt ist leer lassen. Wenn nur ein Datum ohne Angabe ob Tod/Begräbnis („sepultus est“ = Begräbnis, „obiit/mortuus“ = Tod), richtig zuordnen.
- Alter wie angegeben („45 J.“, „3 Wochen“, „infans“, „proles“).
- Eltern bei Kindern („filius/filia des …“); Ehepartner bei Verheirateten/Verwitweten („uxor/vidua/viduus des …“, „Ehefrau des …“).
- Sakramente: z. B. „omnibus sacramentis munitus“, „nur letzte Ölung“, „ohne“.
- Unsicher: kommagetrennte Feldnamen.
- Ausschnitt (PFLICHT): Lage im ganzen Bild „x0 y0 x1 y1“ als Anteile, zwei Nachkommastellen; Tabellenzeile x 0.00–1.00.
- Totgeburten und Nottaufen mit Tod erfassen (VN leer, Bemerkung „totgeboren“).
- Namenshilfe: Bencke/Benke, Fleitman(n), Woestkamp, Plankerman, Spörckel, Lugge, Behler, Berse, Schulte (Meckinghoven, Hubbert, gen. Dirks/Wilms), Wulff, Hemerde, Averbeck, Steinkuhle, Rombeck, Wegmann, Elfert, Hasselberg, Seidenpfennig, Stehmann, Huxel, Sindern, Keus, Kiep(e), Stöve, Halstrick, Borneman, Schwarzhoff, Bröß, Stirman, Middeldorp, Fabritius, Heidtfeldt, Klauerkamp, Hoffzumberge, Debbe, Havermann, Predeck, Winkelmann, Döhne, Möller. Orte: Horneburg, Meckinghoven, Becklem, Erkenschwick, Rapen, Hagem, Datteln, Henrichenburg, Suderwich, Oer, Recklinghausen, Waltrop, Flaesheim, Ahsen.

## Ergebnis
Sterbefälle nach horneburg/agenten/S_<SIG>_<von>-<bis>.txt (erste Zeile „# …“), anderes (Taufen, Heiraten, Notizen) kurz nach …_sonstiges.txt. Nach jedem Bild anhängen. Existiert die Datei: anhängen, erfasste Bilder überspringen, zuletzt erfasstes Bild gegen Scan prüfen und Fehlendes ergänzen (keine Dubletten). Vor Abschluss prüfen, dass jede Zeile genau 18 Felder hat.
Antwort (kurz): Einträge je Bild, Zeitraum, Besonderheiten, 10 wichtigste unsichere Stellen.
