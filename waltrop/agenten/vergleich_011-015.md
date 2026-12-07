# Vergleich ChatGPT / Claude / Gemini: Waltrop KB022_1 Bilder 11–15 (7.12.2026)

Drei Modelle haben dieselben Bilder unabhängig gelesen:
- ChatGPT nach `AUFTRAG_CHATGPT.md`, Ergebnis `KB022_1_011-015.txt` (Commit 21f0edf);
- Claude blind in einer eigenen Session, Ergebnis auf Branch `claude/waltrop-zweitlesung-011-015`, Ordner `zweitlesung_claude/`;
- Gemini blind als Drittlesung nach `AUFTRAG_GEMINI.md`, Ergebnis auf Branch `antigravity/waltrop-kb022-1` (Commit 083f5f4).

Gleich gelesene Felder gelten als gut abgesichert. Abweichungen entscheidet Jörg am Original; danach wird
`KB022_1_011-015.txt` korrigiert und `RUECKMELDUNGEN.md` ergänzt.

Matricula: Bild 11 https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB022_1/?pg=11, Bild 12 https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB022_1/?pg=12, Bild 13 https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB022_1/?pg=13, Bild 14 https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB022_1/?pg=14, Bild 15 https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB022_1/?pg=15

## Aufwand

| | ChatGPT | Claude | Gemini |
|---|---|---|---|
| Zeit | noch nicht angegeben | ca. 7,5 Min. (einschließlich Containerstart) | 30:43 Min. bis zum Push |
| Eingabe aus dem Cache | noch nicht angegeben | 10.525.911 | nicht abrufbar |
| neue Eingabe | noch nicht angegeben | 213.478 (Cache-Schreiben) + 107 | nicht abrufbar |
| Ausgabe | noch nicht angegeben | 50.478 (Denken eingerechnet) | nicht abrufbar |
| Kosten | nicht angegeben | 4,82 $ (API-Listenpreis laut Session) | nicht angegeben |
| Felder mit `?` (von 650) | 52 | 42 | 124 |

## Ergebnis
- 65 Taufen (1856 Nr. 31–99) und 5 sonstige Einträge, bei allen dreien mit denselben IDs; Jahresabschluss 1856 bei allen dreien Nr. 99, 59 Knaben und 40 Mädchen.
- ChatGPT und Claude: Von 650 Namens- und Datumsfeldern (10 je Eintrag) sind 52 verschieden gelesen, 11 weitere unterscheiden sich nur in der Schreibweise (ß/ss, Komma, ie/i), bei 21 hat nur einer ein `?` gesetzt.
- Wiederkehrende Unterschiede: Anfangsbuchstabe T/F/L (Tellermann/Fellermann, Tillmeier/Fillmeier, Tork?/Fork?, Linke/Finke), H/K und H/M (Hofstedde/Kostedde, Hollia/Mollia), Nierhaue?/Nierhauve (6 Stellen), Stöne/Stöve.
- Sonstiges: Nr. 54/1856 Geburtstag 25.6. (ChatGPT) oder 21.6. (Claude, Gemini), **Jörg: 21.6.**; Nr. 83/1856 Maijkötter? (ChatGPT), Maykötter (Claude), Pläßkötter? (Gemini), **Jörg: Maykötter**.
- Querverweise: gleich bei Wirdeier (Wanne 1909), Stöve und Koppelkamp (Horneburg) und Clemens Bergmann (STA_H_1886-011). Nur Claude: Herkunft Seppenrade? (013-04), Patin in Herten (013-03). Nur ChatGPT: Joseph Goebel (STA_H_1888-034) und 13 Verweise August Ridder → 013-05.

## Drittlesung Gemini
- Mit Gemini zusammen gelesen (Vergleich ohne `?`, ß/ss, Komma): 590 Felder bei allen drei gleich, 26 Gemini wie Claude, 9 Gemini wie ChatGPT, 8 nur Gemini anders, 17 alle drei verschieden.
- Einige Unterschiede sind nur Format: Gemini schreibt Ortszusätze und Wohnorte von Paten jetzt in die Bemerkung (z. B. „(Bockum)“, „in Herten“, „auf? Horst“).
- Die Spalte „Mehrheit“ zeigt die Lesung, die zwei von drei Modellen haben. Sie ist ein Hinweis, keine Entscheidung; die Abweichungen in Paket 2 haben gezeigt, dass auch zwei Modelle gleich falsch lesen können.


## Zwei Lesungen gleich, eine anders

