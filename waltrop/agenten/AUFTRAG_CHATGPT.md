# Auftrag: Waltroper Taufbücher transkribieren (für ChatGPT oder ein anderes Modell im Repository)

Stand 7.12.2026. Erst `AGENTS.md` lesen, dann diese Datei, dann `waltrop/agenten/ANLEITUNG_TAB.md`
(Waltrop-Abweichungen) und `datteln/agenten/ANLEITUNG_TAB.md` (Grundanleitung: Ausschnitte, Ausgabeformat, Beispiele).
**Vor jedem Paket** `waltrop/agenten/RUECKMELDUNGEN.md` lesen: Dort stehen Jörgs Korrekturen zu den bisherigen
Paketen und was daraus für die Lesung folgt.

## Was zu tun ist
Taufbücher von Waltrop St. Peter in dieser Reihenfolge (mit Jörg abgestimmt):
1. **KB022_1** Taufen 1855–1874 (148 Bilder)
2. **KB026** Taufen 1874–1905 (388 Bilder)

Heiraten und Sterbefälle von Waltrop gehören **nicht** zu diesem Auftrag.

## Vorbereitung (einmalig, vor dem ersten Paket)
1. `python3 waltrop/status.py` zeigt den Stand und das nächste offene Bild.
2. Bilder laden, immer nur die des aktuellen Pakets, nicht das ganze Buch auf einmal:
   `python3 waltrop/bilder_laden.py KB022_1 1 5` (Buch, erstes und letztes Bild).
   Die Bilder landen in `waltrop/scans/KB022_1/KB022_1_<NNN>_<Label>.jpg`.
   Bilder **nie einchecken** (CC BY-NC-ND, `*.jpg` steht in `.gitignore`).
3. KB022_1 heißt bei Matricula „Mischbuch“. Blättere einmal grob durch (z. B. jedes 10. Bild) und trage in
   `waltrop/agenten/ANLEITUNG_TAB.md` ein:
   - welche Teile es gibt (Taufen? Heiraten? Sterbefälle? Register?), mit Bildbereichen;
   - die Spaltenköpfe;
   - Taufende und Wohnorte, die du sicher lesen kannst.
   Erfasst werden nur die Taufen. Andere Teile kommen als je eine Zeile pro Bild in die sonstiges-Datei.

## Arbeitsweise
- **Pakete zu 5 Bildern**, nacheinander, nicht parallel.
- Ausschnitte wie in der Datteln-Anleitung (linke und rechte Seite mit gleichen y-Bereichen), mit `horneburg/tile.py`.
- Ausgabe: `waltrop/agenten/<SIG>_<von>-<bis>.txt` (18 Felder, Pipe-getrennt, kein `|` im Feldtext) und `…_sonstiges.txt`.
  IDs `WAL_<SIG>-<Bild dreistellig>-<Nr. zweistellig>`, z. B. `WAL_KB022_1-062-11`.
- **Nach jedem Bild** die Datei speichern und eine Zeile `<SIG> <Bild> fertig` an `waltrop/agenten/fortschritt.txt` anhängen.
- Nach jedem Paket `python3 waltrop/waltrop2csv.py` (prüft Feldanzahl und doppelte IDs, schreibt
  `waltrop/taufen_waltrop.csv`). Kontrolle: Die laufenden Nummern je Jahrgang sind lückenlos. Nottaufen und
  Totgeburten ohne Namen stehen in sonstiges mit „Nr. x/Jahr“ und zählen mit.
- **Nie raten.** Unsicheres mit `?` am Wort, betroffene Felder in Spalte Unsicher. Namen quellengetreu, nicht normalisieren.
- Randvermerke (spätere Heirat, Tod, Legitimation) vollständig in die Bemerkung übernehmen.

## Verweise auf andere Kirchenbücher: Person in beiden Büchern verknüpfen
Viele Einträge zeigen auf ein anderes Buch, zum Beispiel:
- ein Randvermerk „getraut 12.8.1913 in Horneburg mit …“;
- „getauft in Datteln“;
- Eltern oder Paten „aus Horneburg“ oder „aus Datteln“.

Umgekehrt nennen Horneburger und Dattelner Einträge Personen aus Waltrop. Solche Personen sollen in beiden
Büchern vorkommen und miteinander verknüpft werden.

**1. Jeden Verweis festhalten.** Für jeden Eintrag, der ein Ereignis in einer anderen Pfarrei nennt, oder bei
dem die Eltern in Horneburg oder Datteln wohnen, kommt eine Zeile in `querverweise.csv` (Hauptordner):

