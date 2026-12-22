# Waltrop St. Peter, Sterbebuch KB028

- Je Paket fünf Bilder. Zu Beginn `python waltrop/status.py --naechstes KB028 5` ausführen und die Bilder mit `waltrop/bilder_laden.py` laden.
- Bei Tabellen vier überlappende Ausschnitte mit `horneburg/tile.py` erstellen. Die linke und rechte Hälfte mit denselben Höhenbereichen schneiden. Bei schwer lesbaren Wörtern das Original oder einen größeren Detailausschnitt prüfen. Auch den Tabellenfuß und die Ränder lesen. Scans und Ausschnitte bleiben lokal.
- Die Sterbefälle direkt in `waltrop/sterbefaelle_waltrop.csv` erfassen. Die Spalten entsprechen Horneburgs `sterbefaelle.csv`. Die ID `WAL_KB028-<Bild>-<Zeile>` zählt die Zeilen je Bild einschließlich namenloser Totgeburten. Die Nummer aus dem Register steht als `Nr. x/Jahr` am Anfang der Bemerkung.
- Namenlose Totgeburten sind normale Sterbefälle (Jörg 12/2026): VN leer oder Wortlaut, NN vom Vater, Alter „Todtgeboren“, in der Bemerkung „totgeboren“.
- Ebenso sind namenlose Kinder, die nach der Geburt oder Nottaufe starben, normale Sterbefälle: Alter nur, wenn das Buch eines nennt, keine Bemerkung „totgeboren“.
- Einband, Titelblatt und Jahresabschlüsse kommen in `waltrop/sterbefaelle_waltrop_sonstiges.csv`. Nummerierte Totgeburten zählen bei der Prüfung der Registernummern mit.
- Auf den ersten Registerbildern folgt auf den Todestag die Krankheit, dann die ärztliche Hilfe, dann Begräbnistag und Kirchhof. Angaben zu ärztlicher Hilfe kommen in die Bemerkung. Die drei Spalten waren auf Bildern 003–005 leer. Die kleinen Datumsangaben im Altersfeld werden quellengetreu in der Bemerkung festgehalten.
- Das Buch beginnt laut Titelblatt am 1. Oktober 1874. Der erste Eintrag ist Nr. 65/1874. Bild 004 endet mit Nr. 85/1874, Bild 005 beginnt bei Nr. 1/1875.
- Nach jedem Bild speichern und die Fertigmeldung in `fortschritt.txt` ergänzen. Vor dem Commit die Feldzahl, eindeutige IDs, Datumsformate, Bildlinks und die Nummernfolge je Jahrgang prüfen. Unsichere Wörter mit `?` und die zugehörigen Felder in `Unsicher` markieren.
