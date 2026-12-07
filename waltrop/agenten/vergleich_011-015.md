# Vergleich ChatGPT / Claude: Waltrop KB022_1 Bilder 11–15 (7.12.2026)

Beide Modelle haben dieselben Bilder unabhängig gelesen:
- ChatGPT nach `AUFTRAG_CHATGPT.md`, Ergebnis `KB022_1_011-015.txt` (Commit 21f0edf);
- Claude blind in einer eigenen Session, Ergebnis auf Branch `claude/waltrop-zweitlesung-011-015`, Ordner `zweitlesung_claude/`.

Gleich gelesene Felder gelten als gut abgesichert. Abweichungen entscheidet Jörg am Original; danach wird
`KB022_1_011-015.txt` korrigiert und `RUECKMELDUNGEN.md` ergänzt.

Matricula: Bild 11 https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB022_1/?pg=11, Bild 12 https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB022_1/?pg=12, Bild 13 https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB022_1/?pg=13, Bild 14 https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB022_1/?pg=14, Bild 15 https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB022_1/?pg=15

## Aufwand

| | ChatGPT | Claude |
|---|---|---|
| Zeit | noch nicht angegeben | ca. 7,5 Min. (einschließlich Containerstart) |
| Eingabe aus dem Cache | noch nicht angegeben | 10.525.911 |
| neue Eingabe | noch nicht angegeben | 213.478 (Cache-Schreiben) + 107 |
| Ausgabe | noch nicht angegeben | 50.478 (Denken eingerechnet) |
| Kosten | nicht angegeben | 4,82 $ (API-Listenpreis laut Session) |

## Ergebnis
- 65 Taufen (1856 Nr. 31–99) und 5 sonstige Einträge, bei beiden mit denselben IDs; Jahresabschluss 1856 bei beiden Nr. 99, 59 Knaben und 40 Mädchen.
- Geprüft wurden 650 Namens- und Datumsfelder (10 je Eintrag). 52 sind verschieden gelesen, 11 weitere unterscheiden sich nur in der Schreibweise (ß/ss, Komma, ie/i), bei 21 hat nur einer ein `?` gesetzt.
- Wiederkehrende Unterschiede: Anfangsbuchstabe T/F/L (Tellermann/Fellermann, Tillmeier/Fillmeier, Tork?/Fork?, Linke/Finke), H/K und H/M (Hofstedde/Kostedde, Hollia/Mollia), Nierhaue?/Nierhauve (6 Stellen), Stöne/Stöve.
- Sonstiges: Nr. 54/1856 Geburtstag 25.6. (ChatGPT) oder 21.6. (Claude); Nr. 83/1856 Maijkötter? oder Maykötter.
- Querverweise: gleich bei Wirdeier (Wanne 1909), Stöve und Koppelkamp (Horneburg) und Clemens Bergmann (STA_H_1886-011). Nur Claude: Herkunft Seppenrade? (013-04), Patin in Herten (013-03). Nur ChatGPT: Joseph Goebel (STA_H_1888-034) und 13 Verweise August Ridder → 013-05.

## Verschieden gelesen

