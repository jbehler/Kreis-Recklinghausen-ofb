# Anleitung: Tabellarische Taufbücher Waltrop St. Peter (Entwurf, noch nicht begonnen)

Quelle: kath. Pfarrei St. Peter, Waltrop (Vest Recklinghausen), Matricula (Bistumsarchiv Münster, Bilder CC BY-NC-ND – nicht ins Repository).
Bücherliste: waltrop/buecher.csv. Bildlisten: waltrop/scans/<SIG>/index.csv (alle Bücher, ohne Bilder).
Scans laden: `PFARREI=waltrop-st-peter python3 horneburg/matricula_dl.py KB022_1 waltrop/scans`
Dateiname: waltrop/scans/<SIG>/<SIG>_<NNN>_<Label>.jpg (NNN = Bildnummer = ?pg=NNN im Matricula-Link).

Grundlage ist die Datteln-Anleitung (datteln/agenten/ANLEITUNG_TAB.md): Ausschnitte, „nie raten“, Fragezeichen, sonstiges-Datei, Schreiben nach jedem Bild und fortschritt.txt gelten genauso. Hier nur die Abweichungen.

## KB022_1 Taufen 1855–1874 (Matricula: „Mischbuch“)
Bisher nur Bild 52 (1861), 62 (Aug./Sept. 1862) und 64 (Dez. 1862) angesehen:
- Vordruck „Geborne und Getaufte im Jahre …“ über beide Seiten, ca. 15 Zeilen je Doppelseite, Seitenzahl oben links (Bild 62 = S. 109, Bild 64 = S. 113).
- links: Nr. | Tauf-Name | Tag und Stunde der Geburt (Buchstaben und Ziffern) | ehelich/unehelich | Vor- und Zuname des Vaters, Stand darunter
- rechts: Mutter (Vor- und Zuname) | Wohnort der Eltern | Tag der Taufe und Name des Pfarrers | Taufpaten
- Laufende Nummer je Jahr (1862: Nr. 85–99 auf Bild 62). Nottaufen/Totgeburten ohne Namen (sinngemäß „ein nach der Nottaufe gestorbenes Mädchen“, ohne Taufdatum, Schrägstrich) → sonstiges mit „Nr. x/Jahr“, für die Lückenprüfung mitzählen.
- Sterbevermerke unter dem Taufnamen („+ 9.10.32“) → Bemerkung.
- Taufende 1861/62 (Lesung noch nicht geprüft): Genderich? Capellan, Lorenz Pfarrer, Drecker vic. B.M.V.
- Wohnorte (erste Lesung, ungeprüft): Waltrop, Lippe, Holthausen?, Brockenscheidt?, Oberwiese?, Leveringhausen?, Elmenhorst – vor Beginn an einigen Bildern prüfen.
- „Mischbuch“: vor Beginn das ganze Buch durchblättern (Übersicht der Teile, Heiraten/Sterbefälle darin?) und hier ergänzen.

## Ausgabeformat
Wie Datteln (Pipe-getrennt, 18 Felder):
ID|Bild|KB_Seite|Datum_Quelle|Datum_ISO|Kind|Geschl|Vater_VN|Vater_NN|Vater_Ort_Hof|Mutter_VN|Mutter_NN|Pate1|Pate2|Pate3|Unsicher|Bemerkung|Ausschnitt
- ID = WAL_<SIG>-<Bild dreistellig>-<laufende Nr. zweistellig im Bild>, z. B. WAL_KB022_1-062-11 (Ortskürzel WAL_, festgelegt von Jörg 12/2026; Datteln DAT_, Horneburg HOR_).
- Datei: waltrop/agenten/<SIG>_<von>-<bis>.txt und …_sonstiges.txt; nach jedem Bild „<SIG> <Bild> fertig“ an waltrop/agenten/fortschritt.txt anhängen.

## Schon bekannte Einträge
waltrop/bekannte_eintraege.csv: Einträge, die aus Horneburg schon zitiert werden. Bei der Erfassung gegenprüfen und danach die Zitate in Horneburg auf die neue ID umstellen.
