# Juden-Personenstandsregister Bürgermeisterei Datteln (LAV NRW OWL, P 8 Nr. 30)

**Quelle:** Landesarchiv NRW Abt. Ostwestfalen-Lippe, P 8 Nr. 30 – Zivilregister der Israeliten, Datteln Kr. Recklinghausen, mit den Orten Ahsen, Datteln, Flaesheim, Horneburg, Waltrop. Jahrgänge 1822–1835, 1837–1842, 1845–1846 (1836, 1843, 1844 fehlen laut Bleistiftvermerken). Duplikate der Bürgermeisterei, ab 1838 vom Bürgermeister in Waltrop beglaubigt.

- METS: https://www.landesarchiv-nrw.de/digitalisate/Abt_Ostwestfalen-Lippe/P8/~000/00030/mets.xml
- DFG-Viewer: https://dfg-viewer.de/show/?tx_dlf[id]=https%3A%2F%2Fwww.landesarchiv-nrw.de%2Fdigitalisate%2FAbt_Ostwestfalen-Lippe%2FP8%2F%7E000%2F00030%2Fmets.xml
- Digitalisate CC BY-SA 4.0 (nicht eingecheckt), Erschließung CC0. Zitierform „LAV NRW OWL, P 8 Nr. 30“.
- Bilder neu laden: `python3 horneburg/lav_dl.py <METS-URL> juden/scans` (71 Doppelseiten, `scans/LAV_P8_00030/index.csv` enthält je Bild den DFG-Link).

**IDs:** `JUD_P8-030-<Bild dreistellig>-<Nr. zweistellig>`, z. B. `JUD_P8-030-010-02`.

**Stand:** `uebersicht_P8_030.csv` – je Bild Jahr, Art (G Geburten, H Heiraten, T Todesfälle, S Scheidungen, Titel/Deckel), Wohnorte, Zahl der Einträge, Bemerkungen. Einzelerfassung in `geburten_P8_030.csv`, `todesfaelle_P8_030.csv`, `heiraten_P8_030.csv` (ID aus Bild und Position, Spalte `Nr` = Nummer der Quelle). Vollständig erfasst (53 Geburten, 25 Todesfälle, 3 Heiraten, keine Scheidungen). Das Anschreiben Bild 53 ist kein eigener Eintrag, seine Abweichungen stehen in der Bemerkung zu JUD_P8-030-052-01 und -02.

Hinweise aus der Übersicht:
- 1822–1826 Fließtext bzw. einfache Tabellen, ab 1827 einheitliche Tabellen „Familien-Register“ (Geburten, Heirathen, Ehescheidungen, Todesfälle).
- Bild 53 ist ein Anschreiben, das die beiden Sterbefälle 1838 von Bild 52 wiederholt (keine zusätzlichen Fälle).
- Bild 47 (Todesfälle 1835, 4 Einträge) widerspricht dem Randvermerk auf Bild 45, dort heißt es, Sterbefälle seien nicht vorgekommen? (Lesung unsicher).
- Bild 69: Bemerkung zum Vater, offenbar Namenswechsel Levy zu Löwenberg? – wichtig für Verknüpfungen.

## WikiTree-Abgleich (Dezember 2026)

`python3 wikitree_suche.py` sucht je Familien- und Vatersnamen über die öffentliche WikiTree-API und schreibt die Profilangaben nur lokal in `wikitree_kandidaten_wt.csv` (`.gitignore`). Zusätzlich wurde nach Namen mit Geburts- bzw. Sterbeort Waltrop, Datteln, Horneburg, Ahsen, Flaesheim, Dorstfeld und Recklinghausen gesucht und alle Kandidaten mit den Geburts- und Sterbedaten des Registers verglichen.

Ergebnis: Keine Person aus dem Register hat ein eigenes WikiTree-Profil. Einziger Vorschlag ist der Brautvater Eisendrath aus Dorsten (Bild 70). Dazu kommen vier Profile von wahrscheinlichen Nachkommen ohne eingetragene Eltern. Alles steht in `wikitree_abgleich.csv` (Spalte `Entscheidung` J/N für Jörg).

## Hinweise aus anderen Projektquellen (noch nicht verknüpft)