| Spalte | Inhalt |
|---|---|
| Quelle_ID | ID des Eintrags, den du gerade erfasst (z. B. `WAL_KB022_1-062-11`) |
| Person | wer gemeint ist (Name, Rolle: Kind, Vater, Mutter, Pate) |
| Hinweis | der Verweis wörtlich aus der Quelle („getraut 12/8 13 in Horneburg mit Maria Töns“) |
| Ziel_Ort | Horneburg, Datteln, Waltrop oder ein anderer Ort |
| Ziel_Art | Taufe, Heirat, Tod oder Wohnort |
| Ziel_Datum | soweit bekannt (JJJJ-MM-TT oder JJJJ) |
| Ziel_ID | ID des passenden Eintrags im anderen Buch, falls gefunden, sonst leer |
| Status | siehe unten |
| Begruendung | warum Ziel_ID passt, mit Verweisen `[[ID]]` |
| Entscheidung | leer lassen, hier trägt Jörg J oder N ein |

**Kein Semikolon im Text von `querverweise.csv`** (Trennzeichen ist `;`, ein Semikolon in Hinweis oder Begründung verschiebt die Spalten): stattdessen Komma oder Gedankenstrich. Nach jeder Änderung `python3 pruefe_querverweise.py` (muss „0 fehlerhaft“ melden).

**2. Im anderen Buch suchen.**
- **Horneburg** ist vollständig erfasst: `horneburg/taufen.csv`, `heiraten.csv`, `sterbefaelle.csv`,
  `standesamt_*.csv`. Große Dateien nur gezielt mit grep durchsuchen (Nachname, Jahr).
- **Datteln:** Bisher sind nur die Taufen 1840–1897 erfasst (`datteln/taufen_datteln.csv`).
- **Waltrop selbst:** Verweise auf spätere Waltroper Einträge (z. B. Heirat in Waltrop) bleiben offen, bis das
  Buch erfasst ist.

**3. Status setzen.**
- `eindeutig`: Es gibt genau einen Kandidaten, und Name, Datum, Eltern bzw. Ehepartner stimmen. Wie in AGENTS.md
  gilt: Johann, Maria und Anna sind oft nur Zusätze. Hat nur ein Kandidat den Rufnamen, gilt das als eindeutig.
- `vorschlag`: Ein oder mehrere Kandidaten passen nicht in allen Punkten. Alle Kandidaten in Ziel_ID
  (durch Komma getrennt) und in der Begründung, was passt und was nicht.
- `offen`: Das Zielbuch ist noch nicht erfasst, oder es wurde nichts gefunden. Ziel_ID bleibt leer.
- `wohnort`: Nur der Wohnort liegt in einer anderen Pfarrei, ein konkretes Ereignis ist nicht genannt.

**4. Die Gegenrichtung prüfen.**
- `waltrop/erwaehnungen_in_horneburg_datteln.csv` listet alle Horneburger und Dattelner Einträge ab 1840, die
  Waltrop nennen (176 Stück).
- `waltrop/bekannte_eintraege.csv` listet Waltroper Einträge, die aus Horneburg schon zitiert werden.
- Wenn du einen Jahrgang abgeschlossen hast, sieh in beiden Listen nach, ob ein Eintrag zu diesem Jahrgang
  gehört. Typisch: Eine Taufe in Waltrop, deren Eltern in Horneburg geheiratet haben, oder ein Horneburger
  Bräutigam aus Waltrop, dessen Taufe jetzt erfasst ist. Für jeden Treffer eine Zeile in `querverweise.csv`
  mit dem Horneburger oder Dattelner Eintrag als Quelle_ID und der Waltroper ID als Ziel_ID.

**5. Nichts in Horneburg oder Datteln ändern.** Die Verknüpfung entsteht nur über `querverweise.csv`. Ins OFB
übernimmt sie Jörg oder Claude nach Prüfung.

## Abschluss jedes Pakets
- Commit nur mit diesen Dateien:
  - `waltrop/agenten/*.txt`
  - `waltrop/agenten/fortschritt.txt`
  - `waltrop/taufen_waltrop.csv` und `waltrop/taufen_waltrop_sonstiges.csv`
  - `querverweise.csv`
  - gegebenenfalls die ergänzte `waltrop/agenten/ANLEITUNG_TAB.md`
  (`RUECKMELDUNGEN.md` nicht ändern, die pflegen Jörg und Claude)
- Kurz berichten:
  - welche Bilder fertig sind und welche Jahrgänge und Nummern sie enthalten;
  - Lücken in den Nummern;
  - die unsichersten Stellen mit Matricula-Link (`https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/<SIG>/?pg=<Bild>`);
  - neue Querverweise, getrennt nach eindeutig, vorschlag und offen.
- Nach dem ersten Paket anhalten und auf Jörgs Rückmeldung warten. Danach weiter, solange Jörg nichts anderes sagt.
