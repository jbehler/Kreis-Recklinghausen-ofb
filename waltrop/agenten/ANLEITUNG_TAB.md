# Anleitung: Tabellarische Taufbücher Waltrop St. Peter (Entwurf, noch nicht begonnen)

Quelle: kath. Pfarrei St. Peter, Waltrop (Vest Recklinghausen), Matricula (Bistumsarchiv Münster, Bilder CC BY-NC-ND – nicht ins Repository).
Bücherliste: waltrop/buecher.csv. Bildlisten: waltrop/scans/<SIG>/index.csv (alle Bücher, ohne Bilder).
Scans laden: `PFARREI=waltrop-st-peter python3 horneburg/matricula_dl.py KB022_1 waltrop/scans`
Dateiname: waltrop/scans/<SIG>/<SIG>_<NNN>_<Label>.jpg (NNN = Bildnummer = ?pg=NNN im Matricula-Link).

Grundlage ist die Datteln-Anleitung (datteln/agenten/ANLEITUNG_TAB.md): Ausschnitte, „nie raten“, Fragezeichen, sonstiges-Datei, Schreiben nach jedem Bild und fortschritt.txt gelten genauso. Hier nur die Abweichungen.

## KB022_1 Taufen 1855–1874 (Matricula: „Mischbuch“)
Durchsicht (Bild 1, 20, 40, 60, 80, 100, 120, 140, 148 sowie index.csv):
- **Teile / Bildbereiche (148 Bilder):**
  - Bild 1 (`T_000`): Innendeckel / Archivzettel (Diözesanarchivar 4.11.71): „Dieses Kirchenbuch nr. 22 von 282 + 4 Seiten enthält Taufen 1855–1874, Trauungen 1881–1883 in Rhade“. Die 4 Seiten Trauungen liegen bei Matricula separat als `KB022_2`, das Taufregister separat als `KB022_1_RT`.
  - Bilder 2–148 (`T_001`–`T_281`, Seiten 1–282): **ausschließlich Taufen 1855–1874**, keine Heiraten, Sterbefälle oder Register im Buch `KB022_1`. Enthält 6 Einschub-/Zusatzbilder (`T_011a` Bild 8, `T_025a` Bild 16, `T_039a` Bild 24, `T_039b` Bild 25, `T_053a` Bild 33, `T_069a` Bild 42).
  - Bild 148 (S. 281–282): endet mit 1874 Nr. 82 (3. Okt. 1874) und Abschlussvermerk Pfarrer Lorenz vom 8. Okt. 1874 zur Einführung der Zivilstandsregister.
- **Spaltenköpfe** (Vordruck „Geborne und Getaufte im Jahre …“ über beide Seiten, ca. 15 Zeilen je Doppelseite, Seitenzahl oben links):
  - links: `Nro` | `Tauf-Name des Kindes.` | `Tag und Stunde der Geburt in Buchstaben und Ziffern.` | `Ob es ehelich oder unehelich.` | `Vor- und Zunamen des Vaters auch Stand desselben.`
  - rechts: `Vor- und Zunamen der Mutter.` | `Wohnort der Eltern.` | `Tag der Taufe und Name des Pfarrers, der es getauft.` | `Namen der Taufpathen.`
- Laufende Nummer je Jahr. Nottaufen/Totgeburten ohne Namen (sinngemäß „ein nach der Nottaufe gestorbenes Knäbchen/Mädchen“, „ein todtgebornes Mädchen“, ohne Taufdatum, Schrägstrich) → sonstiges mit „Nr. x/Jahr“, für die Lückenprüfung mitzählen.
- Randvermerke unter dem Taufnamen (Sterbevermerke wie „+ 9.10.32“, Heiratsvermerke wie „Getr. …“, Legitimationsvermerke) → vollständig in Bemerkung.
- **Taufende (Lesung Gemini, ungeprüft):** `Lorenz Pfarrer` / `Pfarrer Lorenz`, `Genderich Capellan` / `Caplan`, `Drecker vicar. B.M.V.` / `vic. B.M.V.` / `Vicar Drecker`, `Dorfmüller cooperator` (ab ca. 1868), `Caplan Koch` (1868).
- **Wohnorte (Lesung Gemini, ungeprüft):** `Waltrop`, `bey Waltrop`, `Oberwiese`, `Leveringhausen`, `Holthausen`, `Brockenscheid`, `Elmenhorst`, `Lippe` (teils mit Zusätzen wie `Brambauer` oder Kirchspiel-/Ortszusätzen; stets quellengetreu erfassen).

## Ausgabeformat
Wie Datteln (Pipe-getrennt, 18 Felder):
ID|Bild|KB_Seite|Datum_Quelle|Datum_ISO|Kind|Geschl|Vater_VN|Vater_NN|Vater_Ort_Hof|Mutter_VN|Mutter_NN|Pate1|Pate2|Pate3|Unsicher|Bemerkung|Ausschnitt
- ID = WAL_<SIG>-<Bild dreistellig>-<laufende Nr. zweistellig im Bild>, z. B. WAL_KB022_1-062-11 (Ortskürzel WAL_, festgelegt von Jörg 12/2026; Datteln DAT_, Horneburg HOR_).
- Datei: waltrop/agenten/<SIG>_<von>-<bis>.txt und …_sonstiges.txt; nach jedem Bild „<SIG> <Bild> fertig“ an waltrop/agenten/fortschritt.txt anhängen.

## Schon bekannte Einträge
waltrop/bekannte_eintraege.csv: Einträge, die aus Horneburg schon zitiert werden. Bei der Erfassung gegenprüfen und danach die Zitate in Horneburg auf die neue ID umstellen.