- `horneburg/standesamt_sterbefaelle.csv` [[STA_S_1883-103]]: Levy Rosenberg, Horneburg Nr. 31, 92 Jahre, geb. Dorstfeld, Witwer der Lena Bonem? – wohl Levi Abraham mit Lea Bonheur, Namensannahme Rosenberg.
- `horneburg/KB003_sonstiges.txt` (Bild 66, S. 119): Geburtsnotiz Moises Cosmann, Sohn von Moises Cosmann? und Helena Leser, geb. 10. Februar 1822 in Horneburg – fehlt in P 8 Nr. 30.
- Ahsen KB003/KB004: jüdische Geburten in den katholischen Büchern, z. B. [[AHS_KB003-079-06]] Herz Cain 1818, [[AHS_KB003-089-05]] Jacob Cain 1821, [[AHS_KB003-088-02]] Hanna (Salomon Mendel) 1821, [[AHS_KB003-096-05]] / [[AHS_KB004-090-04]] Abraham Mendel 1824, [[AHS_KB003-104-02]] Carolina Cain 1825.
- Standesamt Waltrop, Sterbefälle (`horneburg/agenten/STA_S_*_andere.txt`): u. a. Marcus? Rosenthal 1876 (89 J.), Bertha? Rosenthal geb. Heimann 1884 (81 J.), Regina Rosenthal 1890 (54 J. 3 M., passt zu [[JUD_P8-030-046-01]]), Salomon Rosenthal 1894 (68 J.), Philipp Rosenthal 1898 (73 J.).

## Weitere Bände P 8 (Bildlisten seit 20.12.2026)

| Signatur | Bilder | Inhalt (nach Deckel und ersten Bildern) |
|---|---|---|
| P 8 Nr. 112 | 32 | Geburtsregister der Juden, Recklinghausen Stadt und Land mit Recklinghausen, Ahsen, Horneburg, Waltrop, Datteln, 1847–1874, „Hauptbuch Nr. 16“, Protokolle des Gerichts in Fließtext |
| P 8 Nr. 113 | 19 | Heiratsregister (Ehebündnisse) der Juden, gleiche Orte, 1851–1873, „Hauptbuch Nr. 17“ |
| P 8 Nr. 124 | 219 | Abschriften für das Appellationsgericht Münster, Juden (G, H, T) 1847–1859 (1860), aus Kreisgericht II. Abt. Dorsten (Bottrop, Dorsten, Erle, Gladbeck, Lembeck, Marl, Osterfeld, Wulfen) und Kreisgerichtsdeputation Recklinghausen (Ahsen, Datteln, Horneburg, Recklinghausen, Waltrop), dazu Dissidenten 1851, 1853 |
| P 8 Nr. 125 | 202 | wie Nr. 124, Jahrgänge 1860–1874 (1875) |

Links: DFG-Viewer mit `…/P8/~001/00<Nr>/mets.xml`, Bildlisten in `scans/LAV_P8_00<Nr>/index.csv`.

Vereinbarter Umfang (Jörg, 20.12.2026): Nr. 112 und 113 vollständig, auch Recklinghausen-Stadt. Aus Nr. 124 und 125 nur die Sterbefälle von Ahsen, Datteln, Flaesheim, Horneburg, Waltrop und Recklinghausen, deren Geburten und Heiraten nur zum Gegenlesen. Orte des Kreisgerichts Dorsten nur, wenn ein Eintrag sichtbar zu unseren Familien gehört. IDs `JUD_P8-<Band>-<Bild>-<Pos>`. Ergänzung (Jörg, 20.12.2026): Geburten und Heiraten aus Nr. 124/125, die in Nr. 112/113 fehlen (vor allem Kreisgerichts-Commission I Recklinghausen-Stadt und III Datteln/Ahsen), werden ebenfalls erfasst. Die Positionsnummer ist je Bild über alle drei Dateien eindeutig.

