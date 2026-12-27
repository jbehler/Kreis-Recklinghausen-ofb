# Standard: Entscheidungsseite für Vorschläge an Jörg

Gilt für alle Agenten (Claude, ChatGPT, Gemini …), sobald Jörg **mehrere Fälle** entscheiden soll: unsichere Lesungen, Gegenlesungen gegen eine zweite Quelle, Verknüpfungsvorschläge (Heirat→Taufe, Tod→Person, Person=Person …), Zuordnungslisten. Einzelne Rückfragen dürfen weiter im Chat gestellt werden (mit Bildausschnitt bzw. Link, AGENTS.md Grundregel 5).
Vorbild ist die Seite „P 7 Gegenlesung Horneburg“ (Paket 1, Dezember 2026), mit der Jörg 34 Felder in einem Durchgang entschieden hat.

## Grundsatz
- **Die CSV im Repository ist die Hauptquelle.** Die Seite ist nur die Oberfläche zum Entscheiden. Jeder Fall steht vorher als Zeile in einer Vorschlagsdatei mit Spalte `Entscheidung` (J/N/…) und `Begruendung_Joerg` bzw. `Begründung`. Die Antworten werden nach der Entscheidung dorthin zurückgeschrieben.
- **Eine Seite je Thema, fortlaufende Pakete.** Neue Pakete werden an dieselbe Seite angehängt; frühere Entscheidungen bleiben sichtbar und gespeichert.
- **Nichts wird ohne Jörgs Wahl übernommen.** Die Einschätzung des Modells steht als Hinweis daneben, sie ist kein Ergebnis.

## Was Jörg auf der Seite sieht
1. **Kopf** (bleibt beim Scrollen stehen): Titel, Paket(e) mit Quelle, Fortschrittsbalken „x von y Feldern entschieden“, Filter Alle / Offen / je Einschätzung (z. B. Abweichend, Unklar, Bestätigt).
2. **Hinweiskasten**: was die Knöpfe in diesem Thema bedeuten und was man über die Quellen wissen muss (z. B. „P 7 ist eine Abschrift von 1794, keine unabhängige Lesung“).
3. **Je Fall ein Abschnitt** mit der ID als Überschrift (bei Bedarf ein Untertitel in Klartext), darunter die **Bildausschnitte übereinander**, jeder mit farbiger Quellenangabe und **Link zum Original** (Matricula, DFG-Viewer). Das Original bzw. die Hauptquelle steht oben in Rot (Farbe `a`), die Vergleichsquelle darunter in Blau (`b`), eine dritte in Grün (`c`).
4. **Je strittigem Feld ein Kasten**:
   - Feldname und Einschätzung als Marke (`bestätigt`, `abweichend`, `unklar`, `nicht in …`; bei Verknüpfungen `eindeutig`, `vorschlag`, `konflikt`),
   - die Werte nebeneinander in den Farben der Quellen („bisher (Matricula)“ | „P 7“),
   - ein kurzer Hinweis des Modells mit Begründung,
   - Knöpfe für die Entscheidung, bei „Eigene Lesung“ ein Eingabefeld,
   - ein Kommentarfeld (optional).
5. **Allgemeine Anmerkungen** zum Paket, Knöpfe **„Ergebnis herunterladen“** (JSON-Datei) und **„Ergebnis kopieren“** (Text für den Chat).
6. **Fußzeile** mit den Lizenzen aller gezeigten Bilder.

Jede Wahl und jeder Kommentar wird sofort gespeichert: im Claude-Artefakt in dessen Datenbank, sonst im Browser (localStorage). Ein erneuter Klick auf den gewählten Knopf hebt die Wahl auf.

## Entscheidungswerte
| Wert | Standardtext (Lesungen) | bei Verknüpfungen | wird zu |
|---|---|---|---|
| `J` | Übernehmen | Ja, verknüpfen | `J` in der Vorschlags-CSV, Änderung in den Daten |
| `N` | Beibehalten | Nein | `N` in der Vorschlags-CSV, Daten bleiben |
| `E` | Eigene Lesung (mit Eingabe) | Anders (mit Angabe, z. B. andere ID) | Jörgs Text gilt, in der CSV `eigene Lesung` bzw. die Angabe |

Andere Knöpfe sind möglich (`optionen` in daten.json oder je Feld), z. B. `S` „Später/offen lassen“. Was jeder Knopf bewirkt, steht im Hinweiskasten.

