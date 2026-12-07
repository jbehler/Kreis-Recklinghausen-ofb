# Offene Fragen zum Gegenlesen (Stand 7.12.2026)

Vier Fälle aus dem OFB Horneburg, die Jörg noch nicht entschieden hat. Ein zweites Modell (z. B. ChatGPT)
soll die Originalbilder lesen und eine begründete Einschätzung abgeben. **Entschieden wird nur von Jörg.**

## Regeln für das Modell
- Anders als beim Modelltest liest du hier **nicht blind**: Du darfst `horneburg/taufen.csv`, `heiraten.csv`,
  `sterbefaelle.csv`, `standesamt_*.csv` und die Rohdateien lesen. Große Dateien bitte nur gezielt filtern
  (z. B. mit grep nach der ID).
- Lies zuerst das Bild und schreibe deine Lesung auf. Vergleiche erst danach mit unserer Lesung.
- Es gelten die Grundregeln aus `AGENTS.md`: nie raten, Unsicheres mit `?` markieren, Schreibweisen
  quellengetreu, jede Aussage mit Quellenverweis `[[ID]]` bzw. Signatur und Bild.
- **Keine Daten ändern.** Schreibe nur deine Antwortdatei (siehe unten).

## Bilder laden
`python3 modelltest/offene_fragen/bilder_laden.py` (oder nur eine Frage: `... bilder_laden.py F3`)
legt die Bilder unter `modelltest/offene_fragen/bilder/<Signatur>_<Bild>.jpg` ab. Die Liste mit
Matricula-Links steht in `bilder.csv`. Bilder nicht einchecken (CC BY-NC-ND).
Eintrag-IDs: `HOR_<Signatur>-<Bild>-<Nr.>`, die Nr. zählt die Einträge auf der Doppelseite von oben links.

---

## F1 Elisabeth Bencke, Braut 1796: welche Taufe?
**Heirat** [[HOR_KB004-012-03]] (KB004 Bild 12, Eintrag 3), 20.10.1796: Joseph Sternemann ⚭ Elisabeth Bencke,
Eltern der Braut laut unserer Lesung Johann Wilhelm Bencke und Maria Elisabeth Spörckel.

Aus dieser Ehe kommen zwei Töchter infrage, die beide „Elisabetha“ im Namen tragen:
- [[HOR_KB002_1-047-04]] (KB002_1 Bild 47), getauft 9.1.1772: Joanna Maria Elisabetha Wilhelmina
- [[HOR_KB002_1-049-07]] (KB002_1 Bild 49), getauft 5.7.1774 (Tag „5ma“ unsicher): Maria Angela Elisabetha

Was wir schon wissen:
- Eine ältere Schwester, Maria Francisca Bencke, heiratete 1793 Johann Wilhelm Sterman [[HOR_KB004-011-04]]
  und starb 1796 [[HOR_KB005-009-22]]. Die Braut von 1796 heiratet also wohl den Bruder ihres verwitweten Schwagers.
- Gestorbene Kinder der Eltern in KB002_3 (Bild 30): Maria Christina 1778 [[HOR_KB002_3-030-04]],
  Franciscus Wilhelmus 1779 [[HOR_KB002_3-030-12]]. Keine der beiden Elisabeths ist bisher als gestorben bekannt.

Fragen:
1. Lies den Heiratseintrag selbst: Steht bei der Braut mehr als „Elisabeth“ (weitere Vornamen, Alter, Zusätze)?
2. Lies beide Taufeinträge: Stimmen unsere Lesungen (besonders Datum und Pate2 „Christophorus Saurlender?“ 1774)?
3. Gibt es in den Daten (Sterbefälle, Heiraten) Hinweise, dass eine der beiden Töchter jung starb oder anders
   heiratete? Suche nach Bencke mit Vornamen Joanna/Wilhelmina bzw. Angela.
4. Deine Einschätzung: 1772, 1774 oder nicht entscheidbar, mit Begründung.

## F2 Postmeister Bernard Wesener († 1852): passt die Taufe von 1771?
**Tod** [[HOR_KB006_3-025-08]] (KB006_3 Bild 25, Eintrag 8), 1.12.1852: Bernard Wesener, Postmeister,
Ritter des Roten Adlerordens, Alter laut unserer Lesung **82 J. 7 M.**, hinterlässt Gattin und vier majorenne Kinder.
Seine Witwe Theresia Fuisting starb 1858 [[HOR_KB006_3-033-02]] (Bild 33). Heirat Bernhard Wesener ⚭ Theresia
Füsting 1804 [[HOR_KB004-015-01]].