| ID | Nr. | Feld | ChatGPT | Claude | Jörg |
|---|---|---|---|---|---|
| WAL_KB022_1-011-01 | Nr. 31/1856 | Vater_NN | Bröß gen. Beßelmann | Bröß | |
| WAL_KB022_1-011-03 | Nr. 33/1856 | Pate2 | Maria Sophia Tolte? | Maria Sophia Poth | |
| WAL_KB022_1-011-04 | Nr. 34/1856 | Pate2 | Sophia Küppe | Sophia Hüppe | |
| WAL_KB022_1-011-06 | Nr. 36/1856 | Pate2 | Christina Scherenerde? | Christina Schevenerdel | |
| WAL_KB022_1-011-07 | Nr. 37/1856 | Mutter_NN | Linke | Finke | |
| WAL_KB022_1-011-09 | Nr. 39/1856 | Mutter_NN | Oepmann? | Oesmann? | |
| WAL_KB022_1-011-09 | Nr. 39/1856 | Pate2 | Bernardina Oepmann? | Bernardina Oesmann? | |
| WAL_KB022_1-011-12 | Nr. 42/1856 | Mutter_NN | Tellermann? | Fellermann | |
| WAL_KB022_1-011-12 | Nr. 42/1856 | Pate2 | Gertrud Gerfe? | Gertrud Gerße? | |
| WAL_KB022_1-011-13 | Nr. 43/1856 | Vater_NN | Stöne | Stöve | |
| WAL_KB022_1-011-13 | Nr. 43/1856 | Pate2 | Maria Catharina Stöne | Maria Catharina Stöve | |
| WAL_KB022_1-012-01 | Nr. 46/1856 | Pate1 | Johann Theodor Nöllbeck? | Johann Theodor Nottbeck | |
| WAL_KB022_1-012-02 | Nr. 47/1856 | Mutter_NN | Tillmeier? | Fillmeier | |
| WAL_KB022_1-012-04 | Nr. 49/1856 | Vater_NN | Monse? | Morse? | |
| WAL_KB022_1-012-04 | Nr. 49/1856 | Mutter_NN | Lintrop? | Suntrop | |
| WAL_KB022_1-012-06 | Nr. 51/1856 | Mutter_NN | Raudel? | Rautel? | |
| WAL_KB022_1-012-06 | Nr. 51/1856 | Pate1 | Bernard Raudel? | Bernard Rautel? | |
| WAL_KB022_1-012-06 | Nr. 51/1856 | Pate2 | Elisab. Bergmann nupta Sträterhof | Catharina Lechtenfeld | |
| WAL_KB022_1-012-07 | Nr. 52/1856 | Vater_NN | Nierhaue? | Nierhauve | |
| WAL_KB022_1-012-07 | Nr. 52/1856 | Pate1 | Henrich Tork? | Henrich Fork? | |
| WAL_KB022_1-012-07 | Nr. 52/1856 | Pate2 | Antonette Nierhaue? | Antonette Nierhauve | |
| WAL_KB022_1-012-10 | Nr. 55/1856 | Vater_Ort_Hof | Brockenscheid, Ksp.? Castrop | Brockenscheid ? Castrop | |
| WAL_KB022_1-012-10 | Nr. 55/1856 | Pate2 | Bernardina Tork? | Bernardina Fork? | |
| WAL_KB022_1-012-14 | Nr. 59/1856 | Pate2 | Josephina Ruschehof? | Josephina Mußhof? | |
| WAL_KB022_1-012-15 | Nr. 60/1856 | Vater_NN | Bröß genannt Jinkhof? | Bröß genannt Finkhof? | |
| WAL_KB022_1-013-03 | Nr. 63/1856 | Pate2 | Elisabeth Bennes? | Elisabeth Bennes? in Herten | |
| WAL_KB022_1-013-04 | Nr. 64/1856 | Vater_Ort_Hof | bey Waltrop (auf Hunst(e)in?) | bey Waltrop (auf Hundstein) | |
| WAL_KB022_1-013-05 | Nr. 65/1856 | Mutter_NN | Pasemann | Paßmann | |
| WAL_KB022_1-013-08 | Nr. 68/1856 | Pate1 | Ernst Seppelmann? | Ernst Leppelmann | |
| WAL_KB022_1-013-11 | Nr. 71/1856 | Pate2 | Elisabeth Ofsmann? | Elisabeth Olsmann? | |
| WAL_KB022_1-013-13 | Nr. 73/1856 | Vater_VN | Ludwig (Rüttger) | Ludwig | |
| WAL_KB022_1-013-14 | Nr. 74/1856 | Mutter_NN | Elfert? | Elfers? | |
| WAL_KB022_1-013-14 | Nr. 74/1856 | Pate1 | Henrich Scherenerde? | Henrich Schevenerdel | |
| WAL_KB022_1-014-02 | Nr. 77/1856 | Mutter_NN | Hollia | Mollia | |
| WAL_KB022_1-014-02 | Nr. 77/1856 | Pate1 | Henrich Hollia | Henrich Mollia | |
| WAL_KB022_1-014-06 | Nr. 81/1856 | Vater_NN | Störkenbaum | Storkenbaum | |
| WAL_KB022_1-014-06 | Nr. 81/1856 | Mutter_NN | Haverkamp? | Averkamp | |
| WAL_KB022_1-014-06 | Nr. 81/1856 | Pate1 | Johann Henrich Nierhaue? | Johann Henrich Nierhauve | |
| WAL_KB022_1-014-07 | Nr. 82/1856 | Vater_NN | Hofstedde | Kostedde | |
| WAL_KB022_1-014-07 | Nr. 82/1856 | Mutter_NN | Fortmann? gen. Brüggemann | Dortmann gen. Brüggemann | |
| WAL_KB022_1-014-07 | Nr. 82/1856 | Pate1 | Everhard Hofstedde | Everhard Kostedde | |
| WAL_KB022_1-014-09 | Nr. 84/1856 | Mutter_VN | Anna Maria | ?ina Maria | |
| WAL_KB022_1-014-09 | Nr. 84/1856 | Pate1 | Hermann Münnich gen. Schminghof? | Hermann Münnich gen. Schmüinghof? | |
| WAL_KB022_1-014-12 | Nr. 87/1856 | Pate2 | Agnes Boelhaus? | Agnes Boelhauve | |
| WAL_KB022_1-014-13 | Nr. 88/1856 | Pate2 | Elisabeth Liemann? | Elisabeth Siemann? | |
| WAL_KB022_1-015-02 | Nr. 92/1856 | Vater_NN | Schulte (Bockum?) | Schulte (Bo…) | |
| WAL_KB022_1-015-02 | Nr. 92/1856 | Pate1 | Wilhelm Schulte | Wilhelm Schulte auf? Horst | |
| WAL_KB022_1-015-02 | Nr. 92/1856 | Pate2 | Elisabeth Riphaus gen. Schulte | Elisabeth Riphaus gen. Schulte sive Behmer | |
| WAL_KB022_1-015-04 | Nr. 94/1856 | Pate1 | Stephan Grottenberg? | Stephan Trottenberg | |
| WAL_KB022_1-015-05 | Nr. 95/1856 | Mutter_NN | Nierhaue? | Nierhauve | |
| WAL_KB022_1-015-05 | Nr. 95/1856 | Pate2 | Antonette Nierhaue? | Antonette Nierhauve | |
| WAL_KB022_1-015-07 | Nr. 97/1856 | Pate2 | Bernardina Henning conj. Eßing? | Bernardina Henning cond.? Össing? | |