## Pakete
- Bewährt (P 7 Paket 1): ein Paket = ein zusammenhängender Quellenabschnitt mit etwa 15–20 Fällen bzw. 30–40 Feldern. Größere Pakete nur nach Absprache mit Jörg.
- In ein Paket kommen nur Felder, die wirklich zu entscheiden sind. Was die Vergleichsquelle eindeutig bestätigt, steht trotzdem drin (Einschätzung `bestätigt`), weil Jörg auch das ? entfernen muss.
- Fallen beim Vorbereiten weitere verdächtige Stellen auf (z. B. gleiche Fehllesung in anderen Einträgen), nicht stillschweigend ändern, sondern Jörg fragen, ob sie ins nächste Paket kommen.

## Dateien in diesem Ordner
```
entscheidungsseite/
  STANDARD.md          diese Beschreibung
  vorlage.html         die Seite (HTML/CSS/JS ohne externe Abhängigkeiten), Daten werden eingebettet
  seite.py             baut <ziel>/index.html aus daten.json, prüft das Format; Funktion ausschnitt() für Bildausschnitte
  ergebnis.py          Ergebnis (Download-Datei oder Datenbank-Dokumente) -> Semikolon-CSV
  beispiel_daten.json  Beispiel mit einem Fall aus P 7 Paket 1 (nur Links, keine Bilder)
```
Ausprobieren: `python3 entscheidungsseite/seite.py entscheidungsseite/beispiel_daten.json /tmp/beispiel`, dann `/tmp/beispiel/index.html` im Browser öffnen.

## Format von daten.json
```json
{
  "titel": "Gegenlesung Horneburg gegen P 7",
  "kennung": "p7gegenlesung",
  "untertitel": "(optional, sonst aus den Paketen gebildet)",
  "hinweis": "Bedeutung der Knöpfe und Quellenhinweise, Zeilenumbruch mit \\n",
  "lizenz": "Bilder: Matricula … (CC BY-NC-ND) … Landesarchiv NRW … (CC BY-SA 4.0)",
  "optionen": [{"w": "J", "text": "Übernehmen"}, {"w": "N", "text": "Beibehalten"},
               {"w": "E", "text": "Eigene Lesung", "eingabe": true}],
  "pakete": [{
    "paket": "1", "titel": "Taufen 1779–1781", "quelle": "KB003 Bild 5–7 / P 7 Nr. 872 Bild 7–8",
    "eintraege": [{
      "id": "HOR_KB003-005-01", "k": "005-01", "titel": "(optional)", "text": "(optional, Erläuterung)",
      "bilder": [
        {"quelle": "Matricula KB003 Bild 5", "datei": "img/005-01_a.jpg", "link": "https://data.matricula-online.eu/…?pg=5",
         "linktext": "Original bei Matricula", "farbe": "a"},
        {"quelle": "LAV NRW OWL, P 7 Nr. 872 Bild 7", "datei": "img/005-01_b.jpg", "link": "https://dfg-viewer.de/show/?…",
         "linktext": "im DFG-Viewer", "farbe": "b"}],
      "felder": [{
        "feld": "Mutter_Nachname",
        "werte": [{"quelle": "bisher (Matricula)", "text": "Lebbel?", "farbe": "a"},
                  {"quelle": "P 7", "text": "Sebbel", "farbe": "b"}],
        "ergebnis": "abweichend",
        "hinweis": "P 7 schreibt deutlich Sebbel, im Original wohl ebenfalls langes S",
        "optionen": "(optional, ersetzt die Knöpfe für dieses Feld)"}]
    }]
  }]
}
```
Pflicht: `titel`, `kennung`, `pakete`, je Eintrag `id`, `k`, `felder`, je Feld `feld` und `werte`, je Bild `quelle` und `link`. `seite.py` prüft das.
- `kennung` ist je Thema eindeutig und bleibt für immer gleich (Speicherort im Browser).
- `k` ist der kurze Schlüssel eines Falls innerhalb des Pakets. **`paket`, `k` und `feld` nie ändern, wenn die Seite schon benutzt wurde**: daraus entsteht der Speicherschlüssel `<paket>_<k>_<feld>` (Sonderzeichen werden zu `_`).
- `ergebnis`: das erste Wort wird zum Filterknopf, deshalb einheitliche Wörter je Thema verwenden.