**Taufkandidat** [[HOR_KB002_1-046-06]] (KB002_1 Bild 46), 10.4.1771: Joannes Bernardus Josephus Rutgerus,
Sohn von D. Godefridus Wesener und Anna Maria Elisabetha Kohs. Mit dieser Taufe wäre er im Dez. 1852 erst
**81 J. 7–8 M.** alt gewesen. Eine Wesener-Taufe von 1770 haben wir nicht gefunden (Bild 45 zum Prüfen).

Fragen:
1. Lies das Alter im Sterbeeintrag 1852 genau (82 oder 81? Monate?). Steht dort „Ehemann“ und sonst etwas zur Herkunft?
2. Lies die Taufe 1771: Datum und Namen richtig?
3. Prüfe Bild 45 und 46: Gibt es 1769–1770 eine weitere Wesener-Taufe mit Bernardus?
4. Deine Einschätzung: Ist der Täufling von 1771 der Postmeister (Alter um ein Jahr falsch angegeben) oder nicht?

## F3 Pühs oder Püks: wie heißt die Familie?
Eine Familie in Horneburg: Anton, Schneider(meister), ⚭ Theresia Schütte. Der Nachname ist bei uns uneinheitlich:
| ID | Bild | unsere Lesung |
|---|---|---|
| [[HOR_KB007-046-02]] Taufe 1887 | KB007 Bild 46 | Pühs? (Paten Joseph und Klara Pühs?) |
| [[HOR_KB007-048-02]] Taufe 1888 | KB007 Bild 48 | Pühs? |
| [[HOR_KB007-052-08]] Taufe 1891 | KB007 Bild 52 | Pühs? |
| [[HOR_KB007-057-02]] Taufe 1893 | KB007 Bild 57 | Püks |
| [[HOR_KB007-062-03]], [[HOR_KB007-062-04]] Zwillinge 1896 | KB007 Bild 62 | Püks |
| [[HOR_KB008_2-049-10]] Tod 1895 | KB008_2 Bild 49 | Pühs |
| [[STA_S_1895-027]] Standesamt Tod 1895 | (nur Lesung, kein Bild hier) | Pöhs |

Fragen:
1. Lies den Nachnamen in jedem Bild der Tabelle. Unterscheide genau zwischen Kurrent-h und -k.
2. Ist es ein und dieselbe Familie? (Anton und Theresia Schütte sind überall gleich.)
3. Welche Schreibweise überwiegt in den Quellen? Wir normalisieren nicht in den Daten, brauchen aber einen
   Leitnamen für das OFB.

## F4 Pate 1666: „Engell Schaucke?“
[[HOR_KB001_1-022-03]] (KB001_1 Bild 22), Taufe 4.4.1666 Wilhelmus, Vater Herman Berse.
Unsere Lesung der Paten: Pate1 „Wilhelmus Dis?merchen?“, Pate2 „Engell Schaucke?“.
Jörg hat im selben Buch auf Bild 20 „Vincent Schenck“ gelesen [[HOR_KB001_1-020-01]] und bei
[[HOR_KB001_1-020-03]] Schenk/Schencks/Schencke erwogen. Bei Bild 22 ist er ratlos.

Fragen:
1. Lies beide Paten auf Bild 22. Vergleiche die Buchstabenformen mit „Schenck“ auf Bild 20.
2. Vorname „Engell“: richtig? (Engel/Engelbert als Männername, Engel als Frauenname kommen vor.)
3. Gib für jedes Wort an: sicher, wahrscheinlich, unsicher.

---

## Antwort
Speichere deine Antwort unter `modelltest/offene_fragen/antworten/<modell>.md` (Modellbezeichnung klein, ohne
Leerzeichen). Je Frage:
- **Lesung** (wortgetreu, mit `?`),
- **Vergleich** mit unserer Lesung (was stimmt, was weicht ab),
- **Einschätzung** mit Begründung und Quellenverweisen,
- **Sicherheit**: hoch / mittel / gering.

Committe nur diese Antwortdatei und melde kurz, welche Bilder nicht abrufbar waren.

### Startauftrag für ChatGPT
```text
Lies im Repository jbehler/Kreis-Recklinghausen-ofb (Branch main) zuerst AGENTS.md und dann modelltest/offene_fragen/FRAGEN.md. Bearbeite die Fragen F1 bis F4 genau nach dieser Anleitung. Ändere keine Daten, schreibe nur deine Antwortdatei.
```