| ID | Nr. | Feld | ChatGPT | Claude | Gemini | Mehrheit | Jörg |
|---|---|---|---|---|---|---|---|
| WAL_KB022_1-011-01 | Nr. 31/1856 | Vater_NN | Bröß gen. Beßelmann | Bröß | Bröß? gen. Beßelmann | Bröß gen. Beßelmann | Bröß gen.? Hüfner? Beßelmann |
| WAL_KB022_1-011-03 | Nr. 33/1856 | Pate2 | Maria Sophia Tolte? | Maria Sophia Poth | Maria Sophia Poth? | Maria Sophia Poth | **Poth** |
| WAL_KB022_1-011-04 | Nr. 34/1856 | Pate2 | Sophia Küppe | Sophia Hüppe | Sophia Hüppe? | Sophia Hüppe | **Hüppe** |
| WAL_KB022_1-011-05 | Nr. 35/1856 | Mutter_NN | Schulte (Bockum) | Schulte (Bockum) | Schulte | Schulte (Bockum) | |
| WAL_KB022_1-011-06 | Nr. 36/1856 | Mutter_NN | Schräder | Schräder | Schröder | Schräder | **Schröder** (Gemini) |
| WAL_KB022_1-011-06 | Nr. 36/1856 | Pate2 | Christina Scherenerde? | Christina Schevenerdel | Christina Schevenerdel? | Christina Schevenerdel | **Schevenerdel** |
| WAL_KB022_1-011-07 | Nr. 37/1856 | Mutter_NN | Linke | Finke | Linke? | Linke | Finke? (F oder T) |
| WAL_KB022_1-011-12 | Nr. 42/1856 | Mutter_NN | Tellermann? | Fellermann | Tellermann? | Tellermann? | Tellermann? (F oder T) |
| WAL_KB022_1-011-13 | Nr. 43/1856 | Datum_ISO | 1856-05-17 | 1856-05-17 | 1856-05-18 | 1856-05-17 | **17.** |
| WAL_KB022_1-011-13 | Nr. 43/1856 | Vater_NN | Stöne | Stöve | Stöve? | Stöve | **Stöve** |
| WAL_KB022_1-011-13 | Nr. 43/1856 | Pate2 | Maria Catharina Stöne | Maria Catharina Stöve | Maria Catharina Stöve? | Maria Catharina Stöve | **Stöve** |
| WAL_KB022_1-012-01 | Nr. 46/1856 | Pate1 | Johann Theodor Nöllbeck? | Johann Theodor Nottbeck | Johann Theodor Nottbeck? | Johann Theodor Nottbeck | **Nottbeck** |
| WAL_KB022_1-012-02 | Nr. 47/1856 | Mutter_NN | Tillmeier? | Fillmeier | Tillmeier? | Tillmeier? | Tillmeier? (F oder T) |
| WAL_KB022_1-012-04 | Nr. 49/1856 | Vater_NN | Monse? | Morse? | Monse? | Monse? | Mohne? |
| WAL_KB022_1-012-06 | Nr. 51/1856 | Mutter_NN | Raudel? | Rautel? | Rautel? | Rautel? | Rauxel? |
| WAL_KB022_1-012-06 | Nr. 51/1856 | Pate1 | Bernard Raudel? | Bernard Rautel? | Bernard Rautel? | Bernard Rautel? | Rauxel? |
| WAL_KB022_1-012-06 | Nr. 51/1856 | Pate2 | Elisab. Bergmann nupta Sträterhof | Catharina Lechtenfeld | Elisab. Bergmann nupta Sträterhof? | Elisab. Bergmann nupta Sträterhof | |
| WAL_KB022_1-012-07 | Nr. 52/1856 | Vater_NN | Nierhaue? | Nierhauve | Nierhauve | Nierhauve | **Nierhauve** |
| WAL_KB022_1-012-07 | Nr. 52/1856 | Pate2 | Antonette Nierhaue? | Antonette Nierhauve | Antonette Nierhauve | Antonette Nierhauve | **Nierhauve** |
| WAL_KB022_1-012-10 | Nr. 55/1856 | Vater_Ort_Hof | Brockenscheid, Ksp.? Castrop | Brockenscheid ? Castrop | Brockenscheid ? Castrop | Brockenscheid ? Castrop | ? Castrop (Wort wie vor Lünen) |
| WAL_KB022_1-013-03 | Nr. 63/1856 | Pate2 | Elisabeth Bennes? | Elisabeth Bennes? in Herten | Elisabeth Bennes? | Elisabeth Bennes? | |
| WAL_KB022_1-013-04 | Nr. 64/1856 | Vater_Ort_Hof | bey Waltrop (auf Hunst(e)in?) | bey Waltrop (auf Hundstein) | bey Waltrop (auf Hundstein?) | bey Waltrop (auf Hundstein) | **auf Hundstein** |
| WAL_KB022_1-013-05 | Nr. 65/1856 | Mutter_NN | Pasemann | Paßmann | Paßmann? | Paßmann | **Paßmann** |
| WAL_KB022_1-013-06 | Nr. 66/1856 | Pate2 | Eva Hünewinkel geb. Mennemeier | Eva Hünewinkel geb. Mennemeier | Eva Hünewinkel geb. Pennemeier? | Eva Hünewinkel geb. Mennemeier | **Mennemeier** |
| WAL_KB022_1-013-08 | Nr. 68/1856 | Pate1 | Ernst Seppelmann? | Ernst Leppelmann | Ernst Leppelmann | Ernst Leppelmann | **Leppelmann** |
| WAL_KB022_1-013-09 | Nr. 69/1856 | Mutter_NN | Bramfel | Bramfel? | Bramsel | Bramfel | **Bramsel** (Gemini) |
| WAL_KB022_1-013-09 | Nr. 69/1856 | Pate1 | Wilhelm Bramfel | Wilhelm Bramfel? | Wilhelm Bramsel | Wilhelm Bramfel | **Bramsel** (Gemini) |
| WAL_KB022_1-013-14 | Nr. 74/1856 | Mutter_NN | Elfert? | Elfers? | Elfers? | Elfers? | **Elfers** |
| WAL_KB022_1-013-14 | Nr. 74/1856 | Pate1 | Henrich Scherenerde? | Henrich Schevenerdel | Henrich Schevenerdel? | Henrich Schevenerdel | **Schevenerdel** |
| WAL_KB022_1-014-06 | Nr. 81/1856 | Vater_NN | Störkenbaum | Storkenbaum | Storkenbaum? | Storkenbaum | **Storkenbaum** |
| WAL_KB022_1-014-06 | Nr. 81/1856 | Pate1 | Johann Henrich Nierhaue? | Johann Henrich Nierhauve | Johann Henrich Nierhauve | Johann Henrich Nierhauve | **Nierhauve** |
| WAL_KB022_1-014-07 | Nr. 82/1856 | Vater_NN | Hofstedde | Kostedde | Kostedde? | Kostedde | **Kostedde** |
| WAL_KB022_1-014-07 | Nr. 82/1856 | Pate1 | Everhard Hofstedde | Everhard Kostedde | Everhard Kostedde? | Everhard Kostedde | **Kostedde** |
| WAL_KB022_1-014-09 | Nr. 84/1856 | Mutter_VN | Anna Maria | ?ina Maria | Anna Maria | Anna Maria | **Anna Maria** |
| WAL_KB022_1-014-12 | Nr. 87/1856 | Pate2 | Agnes Boelhaus? | Agnes Boelhauve | Agnes Boelhauve | Agnes Boelhauve | **Boelhauve** |
| WAL_KB022_1-014-13 | Nr. 88/1856 | Pate2 | Elisabeth Liemann? | Elisabeth Siemann? | Elisabeth Siemann? | Elisabeth Siemann? | **Tiemann** (Jörg, keine der drei Lesungen) |
| WAL_KB022_1-014-14 | Nr. 89/1856 | Pate2 | Elisabeth Musshof? | Elisabeth Mußhof? | Elisabeth Nußhof? | Elisabeth Musshof? | **Mußhof** |
| WAL_KB022_1-015-01 | Nr. 91/1856 | Pate2 | Cath. Wölting? | Cath. Wölting? | Cath. Hötting? | Cath. Wölting? | **Hötting** (Gemini) |
| WAL_KB022_1-015-02 | Nr. 92/1856 | Pate1 | Wilhelm Schulte | Wilhelm Schulte auf? Horst | Wilhelm Schulte | Wilhelm Schulte | |
| WAL_KB022_1-015-02 | Nr. 92/1856 | Pate2 | Elisabeth Riphaus gen. Schulte | Elisabeth Riphaus gen. Schulte sive Behmer | Elisabeth Riphaus gen. Schulte sive Behmer | Elisabeth Riphaus gen. Schulte sive Behmer | |
| WAL_KB022_1-015-04 | Nr. 94/1856 | Pate1 | Stephan Grottenberg? | Stephan Trottenberg | Stephan Trottenberg | Stephan Trottenberg | Trottenberg? (F oder T) |
| WAL_KB022_1-015-05 | Nr. 95/1856 | Mutter_NN | Nierhaue? | Nierhauve | Nierhauve | Nierhauve | **Nierhauve** |
| WAL_KB022_1-015-05 | Nr. 95/1856 | Pate2 | Antonette Nierhaue? | Antonette Nierhauve | Antonette Nierhauve | Antonette Nierhauve | **Nierhauve** |