## Ablauf
1. **Vorschläge in die CSV.** Neue Zeilen in der Vorschlagsdatei des Themas (z. B. `horneburg/p7_gegenlesung.csv`), Spalten mindestens ID, Feld, Werte der Quellen, Einschätzung, Bild-Links, Hinweis, `Entscheidung` (leer), Begründung (leer). Kein `;` im Text.
2. **Ausschnitte und daten.json erzeugen** mit einem Paket-Skript des Themas (liest die CSV, schneidet mit `seite.ausschnitt()` aus, schreibt daten.json). Ausschnitte so groß, dass der ganze Eintrag samt Randnotizen zu sehen ist, Breite 1100 Pixel. Bilder, Ausschnitte und die gebaute Seite liegen **außerhalb des Repositorys** (Scratchpad o. ä.). `seite.py` verweigert einen Zielordner im Repository.
3. **Seite bauen**: `python3 entscheidungsseite/seite.py daten.json <zielordner>`, muss ohne Fehlermeldung durchlaufen. Einmal im Browser öffnen: keine Fehler in der Konsole, ein Klick ändert den Zähler.
4. **Bereitstellen.**
   - Claude: als **privates Artefakt** (nur Jörg kann es öffnen, Lesemodus `owner`), Dateien `index.html` und `img/*` mit `publish_files`. Danach die Datenbank anmelden mit den Regeln `{"db":{"rules":[{"path":"","read":"owner","write":"owner"}]}}`. Sammlung `entscheidungen`, je Feld ein Dokument mit `paket, id, feld, werte, wahl, lesung, kommentar, zeit`. Das Artefakt nie teilen oder veröffentlichen (Matricula-Ausschnitte).
   - Andere Modelle: den Zielordner als Datei (zip) an Jörg geben bzw. auf seinem Rechner ablegen. Jörg öffnet `index.html` direkt im Browser, Eingaben bleiben im Browser, am Ende „Ergebnis herunterladen“.
5. **Jörg entscheidet** und meldet „Paket x ist entschieden“, ggf. mit der heruntergeladenen Datei.
6. **Übernehmen.**
   - Entscheidungen holen: Claude liest die Datenbank des Artefakts (Sammlung `entscheidungen`), sonst die Download-Datei. `python3 entscheidungsseite/ergebnis.py <datei> <scratch>/ergebnis.csv` macht daraus eine Tabelle `Paket;ID;Feld;Wahl;Lesung;Kommentar;Zeit`.
   - In die Vorschlags-CSV: `Entscheidung` = J / N / eigene Lesung, `Begruendung_Joerg` = Kommentar (Semikolon → Komma).
   - In die Daten (z. B. `taufen.csv`) nur nach Jörgs Wahl; geänderte Zeilen bekommen in `Bemerkung` den Grund mit „(Jörg MM/JJJJ)“ und Quellenverweis. Verknüpfungen gehen mit Begründung nach `verknuepfungen_manuell.csv` (`entscheidung_add.py`).
   - Kommentare, die keine eindeutige Anweisung sind, nicht selbst auslegen, sondern nachfragen.
   - Danach die üblichen Prüfungen (für Horneburg `PYTHONHASHSEED=0 python3 ofb_link.py`, `python3 pruefe.py` = 0, Vergleich `verknuepfungen_auto.csv` vorher/nachher) und in AGENTS.md unter „Stand“ festhalten.
7. **Nächstes Paket** an dieselbe Seite anhängen (`pakete` erweitern, gleiche `kennung`), beim Artefakt als neue Version desselben Artefakts veröffentlichen.

## Lizenzen und Datenschutz
- **Matricula-Ausschnitte (CC BY-NC-ND) nie ins Repository** und nie auf eine öffentliche Seite. Nur private Arbeitsseite für Jörg. Im Repository stehen nur Links und Koordinaten.
- Landesarchiv NRW (DFG-Viewer): CC BY-SA 4.0, in der Fußzeile nennen („Landesarchiv NRW Abt. Ostwestfalen-Lippe, P 7 Nr. …“).
- WikiTree-Profilangaben nicht auf die Seite (nur IDs und Links).
- Für die gezeigten Einträge gilt dasselbe wie für die Daten (Personenstands- und Datenschutzrecht, AGENTS.md „Lizenzen“).