### Stand
- **Nr. 112 vollständig erfasst** (`geburten_P8_112.csv`, 86 Zeilen, 1847–1874). Bild 3 ist Bild 2 mit Farbkarte, Bilder 21–22 und 30–31 leer, Bilder 23–27 Namensverzeichnis (nur bis etwa fol. 9, zum Gegenlesen genutzt), Bilder 28–29 Schriftstücke von 1951 (Rückerstattungssache Hecht, siehe [[JUD_P8-112-009-02]]), Bild 32 Rückdeckel. Pos = Reihenfolge des Eintragsbeginns auf dem Bild, Einträge über zwei Bilder stehen beim Anfangsbild. Zwillinge und Sammeleinträge haben je Kind eine Zeile (Nr. `2a`/`2b`). Datum der Verhandlung und der Eintragung stehen in der Bemerkung.
- **Nr. 113 vollständig erfasst** (`heiraten_P8_113.csv`, 23 Zeilen, 1851–1873). Es sind keine Trauungen, sondern Erklärungen vor Gericht (Kreisgericht, Gerichts-Commission), „dass sie sich fortan als ehelich verbunden betrachten wollen“; Spalte Trauender deshalb „—“. Auswärtige Erklärungen sind nach Attest übertragen, Jahrgang und Nr. folgen dem Register, das Datum der Verhandlung steht in `Datum_ISO` (kann vor dem Jahrgang liegen, z. B. [[JUD_P8-113-004-01]]). Bild 3 ist Bild 2 mit Farbkarte, Bilder 9–11 leer bzw. Titel des Registers, Bilder 12–15 Namensregister (nur bis fol. 3, zum Gegenlesen genutzt), Bild 16 leer, Bilder 17–18 eingelegte Postkarte von 1933 (siehe [[JUD_P8-113-006-02]]).
- **Nr. 124 vollständig durchgesehen** (`geburten_P8_124.csv`, `heiraten_P8_124.csv`, `todesfaelle_P8_124.csv`), erfasst sind die Einträge unserer Orte, die nicht schon in Nr. 112/113 stehen, und alle Sterbefälle unserer Orte. Aufbau: je Jahrgang Anschreiben aus Dorsten (nennt, welche Commissionen keine Fälle hatten), Duplicate bzw. Auszüge aus Dorsten, dann Auszüge der Recklinghäuser Commissionen (I Recklinghausen-Stadt, III Datteln/Ahsen, IV Waltrop/Horneburg). Recklinghausen 1851: Bilder 43–49, 1852: 61–64, 1853: 70–71, 1854: 99–106, 1855: 117–121, 1856: 140–144, 1857: 155–156, 1858: 167–171, 1859: 178–187 (mit Nachträgen der Commission III für 1856–1858). Ab Bild 188 nur leere Seiten und Briefumschläge. Duplikate (z. B. Bilder 106, 142, 171, 185) nicht doppelt erfasst. Orte des Kreisgerichts Dorsten nicht erfasst.
- **Nr. 125 vollständig durchgesehen** (`geburten_P8_125.csv`, `heiraten_P8_125.csv`, `todesfaelle_P8_125.csv`), gleiche Regeln wie Nr. 124. Aufbau wie Nr. 124, ab Mitte 1861 stellt statt der Commissionen I, III und IV die Kreisgerichts-Deputation Recklinghausen (Abth. II) die Auszüge aus. Jahrgänge (Dorsten und Recklinghausen zusammen): 1860–1861 Bilder 10–44, 1862: 45–56, 1863–1864: 57–83, 1865: 84–94, 1866: 95–110, 1867: 111–121, 1868: 122–131, 1869: 132–139, 1870: 140–147, 1871: 148–157, 1872: 158–172, 1873: 173–182, 1874: 183–188. Ab Bild 189 nur leere Seiten und Deckel. Ab 1865 stehen alle Geburten und Heiraten der Deputation auch in Nr. 112/113, erfasst sind dann nur die Sterbefälle. Nachträgliche Eintragungen: Fanny Hecht geb. Hanf (gestorben 1863, eingetragen 1867), Sara Michel geb. Jacob (gestorben 1861, 1869 nochmals eingetragen). Duplikate (z. B. Bilder 91, 113, 115–117, 145) nicht doppelt erfasst.
- Unsichere Lesungen Nr. 124/125: Vorschläge in `lesungen_P8_124_125.csv` (Spalten Entscheidung, Lesung_Joerg, Kommentar_Joerg), Paket 1 = Namen, Daten und Zuordnungen (21 Fälle, 27 Felder). Entscheidungsseite mit `python3 juden/entscheidung_lesungen.py <arbeitsordner>` (privates Claude-Artefakt „Lesungen Zivilregister der Israeliten“, Datenbank-Sammlung `entscheidungen`). Paket 2 (Todesursachen, Namen der Beamten, übrige Felder mit ?) folgt nach Absprache.