## Nur Schreibweise verschieden

| ID | Nr. | Feld | ChatGPT | Claude | Jörg |
|---|---|---|---|---|---|
| WAL_KB022_1-011-01 | Nr. 31/1856 | Mutter_NN | Beßelmann | Besselmann | |
| WAL_KB022_1-011-04 | Nr. 34/1856 | Vater_Ort_Hof | Elmenhorst, ? Lünen | Elmenhorst ? Lünen | |
| WAL_KB022_1-012-11 | Nr. 56/1856 | Kind | Friedericus Wilhelmus | Fridericus Wilhelmus | |
| WAL_KB022_1-013-11 | Nr. 71/1856 | Vater_Ort_Hof | Elmenhorst, ? Lünen | Elmenhorst ? Lünen | |
| WAL_KB022_1-013-12 | Nr. 72/1856 | Pate2 | Josephina Beßelmann | Josephina Besselmann | |
| WAL_KB022_1-014-07 | Nr. 82/1856 | Vater_Ort_Hof | Brockenscheid, ? Lünen | Brockenscheid ? Lünen | |
| WAL_KB022_1-014-09 | Nr. 84/1856 | Pate2 | Catharina Meßingfeld? gen. Althof | Catharina Messingfeld? gen. Althof | |
| WAL_KB022_1-014-13 | Nr. 88/1856 | Vater_Ort_Hof | Brockenscheid, ? Castrop | Brockenscheid ? Castrop | |
| WAL_KB022_1-014-14 | Nr. 89/1856 | Pate2 | Elisabeth Musshof? | Elisabeth Mußhof? | |
| WAL_KB022_1-015-07 | Nr. 97/1856 | Mutter_NN | Beßelmann | Besselmann | |
| WAL_KB022_1-015-09 | Nr. 99/1856 | Pate2 | Christina Markmann gen. Lücke | Christine Markmann gen. Lücke | |