## Alle drei verschieden

| ID | Nr. | Feld | ChatGPT | Claude | Gemini | Jörg |
|---|---|---|---|---|---|---|
| WAL_KB022_1-011-09 | Nr. 39/1856 | Mutter_NN | Oepmann? | Oesmann? | Oeßmann? | **Oeßmann** (ß als ſʒ) |
| WAL_KB022_1-011-09 | Nr. 39/1856 | Pate2 | Bernardina Oepmann? | Bernardina Oesmann? | Bernardina Oeßmann? | **Oeßmann** |
| WAL_KB022_1-011-12 | Nr. 42/1856 | Pate2 | Gertrud Gerfe? | Gertrud Gerße? | Gertrud Gerse? | **Gerse** |
| WAL_KB022_1-012-04 | Nr. 49/1856 | Mutter_NN | Lintrop? | Suntrop | Süntrop? | **Suntrop** (Claude) |
| WAL_KB022_1-012-07 | Nr. 52/1856 | Pate1 | Henrich Tork? | Henrich Fork? | Henrich Gork? | Fork? (eher F, unsicher) |
| WAL_KB022_1-012-10 | Nr. 55/1856 | Pate2 | Bernardina Tork? | Bernardina Fork? | Bernardina Gork? | Fork? (eher F, unsicher) |
| WAL_KB022_1-012-14 | Nr. 59/1856 | Pate2 | Josephina Ruschehof? | Josephina Mußhof? | Josephina Nußhof? | **Mußhof** (Claude) |
| WAL_KB022_1-012-15 | Nr. 60/1856 | Vater_NN | Bröß genannt Jinkhof? | Bröß genannt Finkhof? | Bröß? genannt Tirkhof? | Bröß genannt ? (abgeschnitten) |
| WAL_KB022_1-013-11 | Nr. 71/1856 | Pate2 | Elisabeth Ofsmann? | Elisabeth Olsmann? | Elisabeth Offmann? | Olfmann? (unsicher) |
| WAL_KB022_1-013-13 | Nr. 73/1856 | Vater_VN | Ludwig (Rüttger) | Ludwig | Ludwig (Röttger?) | **Ludwig (Rüttger)** (ChatGPT) |
| WAL_KB022_1-014-02 | Nr. 77/1856 | Mutter_NN | Hollia | Mollia | Nollia? | **Mollia** (Claude) |
| WAL_KB022_1-014-02 | Nr. 77/1856 | Pate1 | Henrich Hollia | Henrich Mollia | Henrich Nollia? | Nollia?, wahrscheinlich wie Mutter Mollia |
| WAL_KB022_1-014-06 | Nr. 81/1856 | Mutter_NN | Haverkamp? | Averkamp | Auverkamp? | Auverkamp? (abgeschnitten) |
| WAL_KB022_1-014-07 | Nr. 82/1856 | Mutter_NN | Fortmann? gen. Brüggemann | Dortmann gen. Brüggemann | Kortmann? gen. Brüggemann | ?ortmann (1. Buchstabe unklar) |
| WAL_KB022_1-014-09 | Nr. 84/1856 | Pate1 | Hermann Münnich gen. Schminghof? | Hermann Münnich gen. Schmüinghof? | Hermann Münnich? gen. Schmiinghof? | **Schmünghoff** (ungewöhnlich geschrieben) |
| WAL_KB022_1-015-02 | Nr. 92/1856 | Vater_NN | Schulte (Bockum?) | Schulte (Bo…) | Schulte (Behmer?) | Schulte (Bo…) (abgeschnitten) |
| WAL_KB022_1-015-07 | Nr. 97/1856 | Pate2 | Bernardina Henning conj. Eßing? | Bernardina Henning cond.? Össing? | Bernardina Henning conj.? Ößing? | **Henning cond Ößing** |