## Bestehende Entscheidungsseiten
| Thema | Kennung | Vorschlags-CSV | Ort der Seite | Stand |
|---|---|---|---|---|
| P 7 Gegenlesung Horneburg | `p7gegenlesung` | `horneburg/p7_gegenlesung.csv` | privates Claude-Artefakt „P 7 Gegenlesung Horneburg“ (Slug `b265a65e-e660-4699-bf8e-0c9b11a66ad4`) | Paket 1 (Taufen 1779–1781) entschieden und übernommen 14.12.2026 |
| Fimpler/Templer Horneburg (Taufe 1900 = Familie Fimpler × Schulte?) | `fimpler_templer` | `horneburg/fimpler_templer_vorschlaege.csv` | privates Claude-Artefakt „Fimpler Templer Horneburg“ (Slug `Hzn9fxJRfRGq7xMrvxRr8X`) | Paket 1 (3 Felder) entschieden (alle J) und übernommen 20.12.2026, Paket 2 (6 Felder, alle J) übernommen 20.12.2026, Paket 3 (13 Felder, alle J) übernommen 20.12.2026 |
| Behler ohne Familienverknüpfung | `behlereinzel` | `horneburg/behler_vorschlaege.csv` (Seite bauen: `python3 horneburg/behler_paket.py <ziel>`) | privates Claude-Artefakt „Behler ohne Familienverknüpfung“ (Slug `e288429f-9650-4872-ae23-b888e7f93538`) | Paket 1 (15 Fälle, Sterbefälle 1767–1921) wartet auf Jörg, 20.12.2026 |
| Ahsen KB011 unsichere Lesungen | `ahsenkb011` | `ahsen/kb011_vorschlaege.csv` (Seite bauen: `python3 ahsen/kb011_paket.py <ziel>`) | privates Claude-Artefakt „Ahsen KB011 unsichere Lesungen“ (Slug `dc6c4463-0579-4832-90c2-a8346033e741`) | Pakete 1 und 2 (37 Fälle, 42 Felder, Sterbefälle 1833–1845) warten auf Jörg, 22.12.2026 |
| Bergforth genannt Küper (Stammvater Franz unter fünf PIDs, lose Sterbefälle) | `bergforth` | `horneburg/bergforth_vorschlaege.csv` (Seite bauen: `python3 horneburg/bergforth_paket.py <ziel>`) | privates Claude-Artefakt „Bergforth genannt Küper“ (Slug `4bf885e7-df0f-4f13-9f0f-6dc5f9447d42`) | Paket 1 (9 Fälle, alle J, K09 mit Vorbehalt) entschieden und übernommen 23.12.2026 |
| Lucas / Lukas in Horneburg (Familie F01688, F01593, lose Sterbefälle) | `lucas` | `horneburg/lucas_vorschlaege.csv` (Seite bauen: `python3 horneburg/lucas_paket.py <ziel>`) | selbstständige HTML-Entscheidungsseite (Antigravity-Artefakt) | Paket 1 (11 Fälle, 12 Felder: L01–L09 J, L05 Bernard, L09 mit Vorbehalt, L10 S, L11 offen) übernommen 23.12.2026 |
| Oer offene Lesungen und Familie Uphoff gt. Berenbrock (Datteln/Ahsen) | `oeroffen` | `oer/oer_vorschlaege.csv` (Seite bauen: `python3 oer/entscheidung_paket.py <ziel>`) | privates Claude-Artefakt „Oer und Berenbrock offene Punkte“ (Slug `3e93ea81-9fb8-47a1-8b08-2da337e468f1`) | Paket 1 (Berenbrock): U1 übernommen, U2 wartet auf weitere Quellen, U3 und U4 offen. Paket 2 (Oer 1821–1854): übernommen, L04 und L15 bleiben unsicher, L17 Rückfrage. Paket 3 (Oer 1730–1789, 9 Fälle) wartet auf Jörg, 25.12.2026 |
| Schulte / Schenke (1684–1722) ans Hauptnetz | `schulte_schenke` | `horneburg/schulte_schenke_vorschlaege.csv` (Seite bauen: `python3 horneburg/schulte_schenke_paket.py <ziel>`) | selbstständige HTML-Entscheidungsseite (Antigravity-Artefakt) | Paket 1 (6 Fälle: S01–S03 J übernommen, S04–S06 S/offen) übernommen 24.12.2026 |
| Familie Buse in Horneburg (Gisbertina, Hauptstamm ab Bernardina 1787, Volkmann/Buse) | `buse` | `horneburg/buse_vorschlaege.csv` (Seite bauen: `python3 horneburg/buse_paket.py <ziel>`) | selbstständige HTML-Entscheidungsseite (Antigravity-Artefakt) | Paket 1 (13 Fälle, 18 Felder: B01–B13 alle J, Lesungen Buse/Falweiher/Vokmann/Vockmann, Mutter Anna belassen) entschieden und übernommen 24.12.2026 |
| Datteln Heiraten KB025 (Aufgebote mit Trauung in Horneburg, Taufen und Familien in Horneburg, unsichere Lesungen) | `dattelnkb025` | `datteln/kb025_vorschlaege.csv` (Seite bauen: `python3 datteln/kb025_paket.py <ziel>`) | privates Claude-Artefakt „Datteln Heiraten KB025“ (Slug `0596be87-becb-480b-b27e-44669c2b015d`) | Alle 67 Fälle entschieden und übernommen 27.12.2026: Paket 1 (A01–A17) und Paket 2 (B01–B18) alle J, Paket 3 (L01–L32) J bis auf eigene Lesungen bei L10, L18, L25 und L29 und N bei L16, L19, L27 und L28 |

Die Seite von Paket 1 entstand vor diesem Standard (Daten noch mit `bisher`/`p7` statt `werte`); ab Paket 2 wird sie mit `vorlage.html` gebaut, die Speicherschlüssel bleiben gleich.