## Nur ein `?` verschieden

| ID | Nr. | Feld | ChatGPT | Claude | Jörg |
|---|---|---|---|---|---|
| WAL_KB022_1-011-03 | Nr. 33/1856 | Pate1 | Philipp Ophof? | Philipp Ophof | |
| WAL_KB022_1-011-09 | Nr. 39/1856 | Pate1 | Clemens Dickhäuver gen. Löer | Clemens Dickhäuver? gen. Löer | |
| WAL_KB022_1-011-11 | Nr. 41/1856 | Mutter_NN | Schänzer | Schänzer? | |
| WAL_KB022_1-011-11 | Nr. 41/1856 | Pate2 | Elisabeth Schänzer | Elisabeth Schänzer? | |
| WAL_KB022_1-011-14 | Nr. 44/1856 | Mutter_NN | Rodegro | Rodegro? | |
| WAL_KB022_1-011-14 | Nr. 44/1856 | Pate2 | Antonette Küther? | Antonette Küther | |
| WAL_KB022_1-011-15 | Nr. 45/1856 | Pate2 | Wilhelmina Schürk? | Wilhelmina Schürk | |
| WAL_KB022_1-013-03 | Nr. 63/1856 | Vater_NN | Berse | Berse? | |
| WAL_KB022_1-013-04 | Nr. 64/1856 | Vater_NN | Schulte Ebing | Schulte? Ebing | |
| WAL_KB022_1-013-05 | Nr. 65/1856 | Pate2 | Elisabeth Rübekamp? | Elisabeth Rübekamp | |
| WAL_KB022_1-013-09 | Nr. 69/1856 | Vater_NN | Linkholt | Linkholt? | |
| WAL_KB022_1-013-09 | Nr. 69/1856 | Mutter_NN | Bramfel | Bramfel? | |
| WAL_KB022_1-013-09 | Nr. 69/1856 | Pate1 | Wilhelm Bramfel | Wilhelm Bramfel? | |
| WAL_KB022_1-013-13 | Nr. 73/1856 | Vater_NN | Dortmann? | Dortmann | |
| WAL_KB022_1-014-01 | Nr. 76/1856 | Pate1 | Franz Kuhlmann? | Franz Kuhlmann | |
| WAL_KB022_1-014-06 | Nr. 81/1856 | Pate2 | Wilhelmina Schürk? | Wilhelmina Schürk | |
| WAL_KB022_1-014-10 | Nr. 85/1856 | Vater_NN | Lenemann | Lenemann? | |
| WAL_KB022_1-014-14 | Nr. 89/1856 | Vater_NN | Simshäuser | Simshäuser? | |
| WAL_KB022_1-015-03 | Nr. 93/1856 | Pate2 | Antonette Steinhof gen. Sundag | Antonette Steinhof gen. Sundag? | |
| WAL_KB022_1-015-08 | Nr. 98/1856 | Mutter_NN | Timpte | Timpte? | |
| WAL_KB022_1-015-08 | Nr. 98/1856 | Pate2 | Josepha Sieger | Josepha Sieger? | |