Die folgenden Abschnitte vergleichen nur ChatGPT und Claude.

## Nur Schreibweise verschieden

| ID | Nr. | Feld | ChatGPT | Claude | Jörg |
|---|---|---|---|---|---|
| WAL_KB022_1-011-01 | Nr. 31/1856 | Mutter_NN | Beßelmann | Besselmann | | | 
| WAL_KB022_1-011-04 | Nr. 34/1856 | Vater_Ort_Hof | Elmenhorst, ? Lünen | Elmenhorst ? Lünen | | | 
| WAL_KB022_1-012-11 | Nr. 56/1856 | Kind | Friedericus Wilhelmus | Fridericus Wilhelmus | | | 
| WAL_KB022_1-013-11 | Nr. 71/1856 | Vater_Ort_Hof | Elmenhorst, ? Lünen | Elmenhorst ? Lünen | | | 
| WAL_KB022_1-013-12 | Nr. 72/1856 | Pate2 | Josephina Beßelmann | Josephina Besselmann | | | 
| WAL_KB022_1-014-07 | Nr. 82/1856 | Vater_Ort_Hof | Brockenscheid, ? Lünen | Brockenscheid ? Lünen | | | 
| WAL_KB022_1-014-09 | Nr. 84/1856 | Pate2 | Catharina Meßingfeld? gen. Althof | Catharina Messingfeld? gen. Althof | | | 
| WAL_KB022_1-014-13 | Nr. 88/1856 | Vater_Ort_Hof | Brockenscheid, ? Castrop | Brockenscheid ? Castrop | | | 
| WAL_KB022_1-014-14 | Nr. 89/1856 | Pate2 | Elisabeth Musshof? | Elisabeth Mußhof? | | | 
| WAL_KB022_1-015-07 | Nr. 97/1856 | Mutter_NN | Beßelmann | Besselmann | | | 
| WAL_KB022_1-015-09 | Nr. 99/1856 | Pate2 | Christina Markmann gen. Lücke | Christine Markmann gen. Lücke | | | 

## Nur ein `?` verschieden

| ID | Nr. | Feld | ChatGPT | Claude | Jörg |
|---|---|---|---|---|---|
| WAL_KB022_1-011-03 | Nr. 33/1856 | Pate1 | Philipp Ophof? | Philipp Ophof | | | 
| WAL_KB022_1-011-09 | Nr. 39/1856 | Pate1 | Clemens Dickhäuver gen. Löer | Clemens Dickhäuver? gen. Löer | | | 
| WAL_KB022_1-011-11 | Nr. 41/1856 | Mutter_NN | Schänzer | Schänzer? | | | 
| WAL_KB022_1-011-11 | Nr. 41/1856 | Pate2 | Elisabeth Schänzer | Elisabeth Schänzer? | | | 
| WAL_KB022_1-011-14 | Nr. 44/1856 | Mutter_NN | Rodegro | Rodegro? | | | 
| WAL_KB022_1-011-14 | Nr. 44/1856 | Pate2 | Antonette Küther? | Antonette Küther | | | 
| WAL_KB022_1-011-15 | Nr. 45/1856 | Pate2 | Wilhelmina Schürk? | Wilhelmina Schürk | | | 
| WAL_KB022_1-013-03 | Nr. 63/1856 | Vater_NN | Berse | Berse? | | | 
| WAL_KB022_1-013-04 | Nr. 64/1856 | Vater_NN | Schulte Ebing | Schulte? Ebing | | | 
| WAL_KB022_1-013-05 | Nr. 65/1856 | Pate2 | Elisabeth Rübekamp? | Elisabeth Rübekamp | | | 
| WAL_KB022_1-013-09 | Nr. 69/1856 | Vater_NN | Linkholt | Linkholt? | | | 
| WAL_KB022_1-013-09 | Nr. 69/1856 | Mutter_NN | Bramfel | Bramfel? | | | 
| WAL_KB022_1-013-09 | Nr. 69/1856 | Pate1 | Wilhelm Bramfel | Wilhelm Bramfel? | | | 
| WAL_KB022_1-013-13 | Nr. 73/1856 | Vater_NN | Dortmann? | Dortmann | | | 
| WAL_KB022_1-014-01 | Nr. 76/1856 | Pate1 | Franz Kuhlmann? | Franz Kuhlmann | | | 
| WAL_KB022_1-014-06 | Nr. 81/1856 | Pate2 | Wilhelmina Schürk? | Wilhelmina Schürk | | | 
| WAL_KB022_1-014-10 | Nr. 85/1856 | Vater_NN | Lenemann | Lenemann? | | | 
| WAL_KB022_1-014-14 | Nr. 89/1856 | Vater_NN | Simshäuser | Simshäuser? | | | 
| WAL_KB022_1-015-03 | Nr. 93/1856 | Pate2 | Antonette Steinhof gen. Sundag | Antonette Steinhof gen. Sundag? | | | 
| WAL_KB022_1-015-08 | Nr. 98/1856 | Mutter_NN | Timpte | Timpte? | | | 
| WAL_KB022_1-015-08 | Nr. 98/1856 | Pate2 | Josepha Sieger | Josepha Sieger? | | | 
