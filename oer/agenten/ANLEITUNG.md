# Anleitung: Kirchenbücher Oer St. Peter und Paul

Quellen:
- Matricula, Pfarrei `oer-erkenschwick-st-peter-und-paul` (Bistumsarchiv Münster, Bilder CC BY-NC-ND, nicht ins Repository). Bücherliste `oer/buecher.csv`, Bildlisten `oer/scans/<SIG>/index.csv`.
- Landesarchiv NRW Abt. Ostwestfalen-Lippe, P 7 Nr. 873: Kirchenbuchduplikat 1815–1874, 604 Bilder (CC BY-SA 4.0), Bildliste `oer/scans/LAV_P7_00873/index.csv`. Für die Erfassung nach Art aufgeteilt in LA873_1 (Taufen), LA873_2 (Heiraten) und LA873_3 (Sterbefälle).

Ortskürzel `OER_`, z. B. `OER_KB003_1-003-01`. Arbeitsweise, Kurzform und Prüfung wie in [erfassung/README.md](../../erfassung/README.md):

    python -X utf8 erfassung/paket.py oer KB003_1

Taufen liegen in `oer/agenten/`, Heiraten in `oer/agenten/heiraten/`, Sterbefälle in `oer/agenten/sterbefaelle/`. Daraus entstehen `taufen_oer.csv` (`oer2csv.py`), `heiraten_oer.csv` und `sterbefaelle_oer.csv`. Stand: `python3 oer/status.py`.

## Abdeckung
| Zeit | Taufen | Heiraten | Sterbefälle |
|---|---|---|---|
| 1725/26–1781 | KB003_1 | KB003_2 (ab 1737) | KB003_3 (ab 1737, Lücke Ende 1746 bis Oktober 1749) |
| 1779–1808 | Lücke ab Mai 1781 | Lücke ab 1782 | KB009 |
| 1809–1811 | ZR001–ZR006 | ZR007–ZR015 | ZR016–ZR020, KB009 |
| 1812–1814 | Lücke | Lücke | KB009 (bis 14.7.1812), danach Lücke |
| 1815–1874 | LA873_1 (1829 fehlt) | LA873_2 (1829 und 1850 fehlen) | KB009 bis Januar 1854, LA873_3 |

Angaben laut Matricula und Titel des Landesarchivs. P 7 Nr. 873 ist ganz durchgeblättert, die Aufteilung nach Art und Jahr steht in den Bildlisten (Label, z. B. `T_1838`). Er endet am 30. September 1874.
Für viele Jahre 1809–1811 gibt es zwei oder mehr Zivilstandsregister. Nach den ersten Seiten sind ZR001/ZR002, ZR003/ZR004, ZR005/ZR006, ZR007/ZR008, ZR009/ZR010 und ZR016/ZR017 je zwei Ausfertigungen derselben Einträge, ZR009/ZR010 enthalten wohl Aufgebote. Zuerst erfasst sind ZR001, ZR003, ZR005, ZR007, ZR011, ZR013, ZR016, ZR018 und ZR020. Die Zweitschriften ZR002, ZR004, ZR006, ZR008, ZR012, ZR017 und ZR019 werden nach Jörgs Entscheidung (24.12.2026) ebenfalls voll erfasst und danach mit der ersten Ausfertigung abgeglichen. Beim Lesen die erste Ausfertigung nicht heranziehen, damit der Abgleich unabhängige Lesungen vergleicht. ZR012 und ZR013 enthalten dieselben zwei Trauungen, in ZR012 fehlt Blatt 2 mit dem Anfang der ersten. ZR014 und ZR015 (1811) sind wie ZR009/ZR010 Aufgebote, nicht Trauungen.

## KB003_1 Taufen 1725–1781
- Bild 1 Deckblatt, Bild 2 Titelblatt, ab Bild 3 Taufen. Erste Seiten fleckig, Ränder beschädigt.
- Seitenzählung je Blatt: rechte Seite 1, folgende linke Seite 1a, dann 2, 2a …
- Bild 3: Die Taufen beginnen im Dezember **1725**. „Anno 1727“ steht erst auf Bild 4 rechts. Erschlossene Jahre in der Bemerkung nennen.
- Anfangs deutsch vom Küster („getaufft … Eheleudt … in anwesenheidt … alß gevatteren“), später lateinisch (`legit. filius`, `patrinis`).
- Um 1775–1781 unterstreicht Pastor Schmitz den Hofnamen. Er steht oft hinter `vulgo` oder `cond.` und bei Vater oder Mutter. Vollständig übernehmen.
- Todesdaten späterer Hand am Rand („obiit …“) in die Bemerkung.
- Auf Bild 94 (1779) laufen die Zeilen über beide Seiten. Ab 1780 stehen links Kind und Eltern, rechts Geburt und Paten, auf gleicher Höhe lesen.

### Festlegungen aus den Bildern 4–9 (1726–1728)
- Zwei Hände: A schreibt „undt … Eheleudt … gevatteren“, B „ehlicher … gefatterren“. B schreibt nach Gehör (`Johanneß tehdohruß`, `ehngel`, `lisobet`, `pätterreß`). Wörtlich übernehmen. „kuß“ in `Jodochkuß`, `henrichkuß` ist die Endung -cus, kein Familienname.
- Vater_NN und Mutter_NN: Familienname der Eheleute bei beiden wie geschrieben. Nennt das Buch einen eigenen Namen der Mutter (OER_KB003_1-009-01 `mechtildi reüssing`), diesen eintragen.
- Mutter nur „seine Ehfrau“: Vorname leer, Vermerk in der Bemerkung. Mutter „witibe“ ohne Vater: Vater_VN leer, Vater_NN vom Kind, Vermerk.
- Ort oder Hof beim Kind (`in siehpen`, `zu börste`): in Vater_Ort_Hof, Vermerk in der Bemerkung.
- Zwillinge, nur einer benannt: benanntes Kind als Taufe, das andere als nummerierte `!`-Zeile.
- 1727 fehlen Taufen zwischen 18.5. und 26.10. (Jahresvermerk 28, erhalten 18). Jahresvermerke („Hoc anno baptizati …“) immer mit der Zahl der Einträge vergleichen.
- Häufige Namen: otten, schmitz, stübbe, hillebrandt, pilß, Drosten, Kop, Kordeß, schepperreß, priser, pätterreß, lehnerreß, appelhoff, marckfelt, fleitman, tägeman, Kösterß, Klein, Wilms, schulte.
- Wird eine gespeicherte Rohdatei geändert, danach `python3 oer/oer2csv.py`, sonst stoppt `--speichern`.

### Festlegungen aus den Bildern 10–15 (1729–1730)
- Widerspricht der Monat der Folge (OER_KB003_1-014-06 „julius“ zwischen 4. und 11. Juni): Datum nach dem Wortlaut, `Datum` in Unsicher, Vermerk.
- „sohn“ bei weiblichen Vornamen oder umgekehrt: Geschlecht nach den Vornamen, `Geschl` in Unsicher, Wortlaut in die Bemerkung.
- Zwillinge, beide benannt: zwei Taufen, gegenseitiger Verweis in der Bemerkung.
- Pate in Vertretung („in nahmen“): beide Namen in dasselbe Patenfeld, Vermerk.
- Altersnotizen und andere späte Nachträge zu einem Täufling: in die Bemerkung der Taufe und zusätzlich als `!`-Zeile.
- Jan stübbe ist Küster und oft Pate. Jodochkuß Wilhelmuß Schröder ist Vikar.
- Weitere Namen: ridtbrock, Vhllenbrauck, wehnberres/Winbers, Marckfelt, Cordeß, gerdeß, ridder, rüpping, rüschellinghofft, oßenkamp, herbert, hilbrinck, beckhofft, melcherrs, Ehbinghauß, möllerreß.

### Festlegungen aus den Bildern 16–21 (1731–1732)
- Mutter nur „sein Ehfrau“: Vorname leer, Familienname des Mannes in Mutter_NN.
- Kind und Eltern mit verschiedenem Familiennamen (OER_KB003_1-017-02 Kind „gehrdeß“, Eltern „alberreß“): Eltern nach Wortlaut, Name beim Kind in die Bemerkung, `Vater_NN` in Unsicher.
- Eltern erst nach den Paten genannt: als Eltern erfassen, Vermerk.
- Lateinische Beugung bei Vornamen (`Cattarinam`, `Ehlisobetten`) wörtlich.
- Fehlt „ehlicher“: „Ehelichkeit nicht genannt“ in die Bemerkung.
- Zwei Paten mit einer Ortsangabe am Schluss: Ort beim zweiten Paten, Vermerk.
- Weitere Namen: Koch, alberreß, tichgeß, fortman, willemeß, redemanß, tehllemanß, scheffer, nirmanß, Köhpper, bröchcker, büchcker, bertelleß, spränner, forcks, Kampß.

### Festlegungen aus den Bildern 22–27 (1732–1734)
- Späterer Nachtrag einer vergessenen Taufe (OER_KB003_1-022-08): als Taufe mit eigener ID, Datum_ISO nur so genau wie der Text, `Datum` in Unsicher, Wortlaut in die Bemerkung.
- Eltern gar nicht genannt: Familienname und Ort vom Kind in die Vaterfelder, Vermerk.
- Uneheliches Kind, Vater anerkannt: als Vater eintragen, Wortlaut in die Bemerkung.
- Mutter „witwe“ ohne Vater, aber „ehlicher sohn“: Vater_VN leer, Vater_NN vom Kind, Vermerk.
- Firmvermerke („est confirmatus/confirmata“): nur in die Bemerkung, keine `!`-Zeile.
- Tag ohne Monat: Datum aus der Folge, `Datum` in Unsicher.
- 1734 heißt das Ehepaar aus 017-02 bernarduß gerdteß und Ehlisobet alberreß (027-07). Zusammengehöriges nur melden, die Lesung nicht angleichen.
- Weitere Namen: beschihr/bischühr/bisicher, Kohn/Kohnneß (Pastor), oßenkamp/hassenKamp, dennighauß, Vohrwerckher, Cruhssen, merttemans, Cornelliß, backman, winchken, brester, stihmbergeß, huxzel, suchermans.

### Festlegungen aus den Bildern 28–33 (1734–1736)
- Unehelich, Vater nicht genannt: Vaterfelder leer, Name bei der Mutter. Ort beim Kind trotzdem in Vater_Ort_Hof.
- Zusatz „genant …“ zwischen den Zeilen: an den Namen, zu dem er nach der Stellung gehört, Vermerk.
- Patin nur mit weiblicher Namensform oder Verwandtschaft („strättersche … die scheffersche ihr süster“): Bezeichnung und Ort ins Patenfeld, Verwandtschaft in die Bemerkung.
- Nachträglich unterstrichene Namen: nur in die Bemerkung.
- „tochter“ oder „sohn“ ausgelassen: Geschlecht nach dem Vornamen, Vermerk.
- Weitere Namen: Küpperreß, wincke/wincken (gruthöltter genandt wincken), bresser, spückkerbom, forcks/farcks, beckman, horst, röttger, frerickkeß, pippers, gertß, auerdunck, Kotte.
- Orte: zu rappen, die lincker beckke (Linkerbeck), zu lewerickhausen, zu berghausen.

### Festlegungen aus den Bildern 34–39 (1736–1738), Wechsel zu Pastor Blanckenheim
- Ab Bild 37 schreibt Pastor F. W. Blanckenheim, lateinisch und gut lesbar. Er hat acht Einträge des Küsters (30.11.1736–20.1.1737, Bilder 35/36) gestrichen und auf Bild 37 neu geschrieben. Gestrichene Einträge mit Neufassung: `!`-Zeile „Gestrichener Eintrag“ mit Nummer, Wortlaut und ID der gültigen Fassung.
- Latein des Pastors: Vornamen im Nominativ, Kürzungen wie `Joes` bleiben. Beim Küster bleibt die Beugung wörtlich. Familiennamen immer in Buchform. æ/œ als ae/oe.
- Tauftag ohne Monat: Monat aus der Folge, `Datum` in Unsicher.
- `vulgo`, `alias`, `modo`, `nunc vero`, `vel` gehören zum Familiennamen dessen, bei dem sie stehen. Steht der Beiname hinter beiden Eltern („… conjugum vulgo Schmatter“, „… vulgo Cüpers conjugum“), nur beim Vater eintragen, Vermerk „gilt für beide Eltern“. Nicht in Vater_Ort_Hof.
- Patin vertreten: beide Namen in dasselbe Patenfeld. Pate „me ipsomet“: Wortlaut, Name des Pastors in Klammern.
- Paten „utroque ex …“, „adolescentibus“, „ibidem“: Ort oder Stand in die Bemerkung.
- Moderne Fußnoten am Rand der Aufnahme sind Lesehilfen: nur in der Bemerkung nennen, das Buch selbst lesen.
- Vermerke des Pastors zur Zahl der Taufen („in toto“, „hoc anno“, „Sum.“) in der Bemerkung oder als `!`-Zeile, Zahl vergleichen.
- Beinamen: Wincken vulgo Küpper/Cüpers, Spraehner vulgo stalman, Bertelt vulgo Schmatter, Bertelt modo Schaefer, bellman nunc vero Ridder, Toegeman vulgo Kubbert.

### Festlegungen aus den Bildern 40–45 (1738–1746)
- Pastor Blanckenheim bis 4.11.1745 (045-19), ab 22.11.1745 wieder deutsch in anderer Hand. Dort gelten die Regeln für den Küster.
- Endungszeichen hinter dem Tag als `ta`/`va`/`na` wie im Klartext der Nachbareinträge. „Eadem“ und „Item“ ohne Tag: Datum des Eintrags davor, bei „Item“ `Datum` in Unsicher.
- `Xtophorus` als Christophorus, Kürzungszeichen für -us auflösen (Cornelius), Vermerk.
- Zwillinge in einem gemeinsamen Eintrag: zwei Taufen mit demselben Ausschnitt.
- Nachgetragene Taufe mit Einfügungszeichen (042-31): ID nach der Stelle auf der Seite, Datum nach dem Text.
- Pate oder Familienname fehlt hinter „et“: Feld leer oder nur Vorname, Vermerk. „N. Name“ wörtlich.
- Spätere Berichtigungen (Pastor Schmitz zu 042-11): Taufe nach dem ursprünglichen Wortlaut, Berichtigung als `!`-Zeile mit ID, Vermerk bei der Taufe.
- „illegit.“ und spätere Legitimierung („per subsequens matrimonium“): in die Bemerkung, Wortlaut nennen.
- Jahresvermerke 1738–1744: 23, 19, 21, 18, 28, 33, 31, alle passend. 1745 ohne Vermerk (21 Einträge).
- 042-11 und 043-05 schreiben „lensing“ in klarer Schrift. Der Hof, der beim Küster wie „leußing“ aussieht, kann derselbe sein, die Lesung am jeweiligen Bild entscheiden.

### Festlegungen aus den Bildern 46–51 (1746–1750)
- Ab Bild 46 (9.3.1746) schreibt Pastor Joes Theodorus Holz, lateinisch. 10.9.1748–11.10.1749 ist eine beglaubigte Abschrift von Pastor Joes Jacobus Schmitz aus dem Notizbuch des Küsters: normale Taufen, Vermerk in jeder Bemerkung.
- Ist ein Name im Buch gestrichen und ersetzt (045-01, 047-20), gilt die Berichtigung in den Feldern, der gestrichene Wortlaut steht in der Bemerkung. Ist der alte Name nicht gestrichen und nur eine Anmerkung dazugesetzt (042-11), bleibt der ursprüngliche Wortlaut in den Feldern.
- „famulus X“ beim Vater ohne Familiennamen: Vater_NN leer, „famulus X“ in Vater_Ort_Hof.
- Name des Paten fehlt, Platz frei gelassen: nur Vorname, Vermerk.
- Todesvermerke („obiit …“) neben der Taufe: in die Bemerkung mit Datum. Zuordnung unsicher: als solche kennzeichnen.
- Kustoden (Tag des nächsten Eintrags am Fuß der Seite, etwa „13tia“) sind kein Eintrag.
- Bild 49 verweist auf Nachträge am Ende von 1760 (oder 1766): dort nach Taufen von 1748 suchen.

### Festlegungen aus den Bildern 52–57 (1750–1754)
- Nachträglich eingefügte zweite Familiennamen mit Umstellzeichen (`=`, `#`): Namen nach den Zeichen auf Vater und Mutter verteilen (054-13, 055-02), Wortlaut in die Bemerkung. Ohne Zeichen und ohne Streichung bleibt der alte Wortlaut, der Zusatz kommt in die Bemerkung (057-16).
- Einzelnes „s“ zwischen zwei Namen (`schoeffers s haubmans`) wörtlich, Deutung „sive“ nur in der Bemerkung.
- Ziffer im Falz verdeckt: „…“ vor dem Tag, Datum_ISO nur Jahr und Monat, `Datum` in Unsicher. Moderne Randzahlen der Aufnahme in der Bemerkung nennen.
- `cond:` beim Vater gehört in Vater_NN. Eltern „ohne Zeugnis verheiratet“: Vermerk.
- Vorname im Buch überschrieben, aber nicht gestrichen (055-14 Henricum/Bernardum): ursprünglicher Name im Feld, `Kind` in Unsicher, Zusatz in die Bemerkung.
- Jahreszahlen ohne Vermerk des Pastors: 1750 27, 1751 28, 1752 19, 1753 31.
- Weitere Namen: schwacke, fleitman, crusen, goslick/gosling, wenber(s), redeman, steven, gaus, offer, lautermans, brinckman, Scholven, berckenkamps, geisman, priors, Herbet, feijrtag.

### Festlegungen aus den Bildern 58–63 (1754–1759)
- Pastor Holz (Holtz) schreibt bis 31.8.1755, er starb am 11.1.1760 (Bericht auf Bild 65). Von September 1755 bis 12.11.1760 eine sauberere Hand, vielleicht Pater Juventius Everman, der dem Pastor einige Jahre half. Sie schreibt mit langem s in Kürzungen (`Joes`, `Patrinis`), Vornamen meist schon im Nominativ. Zusätze von Pastor J. J. Schmitz („addidi 28 Martii 1780“, Zeichen # oder +) zu Namen, Höfen und Stand: Ort oder Hof in Vater_Ort_Hof, Wortlaut in die Bemerkung.
- `inquilini`, `Hürling` (Heuerling), `famulantes`: Hof in Vater_Ort_Hof, Stand in die Bemerkung.
- Ehemann erkennt das Kind nicht an: Vaterfelder leer, `Vater_VN, Vater_NN` in Unsicher, Wortlaut in die Bemerkung.
- Monat gestrichen und zwei Monate möglich: Datum_ISO nur Jahr.
- Patin nur als Hebamme genannt: `obstetrix` ins Patenfeld.
- Eintrag von zwei Händen: normale Taufe mit Vermerk.
- Jahresvermerke: 1755 26 (29 Einträge, wohl ohne drei Nachträge), 1756 28, 1757 19, 1758 23.
- Schreibung wechselt: Wenmer/wenber, Ribbrock/ridbroch, Schepers/Scepers/schoeffers, Uhlenbrock/ulenbroch, Tröschen/Trösken, seijlle/schille.

### Festlegungen aus den Bildern 64–69 (1759–1764)
- Ab 065-13 (14.12.1760) schreibt Pastor J. J. Schmitz, er tauft selbst ab 12.2.1761. Andere Täufer in die Bemerkung.
- `s` mit Strich zwischen zwei Namen als „s“ schreiben, „sive“ nur in der Bemerkung.
- Zweiter Familienname ohne Zeichen über der Zeile (`Schulte` über „et“ hinter dem Vater, 065-03; `Degener`, 065-08): nach der Stellung auf Vater und Mutter verteilen, `Vater_NN, Mutter_NN` in Unsicher, ursprünglicher Wortlaut in die Bemerkung. Steht der Zusatz nicht erkennbar bei einem Elternteil, bleibt der alte Wortlaut (057-16).
- Vater eines unehelichen Kindes nur nach Angabe der Mutter: eintragen, `Vater_VN, Vater_NN` in Unsicher, Wortlaut in die Bemerkung.
- Geburtstag genannt: „geb. T.M.JJJJ“ mit Wortlaut in die Bemerkung. Datum bleibt der Tauftag.
- Pate vertreten: „X, vertreten durch Y“ im selben Patenfeld.
- Jahresvermerke 1759–1763: 30, 24, 18, 28, 28, alle passend.
- Weitere Beinamen: Kuiper alias Schulte, Kuiper alias Hermes, Otte s Bresser, Otte modo Burstede, Greve s Neuwirth, Schroeder s Otte, Beckman alias Straetner, Schwacke cond: Broichmans, Schulte cond: Ulpenichs.

### Festlegungen aus den Bildern 70–75 (1764–1768)
- „sub conditione“ (bedingungsweise getauft), „ab obstetrice baptizatum“ (Nottaufe durch die Hebamme), „caelibe/caelibibus“, Alter der Paten: in die Bemerkung mit kurzer Übersetzung.
- Name der Patin fehlt, Vertreterin genannt: „(Name frei gelassen), vertreten durch X“.
- Doppelname hinter beiden Eltern, dessen zweiter Teil der Name der Mutter ist (`Kuipers s Wingens`, 073-03): ganz beim Vater, `Mutter_NN` in Unsicher.
- Todesvermerk im Falz nur mit der modernen Lesehilfe lesbar: in die Bemerkung, Herkunft nennen.
- Mutter wohnt an einem Ort und hat in einem anderen Haus geboren: Vater_Ort_Hof leer, Wortlaut in die Bemerkung.
- „et 1 extrin:“ im Jahresvermerk zählt auswärtige Eltern extra.
- Jahresvermerke 1764–1768: 25, 32, 26, 19, 24 und 1 auswärtig, alle passend.
- Berents (Sinsen, Speckhorn; `Berents cond: Isenbrants`) ist ein eigener Name, nicht Berenbrock.

### Festlegungen aus den Bildern 76–81 (1769–1771)
- Erwachsenentaufe (079-06): Name des Täuflings ganz ins Kindfeld, Vater- und Mutterfelder leer, wenn keine Eltern genannt sind. Herkunft, Alter und Stand in die Bemerkung. Eine frühere Religion nur nennen, wenn das Buch sie nennt, sonst als Vermutung kennzeichnen.
- Unverbundener Hof- oder Beiname hinter „Conjugum“ (`Schulte`, `Lensman`): mit Komma beim Vater („Schulte, Lensman“), Wortlaut in die Bemerkung.
- Zwilling nur als verstorben erwähnt, ohne eigene Taufe (079-12): in die Bemerkung des getauften Kindes, kein eigener Eintrag.
- „in novo fonte“ zu Ostern und Pfingsten: „im neuen Taufwasser“.
- Vom Pastor mit „a“ und „b“ berichtigte Reihenfolge: IDs nach der Stelle auf der Seite.
- Beim Kind wiederholter Familienname: nur in die Bemerkung.
- „P. Mission.“ (Pater Missionarius) als Täufer in die Bemerkung.
- Jahresvermerke 1769–1771: 30, 26 (davon 2 auswärtig), 23, alle passend.

### Festlegungen aus den Bildern 82–87 (1772–1774)
- Umstellziffern 1 und 2 über Namen: Felder nach den Ziffern ordnen, Wortlaut in die Bemerkung (083-04 `Winbers² condicta Boeckers¹`, 085-01 `Weisman² vulgo`).
- Vertretene Person ohne eigenen Familiennamen: vom Bruder oder der Schwester im selben Eintrag übernehmen, Feld in Unsicher, sonst leer lassen.
- Kind nur im Jahresvermerk genannt (Osterhoff 1773): `!`-Zeile „Nottaufe“, keine Nummer.
- Wochentag oder Kirchenfest widerspricht dem Datum: Wortlaut des Datums übernehmen, `Datum` in Unsicher, Widerspruch in die Bemerkung.
- Eltern verschieden geschrieben (`KornMuller`, `KornMühlers`): Beinamen mit früheren Taufen derselben Eltern vergleichen, abweichende Lesung melden.
- Jahresvermerke: 1772 21, vorhanden 22 (ein Zwillingspaar, vielleicht als eine Taufe gezählt); 1773 39, passend.

### Festlegungen aus den Bildern 88–93 (1774–1778)
- Vaterschaft bestritten, im Taufeintrag selbst oder in einer späteren Erklärung (092-10, dort auch von der Mutter bestätigt): Vaterfelder leer, `Vater_VN, Vater_NN` in Unsicher, den Ehemann mit dem Wortlaut des Taufeintrags in der Bemerkung nennen. Eine spätere Erklärung zusätzlich als `!`-Zeile „Berichtigung“ mit ID. Entscheidung von Jörg 12/2026.
- Vater und Mutter an verschiedenen Orten: Vater_Ort_Hof leer, beides in die Bemerkung.
- „in tantum legitimus“ (Eltern erst am Tauftag getraut): in die Bemerkung.
- Nachträge außer der Folge: ID nach der Stelle auf der Seite.
- „m.“ und „v.“ zwischen Namen (wohl „modo“, „vel/vulgo“) im Wortlaut lassen, Deutung in die Bemerkung.
- Jahresvermerke: 1774 26 und ein Nachtrag, passend; 1775 24, passend; 1776 23, vorhanden 24; 1777 32, passend.

### Festlegungen aus den Bildern 94–99 (1778–1781), Buchende
- Zeilen über beide Seiten (Bilder 96 und 97): KB_Seite „92a/93“, Ausschnitt über beide Seiten.
- Vaterschaft bestritten (093-16, 097-16): Vaterfelder leer, auch wenn der Genannte die Mutter später heiratete. Nur nach Angabe der Mutter und ohne Widerspruch (099-01): Vater eintragen, Felder in Unsicher.
- Taufte ein anderer (17.7.–23.8.1778 Pater Fulgentius), steht das in der Bemerkung.
- Deutsches B dieser Hand sieht wie F aus. „Früningborg“ (083-01, 088-07) ist wohl „Brüningborg“ (091-18), noch nicht geändert.
- Jahresvermerke: 1778 38 mit 6 auswärtigen, passend; 1779 27, passend; 1780 29, vorhanden 30 (wohl ohne den Nachtrag 097-17).
- Letzte Taufe 23.4.1781. Danach schreibt Pastor Schmitz nur noch im neuen Taufbuch (Beginn 1779, Ziffer dort überschrieben, bestätigt durch KB003_2 Bild 24), das bei Matricula nicht vorliegt.

## KB003_2 Heiraten 1737–1781
- Seitenzählung läuft vom Taufbuch weiter: Bild 2 = 96a/97, Bild 6 = 100a/101. S. 96a–97a „Nomina Dimissorum“ (1775–1781, Hand Pastor Schmitz), ab S. 98 „Nomina Conjugatorum“.
- Dimissoriale und Taufscheine sind keine Trauungen: nummerierte `!`-Zeilen mit Wortlaut. Die Heiraten beginnen deshalb auf Bild 3 mit 003-08.
- Eltern werden nicht genannt, Herkunft selten. Zeugen stehen im Buch im Ablativ, im Feld Vorname im Nominativ und Familienname in Buchform.
- „rite proclamati“, „coram me“ (mit Namen des Pastors), Dispens, vorgelegte Dimissoriale und „adolescentes“ (beide ledig) in die Bemerkung.

### Festlegungen aus den Bildern 1–6 (1737–1748)
- Pastor Blanckenheim 22.1.1737–4.11.1745, danach Pastor Holz. Jahresvermerke 1737–1745 passen, nur 1742 nennt 9, vorhanden 10 (die Summe „50“ Ende 1743 bestätigt 10).
- S. 100 f.: Holz trägt 1746–1750 aus dem Gedächtnis nach, weil die Einträge böswillig aus dem Buch genommen wurden (Notiz auf Bild 5). Nicht in Zeitfolge, wohl unvollständig. Kein Jahr belegbar: Datum_ISO leer, möglicher Zeitraum in der Bemerkung.
- „Item“ ohne Datum: Datum vom Eintrag davor, `Datum` in Unsicher.
- Gestrichene Einträge als `!`-Zeile mit Verweis auf die gültige Fassung.
- Verweise auf spätere Notizen: Collard (005-02) „inter copulatos anno 1772“ (Ziffer verbessert, vielleicht 1774) und 005-06 „vide hic infra 1775?“. Bei diesen Jahren suchen.

### Festlegungen aus den Bildern 7–12 (1749–Mai 1765)
- Schreiber: Holz bis 18.9.1755, sauberere Hand bis 21.10.1760, Pastor J. J. Schmitz ab 27.11.1760. Jahresvermerke 1756–1764 passen, davor keine.
- Dimissoriale, auswärtige Trauungen und geschwärzte Einträge zwischen den Heiraten: nummerierte `!`-Zeile in der ID-Folge.
- Vierter Zeuge, Vertreter des Pastors und Dispens in die Bemerkung. Alter und „juvenis“ in Herkunft_Stand.
- Kürzungen von Schmitz (Joan:, Henr:, Herman:) wörtlich. „eodem“ gilt als sicheres Datum, wenn der Tag davor sicher ist.
- Eine Frau kann bei der Wiederheirat den Hofnamen des ersten Mannes tragen (010-15 Maria Bönte = Maria Sandmans, 008-01). Namen wie im Eintrag, Hinweis in die Bemerkung.

### Festlegungen aus den Bildern 13–18 (1765–Januar 1773)
- Durchgehend Pastor Schmitz. Jahresvermerke 1765–1772 zu den Paaren passen alle.
- Tauf- und Ledigenzeugnisse gelten wie Dimissoriale, der Pastor zählt sie mit. Auswärts geschlossene Ehen, die er bei den Paaren mitzählt (013-02, 015-01), als Heirat erfassen, Trauort in die Bemerkung.
- Erneuerung einer Ehe (013-12): nummerierte `!`-Zeile mit ID der Trauung, keine zweite Heirat.
- Eintrag über zwei Seiten desselben Bildes: Ausschnitt der ersten Seite, Fortsetzung in der Bemerkung.
- „s“ zwischen Namen (sive) wörtlich lassen. Küster ohne Vornamen: „Küster (Custos) Cremer“ im Zeugenfeld.
- Passt der Wochentag nicht zum Datum, das Datum nach dem Wortlaut übernehmen und die Abweichung in der Bemerkung nennen.
- Notiz zu Collard (005-02) gefunden: 017-13, 24.1.1772. Noch offen „1775?“ zu 005-06 und „177?“ zu OER_KB003_1-056-07.

### Festlegungen aus den Bildern 19–26 (1773–1781 und 1736), Buchende
- Letzte Heirat 26.4.1781 (024-03). Schlussnotiz: Schmitz führt seit 1779 neue Tauf-, Trau- und Sterbebücher nach einer Verordnung „in fine hujus Libri“. Sie steht nicht in KB003_2, am Ende von KB003_3 danach suchen.
- Bilder 25 und 26: Pastor Blanckenheim, eingeführt 12.7.1736, nennt vier Trauungen vom Herbst 1736 (025-01 bis 04, nur Jahr) und alle Ehepaare nach Orten („102 paria“). Die Liste steht unter Sonstiges, je Ort eine Zeile.
- Nennt das Buch nur einen gemeinsamen Familiennamen, bleibt Braut_NN leer und steht in Unsicher.
- Zeilen über beide Seiten (Bild 23): KB_Seite „117a/118“, Ausschnitt über beide Seiten.
- „1775?“ zu 005-06 ist 021-01 (Bramkamp). Offen bleibt nur „177?“ zu OER_KB003_1-056-07.
- Nach Änderungen an Rohdateien der Heiraten `python3 oer/heiraten2csv.py`, der Sterbefälle `python3 oer/sterbefaelle2csv.py` ausführen.

## KB003_3 Sterbefälle 1736–1781
- Mischbuch, Seitenzählung läuft weiter: Bild 2 zeigt S. 120a (Heiratsbuch, schon erfasst) und S. 121 (Beginn der Sterbefälle).

### Festlegungen aus den Bildern 1–6 (1737–Juli 1750)
- Schreiber: Blanckenheim 29.1.1737–18.11.1745, deutsche Hand (Küster) bis 7.2.1746, dann Pastor Holz. Alle nennen den Todestag, Datum_Begraebnis nur bei ausdrücklichem Begräbnis.
- Alter: infans, puer, senex, vetula, anus und Jahre. Stand_Beruf_Ort: innupta filia, caelebs, vidua, adolescens, extraneus und Orte.
- Sakramente ausgeschrieben („Sacramentis munita“). Besondere Todesumstände in Todesursache.
- „Eadem“ gilt als sicheres Datum, bei „Item“ steht Datum_Tod in Unsicher.
- Namenlose Kinder: VN filius, filia, infans oder „N.“, NN vom Vater, Nottaufe durch die Hebamme in die Bemerkung.
- Randnachträge: ID auf der Seite, auf der sie stehen.
- Jahresvermerke 1737–1744 und die Zwischensummen (zuletzt 195 am 18.11.1745) passen alle.
- Blatt 124/124a ist bis auf einen Streifen abgerissen, deshalb fehlen Ende 1746 bis Oktober 1749. Bruchstücke mit Datum und Namensrest sind Sterbefälle mit „…“, der Rest steht unter Sonstiges.
- Derselbe Hof heißt „am lensing“ (002-23, lateinische Schrift, klar mit n) und sonst oft „Leusing“ oder „Leüsing“. Wie im Eintrag schreiben, Entscheidung offen.

### Festlegungen aus den Bildern 7–12 (August 1750–März 1764)
- Schreiber: Holz bis 18.9.1755, sauberere Hand bis November 1760, dann Pastor J. J. Schmitz. Ab 1763 nennt Schmitz oft Todes- und Begräbnistag, beide Felder füllen.
- Jahresvermerke gibt es für 1750 (55, rote Ruhr), 1762 (17 Kommunikanten, 13 Kinder) und 1763 (9 und 15). Alle passen. 1751–1761 ohne Vermerk.
- Tag im Falz: „…“ vor dem Rest, ISO nur Jahr und Monat, Datum_Tod in Unsicher. Die moderne Randzahl steht in der Bemerkung und ersetzt die Lesung nicht.
- Monat nicht wiederholt: aus der Folge ergänzen und in der Bemerkung nennen.
- Nachträge außer der Folge behalten die ID nach der Stelle auf der Seite.
- Verstorbene ohne Namen (011-86, Soldat): VN und NN leer, „Name nicht genannt“ in die Bemerkung.
- Mit der Mutter gestorbene Kinder ohne eigenen Eintrag nur als `!`-Zeile, der Pastor zählt sie nicht mit.
- „puer“ bei Mädchen wörtlich ins Alter, Geschlecht nach dem Vornamen.
- Pastor Holz steht unter dem 14.1.1760 (011-41), das Taufbuch nennt den 11.1.1760. Vielleicht Todes- und Begräbnistag, offen.

### Festlegungen aus den Bildern 13–18 (März 1764–April 1774)
- Schreiber durchgehend Pastor J. J. Schmitz. Ab Mitte April 1764 steht der Begräbnistag vorn („sepultus“), der Todestag dahinter. „pridie defunctus“ = Tag vor dem Begräbnis, Datum_Tod so ausfüllen.
- Gestrichen und neu geschrieben (013-09 bis 013-13, neu 013-14 bis 013-18): die gestrichene Fassung ist eine nummerierte `!`-Zeile, die Felder folgen der gültigen. Nennt nur die gestrichene Fassung den Todestag und widerspricht nichts, Datum_Tod daraus übernehmen und in der Bemerkung sagen. Abweichendes Alter und Stand nur in die Bemerkung.
- Tag im Falz, aber durch den Todestag im Text oder ein Kirchenfest gesichert: volles Datum mit Vermerk.
- Zwillinge in einem Eintrag: zwei Sterbefälle mit gleichem Ausschnitt. Ein notgetauftes Kind ohne eigenen Eintrag nur als `!`-Zeile.
- Wochentag passt nicht zum Datum: Datum in Unsicher, außer ein Fest sichert es.
- „vidua Koops“: Name des Mannes in Ehepartner.
- Jahresvermerke 1765–1773 passen in der Summe. 1764 nennt 28, vorhanden sind 27 (ein Kind weniger). 1769 stimmt die Aufteilung nicht (genannt 7 verheiratet, 1 ledig, 6 Kinder, vorhanden 6, 1, 7).

### Festlegungen aus den Bildern 19–26 (1774–April 1781), Buchende
- Letzter Sterbefall 13.4.1781 (022-19), zusammen 976. Bild 22 rechts leer, Bild 25 rechts die leere S. 142a auf dem Kopf, Bild 26 moderner Zettel.
- Datum vorn ohne „sepultus“: nach der Jahresüberschrift. 1775 „obierunt“ = Todestag, 1774 und ab 1776 „Sepulti“ = Begräbnistag.
- Bild 23: Übersicht der Getauften und Gestorbenen 1760–1780, Listen der auswärtigen Taufen und Begräbnisse. Alle Einträge sind den IDs zugeordnet, daraus gesichert: OER_KB003_1-085-01/02 (17.6.1773), OER_KB003_3-011-76 (15.9.1761).
- Bilder 24 und 25: Verordnung vom 27.2.1779. Getrennte Bücher ab 1.1.1779, jährliche Zweitschriften beim Gericht. Ob sie erhalten sind, ist offen.
- „177?“ zu OER_KB003_1-056-07 („de quo testatus sum“) steht nicht am Buchende. Wohl nur das Jahr der Notiz, gemeint ist die Heirat OER_KB003_2-007-09.

## KB009 Sterbefälle 1779–1854
- 1779 bis 1781 stehen auch in KB003_3. Beide Bücher führt Pastor Schmitz, KB009 ist ausführlicher (Eltern, Todestag). Jeden Eintrag trotzdem vollständig erfassen, nach dem eigenen Wortlaut. Beim Eintrag „auch OER_KB003_3-…“ und Abweichungen in die Bemerkung. Lesungen in KB003_3 nicht ändern, sondern melden.
- Bild 1 Einband, Bild 2 rechts = S. 1, Bild 3 = S. 1a und 2.
- Spätestens 1831 (Bild 60) laufen Spalten über beide Seiten, mit laufender Nummer, Alter, Hinterbliebenen, Krankheit und Anzeigenden.

### Festlegungen aus den Bildern 1–6 (1779–April 1784)
- Seiten: links alte Zählung mit a (1a–4a), rechts die moderne Zahl (1–5).
- Beglaubigung ab 1781 „pro Concordantia hujus libri cum Libro Originali Parochiali“, 1781 in Dorsten vorgelegt. KB009 ist damit wohl eine Zweitschrift neben einem Originalbuch, das Matricula nicht hat.
- Nur in KB003_3 steht Maternus Olffen (021-46). Ab 14.5.1781 (004-22) gibt es nur KB009. Unsichere Lesungen in KB003_3 sind nach KB009 berichtigt, echte Widersprüche in beiden Büchern so gelassen und in KB009 vermerkt.
- Jahresvermerke 1779–1782 passen. 1783 nennt 15, vorhanden sind 16 (wohl ohne den Nachtrag 005-25).
- Nur der Tag der Taufe genannt, kein Todestag: Datum_Tod leer. Familienname der Eltern nicht wiederholt: vom Kind übernehmen.
- Überschriften, Kustoden am Seitenfuß und Vorlagevermerke als `!`-Zeilen.
- Namenlose Kinder: Geschl `?`, wenn nur proles oder infans steht.

### Festlegungen aus den Bildern 7–12 (Mai 1784–Oktober 1794)
- Pastor J. J. Schmitz unterschreibt zuletzt am 29.1.1794, letzter Eintrag 012-19. Ab 012-20 (21.2.1794) schreibt eine neue Hand, lateinisch, mit Monatsüberschriften.
- Neue Hand: das Datum vorn ist bei „obiit“ und „defunctus“ der Todestag. Fehlt ein Zeitwort, Datum_Tod mit Eintrag in Unsicher. Steht der Todestag dahinter („defunctus 25 ejusd.“, 012-24), ist vorn der Begräbnistag.
- Jahresvermerke 1784–1791 und 1793 passen in der Summe. 1792 nennt 46, vorhanden sind 45. Namenlose „proles“ zählt Schmitz meist als weiblich, im Feld bleibt Geschl `?`.
- „eorundem“, „Eltern siehe …“, „praed. prolis mater“: Angaben aus dem Bezugseintrag übernehmen und das in der Bemerkung sagen.
- Randbuchstaben a, b, c geben die richtige Reihenfolge an: IDs nach der Stelle auf der Seite, Reihenfolge in die Bemerkung.
- Im Spicker oder Haus eines anderen (`in Boente Spick.`, `in Kuhrs Hauß`): in Stand_Beruf_Ort, kein Beiname.

### Festlegungen aus den Bildern 13–18 (Oktober 1794–März 1800)
- Pastor J. J. Schmitz starb im August 1796 (014-15). Die Hand vom 21.2.1794 schreibt weiter, nach dem Schriftbild Pastor Brandeburg (siehe Bilder 19–27).
- „obiit“, „defunctus“: vorn der Todestag. „sepultus est“: vorn der Begräbnistag. Ab April 1797 stehen meist beide Tage im Eintrag.
- Tag im Falz: Lassen die lesbare Endung und das andere Datum nur einen Tag zu (`…5 Aug.`, begraben 27.), volles Datum, nichts in Unsicher, Vermerk in der Bemerkung. Bleiben mehrere Tage möglich, nur Jahr und Monat.
- „nocte praecedente defuncta“: Tod am Vortag, beide Daten in Unsicher.
- Verbesserter Vorname: gültige Fassung im Feld, die gestrichene in die Bemerkung.
- „in campo martio“ (016-04, wohl als Soldat gefallen) in Todesursache.
- 1794–1799 keine Jahreszahlen des Pastors, ein Abgleich ist nicht möglich.

### Festlegungen aus den Bildern 19–27 (März 1800–April 1808)
- Schreiber ist Pastor Brandeburg: Unterschrift Ende 1807 (Bild 26), 024-05 und 025-17 nennen seinen Vater und seine zweite Mutter. „Bornheim“ beglaubigt 1799–1804 in anderer Hand, sein Amt ist nicht sicher lesbar.
- Vorn steht der Todestag, das Begräbnis dahinter. Ausnahme 020-04 („sepulta est“).
- „nocte praecedente“ oder „praenocte“ mit genanntem Begräbnistag: Datum_Tod ist der Vortag, nur Datum_Tod in Unsicher.
- „parvula“, „puerulus“, „adolescens“ in Alter, wenn kein anderes Alter genannt ist.
- Zusätze wie „née“, „nata“ und Beinamen vollständig in NN.
- Jahresvermerk nur 1807: 21 (7 Männer, 4 Frauen, 6 Jungen, 4 Mädchen), passt.

### Festlegungen aus den Bildern 28–36 (April 1808–Mai 1818)
- Bild 31 und 32 zeigen dieselben Seiten 29a/30. S. 29a ist unter Bild 31 erfasst, S. 30 und der Zettel 29b (032-01) unter Bild 32. Die langen dünnen Schrägstriche sind nicht im Buch, sie kennzeichnen die doppelte Aufnahme. Wirklich gestrichen sind nur 030-27 und 030-28.
- Pastor Joseph Brandeburg schreibt bis 14.7.1812 und starb am 5.2.1818 (036-06). Mitte Juli 1812 bis Ende 1814 fehlt.
- Ab 1815 Spalten „Dies mortis, Dies sepulturae, Conjugatorum, Caelibum, Aetas“, neue Hand, wohl nach einer Liste geschrieben. Datum_Quelle: „Monat – Dies mortis x – Dies sepulturae y“. Alter: „Anni x, Menses y, Dies z“, leere Felder weglassen. Die Spalte (conjugatorum, caelibum) in Stand_Beruf_Ort. „cessat“ = kein Todesfall in dem Monat, `!`-Zeile.
- Zeichen # verbindet einen Nachtrag mit der Stelle, an die er gehört. ID nach der Stelle auf der Seite.
- Totgeburten: VN „Infans“, NN vom Vater, Alter im Wortlaut, „totgeboren“ in der Bemerkung.
- Jahresvermerk nur 1808 (42), passt.

### Festlegungen aus den Bildern 37–45 (Juni 1818–März 1823)
- 1818–1820 lateinische Spalten, Beglaubigung P. Thyrsus Liesbroek? (Januar 1819), danach Pastor Wilhelm Hemming.
- Ab 1821 (Bild 40) deutsches Formular über beide Seiten: Nummer, Name, Stand, Alter, Arzt, Gatte und Kinder, Tag und Stunde des Todes, Krankheit, Anzeige, Begräbnis, Ort. Abschrift, beglaubigt von Pastor Franz Vethacke („gez. Wilhelm Hemming Pastor“).
- **Bilder 44 und 45 sind vertauscht:** Bild 44 zeigt S. 43a/44 (1823 Nr. 1–12), Bild 45 S. 42a/43 (1822 Nr. 12–21). Im Buch fehlt nichts.
- Datum_Quelle: „1823 Nr. 1: Tod 2. Januar Abends 10 Uhr; Begr. 4. Januar“. Bemerkung beginnt mit „Nr. 1/1823“, dann „Hinterl.: …; Arzt: mit/ohne; Anzeige: …; begr. im Dorfe Oer“. KB_Seite „43a/44“.
- Gatte in Ehepartner, Eltern in Eltern (mit Beruf und Beiname wie geschrieben), alles Übrige der Spalte in „Hinterl.“. Sagt die Spalte das Verhältnis nicht, bleiben Eltern und Ehepartner leer, Vermerk „Verhältnis nicht genannt“.
- „gnt …“ und „geb. …“ vollständig in NN.
- Tag in Worten sichert eine Ziffer im Falz. Silben im Falz nach der modernen Lesehilfe ergänzen und das vermerken, bei Namen ohne lesbaren Rest mit `?`.
- Totgeburt: VN im Wortlaut, NN vom Vater, Alter „Todtgeboren“.
- Gestrichene Angaben innerhalb eines Eintrags nur in die Bemerkung.

### Festlegungen aus den Bildern 46–54 (1823–1828)
- Pastor Hemming ging am 6.4.1827 nach Gladbeck, danach Pfarrverwalter Joseph Bosenius (bis 053-07), ab Dezember 1827 Pastor Franz Vethacke. 1821 bis 6.4.1827 ist Abschrift.
- Doppelte Nummern (17/1827, 1/1828) stehen so im Buch: beide mit der Nummer des Buchs, Verweis in der Bemerkung, mit `--luecke` begründen, nichts umnummerieren.
- Lebend geborenes Kind ohne Namen: VN „Ein Kind männlichen Geschlechtes“, Alter im Wortlaut („2 Stunden alt“).
- Erklärt sich jemand selbst als Vater, steht er in Eltern, der Wortlaut in „Hinterl.“. Wird ein Vater nur behauptet oder bestritten, bleibt er in der Bemerkung.
- „geb.“ bei einem Mann wörtlich übernehmen, vermutlich Hofname, in der Bemerkung sagen.
- Hinweise wie „wohl die Witwe von …“ nur in die Bemerkung, keine Verknüpfung.

### Festlegungen aus den Bildern 55–63 (1829–1832)
- Eintrag ohne Nummer (055-07, 056-06): Datum_Quelle „1829 ohne Nr.: Tod …“, Bemerkung beginnt mit „ohne Nummer“.
- Kinder, die „gleich nach der Geburt gestorben“ sind: VN und Alter im Wortlaut, nicht als totgeboren vermerken.
- Unterstrichenes „arm“ in die Bemerkung. Es gehört zu der Zeile, auf deren Höhe es steht.
- Namentlich genannte Nachbarn (060-01 bis 061-08) unter „Anzeige: …“ in die Bemerkung.
- Visitationen durch Landdechant Pfarrer Düsing (1830, 1834, 1836) unter Sonstiges.

### Festlegungen aus den Bildern 64–72 (Ende 1832–1836)
- Stehen Nummern im Buch in umgekehrter Folge (3/1834 vor 2/1834): ID nach der Stelle auf der Seite, Nummer des Buchs, Vermerk, mit `--luecke` begründen.
- „mit Genehmigung des Arztes“ (065-02, 065-08) steht beim Begräbnis: Wortlaut in die Bemerkung. Beide wurden am zweiten Tag nach dem Tod begraben.
- Wiederholungszeichen unter einer Hebamme (Bild 70): „nach dem Wortlaut durch die Hebamme …, wohl durch die Nachbarn“.
- Ausschnitt so weit links beginnen, dass die Nummernspalte ganz drin ist (Bilder 68–71 ab 0.03).
- Unterstrichene Familiennamen sind eine Hilfe des Schreibers und werden nicht vermerkt.

### Festlegungen aus den Bildern 73–81 (1837–Juli 1839)
- Eltern in der Spalte Stand („Kind der Eheleute …“): ins Feld Eltern, Stand bleibt „Kind“, Wortlaut in der Bemerkung als „Spalte Stand: …“. Nur ein Vorname genannt: „Mutter nicht genannt“.
- Hinterbliebenen-Spalte: „Spalte mit Strich“ und „Spalte leer“ unterscheiden.
- 076-02 und 076-03 nennen den letzten Toten „an der kleinen“ und den ersten „an der großen Köster?/Rüster?“ (begraben 19.12.1837 und 10.1.1838). „Rüster“ (Ulme) ergäbe als Stelle auf dem Kirchhof einen Sinn, ist aber nicht gesichert.
- Namen mit ß wie im Bestand mit ss schreiben (Bussmann, Plessmann, Gössling).
- Bischöfliche Visitation 9.7.1839 (Bild 81), die verwischte Unterschrift ist nicht sicher lesbar.

### Festlegungen aus den Bildern 82–90 (Juli 1839–Mai 1842)
- Uneheliches Kind: genannte Mutter ins Feld Eltern, „unehelich“ in die Bemerkung.
- Nennt die Spalte bei einem Kind keine Eltern (ab Bild 86 oft): Eltern leer, „Eltern nicht genannt“.
- Verbesserte Todestage: gültige Fassung ins Feld, die alte in die Bemerkung.
- „Leichhauer“ (L, nicht T) ist durch 087-07 gestützt. Die älteren Lesungen mit `?` bleiben, bis sie am Bild verglichen sind.
- 087-02 nennt die Frau Michelt „geb. Schäfers“, 046-02 „Wilms“: Widerspruch im Buch, nicht angleichen.

### Festlegungen aus den Bildern 91–99 (Mai 1842–Mai 1845)
- Zusätze beim Begräbnis („mit ärztlicher Erlaubniß“, „mit … polizeilicher Bewilligung“) wörtlich in die Bemerkung.
- Verwandtschaft überschrieben oder abgebrochen (095-05 Vater/Vetter, 093-03): Eltern leer, Wortlaut in die Bemerkung.
- Weichen Kind und Mutter im Familiennamen ab (097-05 Beckmann/Beckhoff): beides wörtlich lassen und vermerken.
- „Tochter der Wittwe …“ in der Namensspalte: Mutter ins Feld Eltern. Fehlendes Alter: Feld leer, Vermerk.

### Festlegungen aus den Bildern 100–108 (Mai 1845–November 1848)
- Zwillinge unter einem Eintrag („17. et 18.“): zwei Datensätze mit gleichem Ausschnitt, gegenseitiger Verweis in der Bemerkung.
- Gestrichener Eintrag, der an anderer Stelle gültig steht: nur unter Sonstiges. Angaben, die nur dort stehen (103-09 Eltern), in die Bemerkung des gültigen Eintrags, nicht ins Feld.
- Abweichender Begräbnisort („in loco non benedicto“, 108-04): Wortlaut in die Bemerkung. „arm“ in der Spalte Stand ebenso.
- Die Mutter in 098-08 („Hösster?“) heißt in 100-09 „Hörster“. „Markmann?“ (080-04) ist durch 102-02 gestützt. Lautermann/Lantermann (064-04, 072-03, 100-04, 103-02) ist noch am Bild zu vergleichen.

### Festlegungen aus den Bildern 109–117 (Dezember 1848–Mai 1852)
- Todestag nicht sicher lesbar: nur Jahr und Monat, wenn mehrere Tage möglich sind. Ist eine Lesung deutlich wahrscheinlicher, volles Datum und Eintrag in Unsicher.
- Totgeburt ohne Begräbnistag: Datum_Begraebnis leer, „Begr. Spalte leer“. „Bei der Geburt“ als Krankheit bei leerem Alter ist noch keine Totgeburt.
- Ältere Lesungen, am Bild zu vergleichen: 108-02 „Tappe?“ wohl „Lappe“ (110-02, 113-04), 108-05 „Östing?“ wohl „Önting“ (111-06), 106-06 „Harding?“ wohl „Haddick“ (116-02). „Teigeler?“ (085-08) ist durch 113-01 gestützt.
- Lantermann steht auf den Bildern 112, 116 und 117 deutlich mit n.
- Speckbraucks Witwe heißt in 110-11 „Hannacker?“, in 117-03 „Phlipps“: Widerspruch, nicht angleichen.

### Festlegungen aus den Bildern 118–123 (Mai 1852–Januar 1854, Buchende)
- Uneheliches Kind, beide Eltern genannt („Brautleute“, 120-06): beide ins Feld Eltern, Familienname wie im Buch unterstrichen.
- Bild 123 ist ein moderner Vermerk zu Textverlust im Falz, keine Buchseite.
- Gestützte ältere Lesungen: „Rülling“ (102-07) durch 120-01, „Lappe“ (108-02) durch 120-07, „Prior“ (070-02) durch 119-04.
- KB009 ist damit vollständig erfasst: 1756 Sterbefälle.

## ZR001 Geburtsurkunden 1809
- Zivilstandsregister, geführt von Pastor F. J. Brandeburg, deutsch, Fließtext, etwa eine Urkunde je Bild. Eine Urkunde läuft oft über zwei Seiten oder auf das nächste Bild. Bild 1: Eröffnungsvermerk des Richters. Bilder 28/29: Register der Knaben (16) und Mädchen (12) mit laufender Nummer. Leere Seiten am Schluss.
- Erfassung als Taufen. Eine Taufe ist nicht genannt: Datum_ISO ist der **Tag der Geburt**. Bemerkung beginnt „Nr. N/1809; geb. T.M.JJJJ Uhrzeit; Geburtsurkunde, Taufe nicht genannt; angezeigt T.M.JJJJ Uhrzeit“.
- Die Nummer steht nur im Register am Schluss. Zuordnung über Name und Reihenfolge prüfen.
- Anzeigende ist meist die Hebamme. Sie und die zwei Zeugen sind keine Paten: Patenfelder leer, Namen mit Alter, Stand und Ort wörtlich in die Bemerkung. Alter und Beiname der Hebamme nur bei Abweichung wiederholen.
- Mutter mit Geburtsnamen in Mutter_NN, Beinamen („genannt …“) dazu. Stand und Wohnort des Vaters in Vater_Ort_Hof bzw. in die Bemerkung wie bei KB003_1.
- Unterschriften und Handzeichen kurz in die Bemerkung.

### Festlegungen aus den Bildern 1–15 (Nr. 1–16)
- Seite nach Blattzahl: Vorderseite „5“, Rückseite „4a“. Eine Urkunde trägt die Seite, auf der sie beginnt.
- Läuft die Urkunde auf der rechten Seite desselben Bildes weiter: nur Vermerk in der Bemerkung. Eine `!`-Zeile „Fortsetzung“ gibt es nur auf einem anderen Bild.
- Mutter „X genannt Y“: ganz in Mutter_NN, Feld in Unsicher. Ob Y Geburtsname oder Beiname ist, sagt die Urkunde nicht.
- Vater nicht genannt: Vaterfelder leer, Ort der Mutter in Vater_Ort_Hof mit Vermerk. Nur „der Vater“ ohne Namen (001-01): Familienname von Mutter und Kind, `Vater_Vorname` und `Vater_Nachname` in Unsicher.
- Wohnort nur im Register am Schluss: eintragen, `Vater_Ort_Hof` in Unsicher, Vermerk.
- Zwischen Bild 3 und 4 fehlt die Aufnahme mit Urkunde Nr. 4. Dieselbe Geburt steht in ZR002 auf Bild 4: Anna Maria Elisabeth Pill, Sinsen, geb. 30.4.1809. Sie wird mit der Zweitschrift ZR002 erfasst.

### Festlegungen aus den Bildern 16–30 (Nr. 17–28, Register)
- Register am Schluss: Überschrift, jede Zeile und Schlussvermerk als `!`-Zeilen, Nummer als „N. x“ ohne Jahr, mit ID der Urkunde und Abweichung.
- Vater „X genannt Y“: ganz in Vater_Nachname.
- Mutter ausdrücklich unverheiratet: Vaterfelder leer, auch wenn „der Vater“ die Namen beigelegt haben soll (027-01).
- ZR001 ist damit bis auf Nr. 4 vollständig: 27 von 28 Urkunden.

## ZR003 (1810) und ZR005 (1811) Geburtsurkunden
- Aufbau, Schreiber und Festlegungen wie ZR001. Meist zwei Urkunden je Bild, auf jeder Seite eine. Eröffnungsvermerk von anderer Hand auf dem ersten Blatt.
- Nummern aus dem Register am Schluss oder vom Rand. Gibt es keine, Nummer nicht selbst vergeben, sondern „ohne Nummer“ in die Bemerkung.

### Festlegungen aus ZR003 (1810)
- 34 Urkunden, 35 Kinder, kein Register. Kein Bild zeigt Blatt 18 Rückseite und Blatt 19 Vorderseite. Dieselbe Stelle fehlt in ZR004, auch dort ist die Urkunde vom 28.12.1810 die letzte.
- Zwillinge in einer Urkunde: zwei Einträge mit gegenseitigem Verweis. Kind ohne Namen (015-02, auch in ZR004 ohne Namen): Eintrag mit leerem Kind_Vorname, Feld in Unsicher.
- Ort nur als Randvermerk: in Vater_Ort_Hof, Wortlaut in die Bemerkung.
- „X v. Y“ wörtlich in das Namensfeld, die Auflösung von „v.“ (wohl vulgo) in die Bemerkung.
- Mutter „X genannt Y“: Y ist nach mehreren Belegen meist ihr Geburtsname. ZR001-001-01 sagt „Ossenkamp gebohren Zumbrinck“, ZR003-019-02 „Ossenkamp genannt Zumbrinck“. Der Index von ZR005 nennt Adolphina Schulte, Gertrud Müller und Anna Catharina Kalfhaus, die in ZR001 „Koop genannt Schulte“, „Albrinck genannt Müller“ und „Tigges genannt Kalfus?“ heißen. Der Wortlaut bleibt im Feld, wie in den Horneburger Büchern. Beim Verknüpfen zählen beide Namensteile. Steht vor „genannt“ der Familienname des Mannes, ist Y als ihr Geburtsname zu prüfen.

### Hinweise zu ZR005 (1811)
- Bis zum 4. März 1811 Urkunden von Pastor Brandeburg wie 1810. Ab der Urkunde vom 16. April 1811 führt die Mairie Recklinghausen das Register: andere Hände, der Vater zeigt selbst an, mehrere Unterschriften.
- Bilder 14 und 15: alphabetischer Index mit Kind, beiden Eltern, Tag der Urkunde und Blatt. Er nennt die Mütter mit eigenem Familiennamen. Steht dieser nicht in der Urkunde, nur in die Bemerkung.
- Mutter in den späteren Urkunden nur mit einem Namen: diesen eintragen.

### Festlegungen aus ZR005
- Vollständig nach dem Index: 22 Urkunden, 22 Kinder. Der Index nennt bei allen fünf Müttern „X genannt Y“ den Namen Y.
- Vater „X geborner Y“ ganz in Vater_Nachname. Kind, das gleich nach der Geburt starb und keinen Namen hat (012-01): Eintrag mit leerem Vornamen, keine `!`-Zeile.

## ZR007 (1809) und ZR011 (1810) Trauungen
- Erfassung als Heiraten in `oer/agenten/heiraten/`. Zivile Trauungsurkunden von Pastor Brandeburg vor der „hiesigen Zivilstandes Behörde“, Fließtext, je Seite eine Urkunde, der Schluss oft auf der nächsten Seite.
- Datum_ISO ist der Tag der Trauung, Uhrzeit in die Bemerkung. Fehlt eine Nummer: „ohne Nummer“.
- Alter in Jahren, Monaten und Tagen, Stand, Wohnort und Witwenstand vollständig. Eltern mit Stand, Ort und „verlebt“ in Br_Eltern und Braut_Eltern. Das Geburtsdatum nicht ausrechnen.
- Meist vier Zeugen mit „verwandt“ oder „nicht verwandt“: drei in die Zeugenfelder, den vierten und die Verwandtschaft in die Bemerkung.
- Vermerk über das Proklamationsregister (Seite) und fehlenden Einspruch in die Bemerkung. Randeinschübe an ihre Stelle im Text setzen und vermerken.

### Festlegungen aus ZR007 und ZR011
- Entlassung zur Trauung an einen anderen Ort (ZR007-005-01, 009-01, ZR011-003-01): nummerierte `!`-Zeile „Entlassung nach …“ mit vollem Wortlaut, keine Heirat, auch wenn „getraut“ dasteht.
- Zwei Daten in einer Urkunde (ZR011-003-02): Datum_ISO ist der Tag, der ausdrücklich bei der Trauung steht, `Datum` in Unsicher, beide in Datum_Quelle.
- Fehlt ein Vorname, bleibt das Feld leer. Nicht aus Zeugen oder Geburtsurkunden ergänzen.

## ZR016 (1809), ZR018 (1810) und ZR020 (1811) Sterbeurkunden
- Erfassung als Sterbefälle in `oer/agenten/sterbefaelle/`. Fließtext, meist je Seite eine Urkunde von Pastor Brandeburg. Es zeigen zwei Nachbarn oder der vereidigte Bauerbote mit zwei Zeugen an.
- Datum_Tod mit Uhrzeit in der Bemerkung. Ein Begräbnis nennt die Urkunde nicht: Datum_Begraebnis leer. Bemerkung beginnt „Sterbeurkunde, Begräbnis nicht genannt; angezeigt T.M.JJJJ“.
- Geburtsjahr, Geburtsort und Angaben zu Vater und Mutter („längstens verstorben“, „noch wohnhaft“) vollständig. Alter nur eintragen, wenn es dasteht, nicht ausrechnen.
- Derselbe Tote steht meist auch in KB009. Stimmen Name und Todestag, kommt „auch OER_KB009-BBB-NN“ in die Bemerkung des ZR-Eintrags, mit kurzer Angabe der Abweichungen. Bei anderem Tag oder deutlich anderem Namen „vielleicht OER_KB009-…“ und melden. KB009 bleibt unverändert und ist der Haupteintrag.
- Register am Schluss von ZR016 wie bei ZR001 erfassen.

### Festlegungen aus ZR016 und ZR018
- Die Nummern im Register von ZR016 sind Blattzahlen. Urkunden daher „ohne Nummer“.
- Steht das Alter oder der Wohnort nur im Register: eintragen, Feld in Unsicher, Vermerk. Nennt die Urkunde nur Geburtsangaben, bleibt das Alter leer.
- Todestag ohne Monat: Monat nach dem Tag der Anzeige, Vermerk. Kein Todestag: Datum_Tod leer.
- Kind ohne Namen: Wortlaut in VN, Name des Vaters in NN, „totgeboren“ nur, wenn es dasteht.
- In ZR016 fehlt die Aufnahme zwischen Bild 2 und 3 (Blatt 2 Rückseite, Blatt 3 Vorderseite) mit Anna Maria Wilms und Theodor Breuer. Beide stehen in KB009 (029-09, 029-10).
- 1809 und 1810 stehen alle 36 Toten auch in KB009. Sechs mit abweichendem Tag tragen „vielleicht“ und warten auf Entscheidung.

### Hinweise zu ZR013 Trauungen 1811
- Zwei Trauungen vor dem Maire Joseph Wulff in Recklinghausen am 20. November 1811, je über drei bis vier Seiten, dazu Schlussvermerk und Index. Vorgelegte Urkunden (Geburts- und Sterbescheine), Einwilligung der Eltern, Aufgebotstage und Unterschriften vollständig in die Bemerkung.

### Festlegungen aus ZR020 und ZR013
- 1811 führt Pastor Brandeburg das Sterberegister bis 17. März, ab 9. Mai der Maire Joseph Wulff in Recklinghausen.
- Liegt die Todesstunde nach der Anzeige: Datum nach Wortlaut, Widerspruch in die Bemerkung.
- Alle 15 Toten von 1811 stehen auch in KB009, vier mit „vielleicht“ (005-01, 005-02, 006-01, 008-01).

## LA873_1, LA873_2, LA873_3 Landesarchiv P 7 Nr. 873 (1815–1874)
- Jährliche Abschriften für das Gericht, je Jahr Geborene, Getraute, Gestorbene. Die Bildnummer ist die Nummer im DFG-Viewer, sie zählt durch alle drei Teile. Ab Bild 99 ist sie um 1, ab Bild 374 um 2 höher als die Nummer im Dateinamen des Archivs, weil es zwei Zusatzaufnahmen (098b, 372b) gibt. In jedem Teil fehlen deshalb Nummern, das ist kein Fehler. Kennung z. B. `OER_LA873_1-002-01`.
- Bilder laden: `python3 oer/bilder_laden.py LA873_1 2`. `paket.py` lädt sie auch selbst.
- Reihenfolge: LA873_1, dann LA873_2, dann LA873_3 ab Bild 398 (1854). Die Sterbefälle davor stehen in KB009 und werden vorerst nicht erfasst.
- Deckblätter und leere Seiten je als `!`-Zeile, dazu Beglaubigungen am Jahresende (Datum, Pfarrer).
- Laufende Nummer als „Nr. x/Jahr“ in die Bemerkung. Fehlt die Nummernspalte (1817, 1818), nichts ergänzen.
- KB_Seite: Eine Seitenzählung ist oft nicht vorhanden, dann `li` und `re` wie bei anderen Bildern ohne Zählung.
- Eine Zeile geht über beide Seiten. Ausschnitt über die ganze Breite, Bildkopf `#…|0|1`.
- Taufen: Datum_ISO ist der Tauftag. Geburtstag, Stunde und ehelich/unehelich in die Bemerkung, der Beruf des Vaters ebenso. Vor 1817 steht beim Geburtstag kein Monat: nach dem Tauftag ergänzen und vermerken. Passt der Geburtstag nicht zur Taufe (1815 Nr. 2: geboren am 12., getauft am 11.), Wortlaut behalten und Widerspruch vermerken.
- „do“, „dito“ und Gänsefüßchen nur bei eindeutigem Bezug auflösen.
- 1817 und 1818 lateinisch und ohne Vordruck, mit weniger Angaben. Ab 1819 wieder Tabelle.
- Kinder ohne Namen, Totgeburten und gleich nach der Geburt Gestorbene: als Eintrag, wenn sie eine Zeile mit Nummer und Eltern haben (Kind_Vorname im Wortlaut), sonst `!`-Zeile.
- Spätere Vermerke, Anerkennungen und eingelegte Zettel wörtlich in die Bemerkung oder als `!`-Zeile. Bild 147 ist ein Zettel zu einer Anerkennung.

### Festlegungen aus LA873_1 Bilder 1–49 (1815–1820)
- 1817 nennt nur ein Datum je Kind: als Tauftag eintragen, Vermerk „Geburtstag nicht genannt“. 1818 Wiederholungszeichen beim Tauftag = Geburtstag.
- Kein Tauftag: Geburtstag eintragen, Datum_ISO in Unsicher, Vermerk.
- Zwillinge in einer Zeile: zwei Einträge mit Verweis. „Parentes iidem“: Eltern aus dem vorigen Eintrag übernehmen und vermerken.
- Namenloses Kind mit eigener Nummer: Eintrag, Datum = Geburtstag. Ohne Nummer: `!`-Zeile.
- „v“ und „s“ zwischen zwei Familiennamen (vulgo, sive) wörtlich ins Feld, Deutung nur in die Bemerkung.
- „X geborne Y“ bei der Mutter: Y ins Feld, Wortlaut in die Bemerkung.
- „W. H. P.“ ab 1819 ist Wilhelm Hemming, Pastor.

### Festlegungen aus LA873_1 Bilder 57–112 (1821–1825)
- Taufe erst im Januar des Folgejahres: Nummer im Geburtsjahr, Datum_ISO im neuen Jahr, Vermerk.
- Tauftag in Worten und Ziffern verschieden: der Wert, der zu Geburtstag und Reihenfolge passt, Datum_ISO in Unsicher, beide in die Bemerkung.
- Vertretene Paten: der eigentliche Pate ins Feld, die Vertretung in die Bemerkung.
- „X genannt Y geborne Z“ bei Patinnen: ganzer Wortlaut im Patenfeld.

### Hinweise zu LA873_1 ab 1826
- Ab etwa 1830 gibt es eine Spalte Bemerkungen, oft mit dem Todestag des Kindes: wörtlich in die Bemerkung, Beginn „Randvermerk:“.
- Nummern können außer der Reihe stehen oder „0“ lauten (namenlose oder totgeborene Kinder): Wortlaut behalten, `--luecke` mit Begründung. „0“ gilt als ohne Nummer.
- Durchgestrichene Namen: gültige Fassung ins Feld, gestrichene in die Bemerkung.

### Festlegungen aus LA873_1 Bilder 115–170 (1826–1832)
- „X pro Y“ oder „X für Y“ bei Paten: Y ins Feld, X als Vertretung in die Bemerkung.
- „geb.“ bei männlichen Paten wörtlich, Vermerk „vermutlich Hofname“.
- „Derselbe“ und „Dieselbe“ bei Zwillingen: Eltern übernehmen, vermerken, Zwillinge gegenseitig verweisen.
- Uneheliche Kinder: Wohnort der Mutter in Vater_Ort_Hof mit Vermerk.
- Steht beim Kind der Familienname: „Kind im Buch „…““ in die Bemerkung.
- Randvermerk zum Tod gegen KB009: Abweichung nur vermerken, nicht angleichen.
- n und u sind in der Hand von Pfarrer Vethacke oft gleich (Rensing/Reusing, Önting/Öuting). Eine Entscheidung nur nach deutlichen Stellen, sonst `?`.

### Festlegungen aus LA873_1 Bilder 177–229 (1833–1838)
- Nach „pro“ lateinisch gebeugte Vornamen (Wilhelmo, Georgio) so im Patenfeld lassen, mit Vermerk.
- Vier Paten in zwei Paaren: Pate1 bis Pate3 füllen, den vierten in die Bemerkung.
- Totgeborene Kinder mit Nummer: Datum ist der Geburtstag, Datum_ISO in Unsicher, „totgeboren, kein Tauftag“ in die Bemerkung.
- Langes ſ mit s als `ss` schreiben (Bussmann, Muss, Plessen), deutliches ß als `ß`.
- „Rensing“ steht 1838 (228-10) und „Önting“ 1833 (179-05) deutlich. Ältere Stellen mit `?` bleiben, bis Jörg entscheidet.

### Festlegungen aus LA873_1 Bilder 236–296 (1839–1844)
- „testes“ unter den Paten: nur in die Bemerkung („Zeugen …“), nicht als Paten.
- Durch spätere Heirat legitimierte Kinder: „unehelich“ bleibt, der Vermerk wörtlich in die Bemerkung.
- Notgetaufte namenlose Kinder: Tauftag aus der Spalte, Hebamme in die Bemerkung. Fehlt der Tag, gilt der Geburtstag mit Datum_ISO in Unsicher.
- Der Jahrgang 1843 ist eine Abschrift vom 1. März 1853. Lesefehler des Abschreibers sind möglich, „verstorben“ beim Vater kann den Stand von 1853 meinen: nur vermerken.
- Der Zettel auf Bild 147 gehört zu 238-10 (1839). Lose Zettel können an falscher Stelle liegen.

### Festlegungen aus LA873_1 Bilder 303–356 (1845–1850)
- Tauftag nur teilweise lesbar: Datum_ISO als JJJJ-MM, in Unsicher vermerken.
- Tauftag mit offenbar falschem Monat: Datum_ISO nach Geburtstag und Reihenfolge, Wortlaut in Datum_Quelle, beides vermerken.
- Verdeckte oder ausgerissene Namen mit `…`. Aus anderen Jahrgängen nicht ergänzen, höchstens in der Bemerkung darauf verweisen.
- „posthuma“ (nach dem Tod des Vaters geboren) wörtlich in die Bemerkung.
- 1847 schreibt eine feine Hand n und u verschieden: „Reusing gnt Timpert“ (326-02) und „Rensing“ (325-01). Es können zwei Namen sein. Nichts angleichen.

### Festlegungen aus LA873_1 Bilder 361–413 (1851–1856)
- Ganz durchgestrichener Eintrag, der später gültig wiederkehrt: `!`-Zeile ohne „Nr. x/Jahr“, mit ID des gültigen Eintrags.
- Unehelich, aber ein Mann steht ohne weiteren Vermerk in der Spalte Vater: eintragen und vermerken.
- Tauftag vor dem Geburtstag ohne erkennbaren Fehler: Tauftag des Buches als Datum_ISO, in Unsicher, beide Tage in die Bemerkung.
- Taufende, die nicht Pfarrer sind (Vikar, Kaplan, Pater, Hebamme, Nachbarin), wörtlich in die Bemerkung.

### Festlegungen aus LA873_1 Bilder 418–472 (1857–1862)
- „X pro Y“ oder „X für Y“ bei den Paten: Y (der eigentliche Pate) ins Patenfeld, X mit Wortlaut in die Bemerkung. Fehlt bei Y der Vorname, nichts ergänzen.
- „X pro patre“ oder „pro matre“: X vertritt den genannten Paten ebenso.
- Geburtsmonat offenbar verschrieben: Wortlaut als Geburtstag stehen lassen, Vermutung in die Bemerkung, „Bemerkung“ in Unsicher.
- Todestage in der Spalte Bemerkungen als „Randvermerk:“ übernehmen. Ebenso spätere Zusätze zu Heirat und Tod mit Registernummer, vollständig im Wortlaut.
- Totgeborene mit Nummer sind normale Einträge, Datum_ISO ist der Geburtstag.
- Stehen Nummern in vertauschter Folge, die Nummern des Buches behalten und mit `--luecke` belegen.

### Festlegungen aus LA873_1 Bilder 479–531 (1863–1868)
- Nottaufe mit späterer Ergänzung durch den Pfarrer („supplevit“, „complevit“): Datum_ISO ist der Tag der Nottaufe, Taufende die Hebamme, Tag und Wortlaut der Ergänzung in die Bemerkung.
- „X, dafür Y“ bei den Paten: X ins Patenfeld, Y als Vertreter in die Bemerkung. „X für“ ohne weiteren Namen: Patenfeld leer, Wortlaut in die Bemerkung.
- „patrini in Cathechismo“ und „Patronin Catechismo“: Namen ins Patenfeld, Zusatz in die Bemerkung.
- Spalte ehelich oder unehelich leer und kein Vater: beides leer lassen und vermerken, nicht als sicher unehelich einstufen.

### Festlegungen aus LA873_1 Bilder 538–597 (1869–1874)
- Tauftag „resp.“ mit zwei Tagen: erster Tag als Datum_ISO, in Unsicher, Wortlaut in Datum_Quelle.
- Tag in Wort und Ziffer verschieden: der Wert, der zum Tauftag passt, beide in die Bemerkung.
- „X gnt Y jetzt Z“ beim Vater: ganzer Wortlaut in Vater_Nachname. Zweiter Rufname in Klammern: in runden Klammern in Mutter_Vorname.
- Die Taufen enden im September 1874, beglaubigt am 19. November 1874. LA873_1 ist damit vollständig (1944 Taufen).

### Hinweise zu LA873_2 (Heiraten 1815–1874)
- Je Zeile eine Heirat über beide Seiten: Bräutigam mit Stand und Wohnort, dessen Eltern, Alter, Einwilligung der Eltern, frühere Ehe, dann dasselbe für die Braut, Tag der Trauung, Pfarrer und Zeugen.
- Datum_ISO ist der Tag der Trauung. Stand, Wohnort und Alter in Br_Herkunft_Stand und Braut_Herkunft_Stand, Eltern mit Stand, Wohnort und Vermerk „tot“ in Br_Eltern und Braut_Eltern.
- Frühere Ehe und Name des verstorbenen Ehepartners in Witwenstand, Wortlaut in die Bemerkung. Einwilligung, Dimissoriale, Dispens und Aufgebote in die Bemerkung.
- „Witwe X geborne Y“: Braut_NN im Wortlaut, Feld in Unsicher nur, wenn unklar ist, welcher Name der Geburtsname ist.
- 1817 und 1818 lateinisch und ohne Nummern. „Cessat“ bei Monaten und Spalten heißt „entfällt“. 1829 und 1850 fehlen im Band.
- Dimissoriale ohne Trauung in Oer: nummerierte `!`-Zeile wie in KB003_2.

### Festlegungen aus LA873_2 Bilder 8–139 (1815–1828)
- 1815 beginnt mit Nr. 6, Nr. 1–5 fehlen in den Aufnahmen. 1817 steht nur ein Auszug mit zwei Heiraten, 1818 beginnt im April.
- „war Ackersmann“ ohne Todesvermerk ist kein „tot“, nur den Wortlaut übernehmen.
- „aus X“ nach zwei Zeugen: beiden zuschreiben und vermerken, wenn der Satzbau nicht klar nur den zweiten meint.
- Uneheliche Braut oder unehelicher Bräutigam: nur die genannten Eltern eintragen, „illegitimus“ in die Bemerkung.
- Fehlt im Buch ein Name (042-01 Braut), Feld leer, in Unsicher, nichts aus anderen Büchern ergänzen.
- Frühere Ehe im selben Band: ID der früheren Heirat in die Bemerkung („frühere Ehe OER_…“), wenn Name und Umstände klar passen, sonst „vielleicht“.

### Festlegungen aus LA873_2 Bilder 152–278 (1830–1842)
- „Eltern todt“, „Vater todt“ in der Spalte der Einwilligung: „(tot)“ bei den Eltern, Wortlaut in die Bemerkung.
- „X geb. Y“ beim Vater: wörtlich ins Elternfeld, vermutlich Geburtsname vor der Übernahme des Hofnamens, Vermerk.
- „Wittwe X geb. Y“ bei der Braut: Braut_NN „Y Witwe X“, Wortlaut in die Bemerkung. Steht der Geburtsname zuerst („Y, Wittwe Henrich X“), so übernehmen.
- Unmögliche Altersangabe (18 Monate) unverändert übernehmen, Feld in Unsicher.
- Alter und Einwilligung in vertauschten Spalten: richtig zuordnen und vermerken.
- Wohnort oder Stand nicht genannt: nur das Alter eintragen, nichts ergänzen.
- Nur „die Mutter X“ genannt: so ins Elternfeld. „wohl unehelich, nur die Mutter genannt“ in die Bemerkung, „unehelich“ ohne „wohl“ nur, wenn es im Buch steht.
- 1843 ist eine Abschrift vom 1. März 1853. 1846 steht Nr. 6 im Buch vor Nr. 5.

### Festlegungen aus LA873_2 Bilder 365–474 (1851–1862)
- Name von Braut und Vater verschieden geschrieben (Oberhach/Oberhag): beide wörtlich, Vermerk.
- Als Witwe bezeichnet, in der Spalte aber „unverehelicht“: als Witwe führen, Widerspruch vermerken.
- Im Buch freigelassener Name: `…` oder leeres Feld, Feld in Unsicher, „im Buch freigelassen“ in die Bemerkung.
- Anderer Trauender als der Pfarrer: „getraut von …“ wörtlich in die Bemerkung, Verwandtschaft (frater sponsi, avunculus) mit Übersetzung.
- „conversa“ (übergetreten), Dispens, Auswanderung und ähnliche Zusätze wörtlich in die Bemerkung.
- Tod der Eltern steht nur in der Spalte der Einwilligung, nicht beim Namen.

### Festlegungen aus LA873_2 Bilder 483–600 (1863–1874)
- Name im Falz oder am Rand abgerissen: nur das Sichtbare und `…`, Feld in Unsicher. Den Rest nicht aus der Taufe ergänzen, sondern in der Bemerkung nennen (524-04 „Maria Anton…“).
- Nur die Väter genannt (1863, 1868, 1869): nur diese eintragen. „Eltern todt“ dann nur beim Vater als (tot).
- 1871 andere Hand in lateinischer Schulschrift, die 7 sieht wie eine 9 aus.
- 1869 steht Nr. 8 vor Nr. 7. LA873_2 ist vollständig erfasst.

### Hinweise zu LA873_3 (Sterbefälle ab 1854)
- Tabelle wie KB009, eine Zeile über beide Seiten: Nummer, Name, Stand, Alter (Jahre, Monate, Tage), Hinterbliebene, Tag und Stunde des Todes, Krankheit, Arzt, Tag der Beerdigung, Ort. Felder und Bemerkung wie bei KB009 (Festlegungen dort).
- 1854 Nr. 1–3 stehen auch in KB009 (121-09, 121-10, 122-01): vollständig nach dem eigenen Wortlaut erfassen, „auch OER_KB009-…“ mit den Abweichungen in die Bemerkung. KB009 nicht ändern.
- Ab 1857 steht beim Kind oft nur der Vorname, der Familienname steht beim Vater: NN vom Vater übernehmen und vermerken.
- „X geb. Y“ bei einem Mann (1854 Nr. 8, 1859 Nr. 5): Wortlaut ins Namensfeld, vermutlich Geburtsname vor der Übernahme des Hofnamens.
- Totgeborene mit eigener Nummer sind Einträge. Fehlen Tage, Feld leer und Vermerk.

#### Festlegungen 1854–1859 (LA873_3, Bilder 398–448)
- 1855 bis 1859 steht beim Kind meist nur der Vater: Eltern = Vater, „Mutter nicht genannt“ in die Bemerkung.
- Totgeburt ohne Todestag: `Datum_Tod` leer, Geburtstag aus LA873_1 nur mit ID in die Bemerkung. „Gleich nach der Geburt gestorben“ ist keine Totgeburt.
- „Wwe X, jetzt Ehefrau Y“ als Elternangabe: Wortlaut ins Feld Eltern.
- Zusätze wie „arm“ und „zuletzt ohne Arzt“ wörtlich in die Bemerkung.
- Beglaubigung mit offenbar falschem Jahr (1856 statt 1857): gemeintes Datum in `Datum_ISO`, Feld in Unsicher, Wortlaut in die Bemerkung.
- Zweite Lesung am Bild auch für Umschläge und Schreiben.
- Familie Christopher Rensing gnt Timpert, Rademacher in Sinsen (Frauen Anna Maria Timpert und Francisca Vortmann, Kinder und Enkel): Jörg hat „Rensing“ festgelegt (12/2026). Bei dieser Familie „Rensing“ eintragen, eine andere Lesung in die Bemerkung. Für andere Personen gilt weiter das Bild.

#### Festlegungen 1860–1865 (LA873_3, Bilder 455–508)
- Offensichtlich falscher Begräbnismonat: gemeintes Datum in `Datum_Begraebnis`, Feld in Unsicher, Wortlaut in `Datum_Quelle` und Bemerkung.
- Begräbnis im Folgejahr: im ISO-Feld das Jahr des Begräbnisses.
- Vater ausdrücklich Witwer: „(Wittwer)“ hinter dem Beruf im Feld Eltern.
- „jetzige Ehefrau des …“ bei der Mutter: Wortlaut in Eltern, NN von der Mutter.
- Schreibfehler des Buchs stehen lassen und vermerken. Stehen Nummern vertauscht, Nummern des Buchs behalten und mit `--luecke` belegen.
- Beglaubigung ohne Tag: `Datum_ISO` nur Jahr und Monat.
- Weicht der Vorname bei Taufe und Tod ab, beide Lesungen stehen lassen, „wohl das Kind aus …“ in die Bemerkung (496-01 Maria Angela, Taufe 482-09 Maria Augusta, beide am Bild bestätigt).

#### Festlegungen 1866–1871 (LA873_3, Bilder 515–568)
- Ab 1870 steht bei Ehefrauen oft der Geburtsname in der Namensspalte und der Ehename beim Stand („Ehefrau X“): NN = Name der Namensspalte, „Ehefrau X“ in Stand_Beruf_Ort, Vermerk in die Bemerkung. Bis 1869 lautet NN „X geb. Y“. Bei Auswertungen beides beachten.
- Schräge Linien in der Spalte Hinterbliebene ordnen linke und rechte Seite einander zu, wenn die rechte Seite verrutscht ist (567, Nr. 17–22, am Bild bestätigt). Mit Geburt + Alter = Todestag gegenprüfen und je Eintrag vermerken.
- „gnt“ vor einem Rufnamen gehört ins Feld VN.
- Kind einer Witwe: Eltern = Wortlaut zur Mutter, NN = ihr Ehename.
- Vater nur in der Spalte Hinterbliebene genannt: ins Feld Eltern, Vermerk.
- Tag in Wort und Ziffer verschieden: der zum Begräbnis passende Wert, Feld in Unsicher, beide in die Bemerkung.

#### Festlegungen 1872–1874 (LA873_3, Bilder 575–604, Teil vollständig)
- „Wittwe“ mit vollem Namen des Mannes: Ehepartner eintragen. Nur Familienname („Wittwe Kühler“) oder zweimal verwitwet: Ehepartner leer, Wortlaut in Stand_Beruf_Ort.
- Todestag nicht zwischen zwei Tagen zu entscheiden: `Datum_Tod` nur Jahr und Monat, beide Tage in `Datum_Quelle`.
- „todtgebornes“ gestrichen und durch „gleich gestorben“ ersetzt: keine Totgeburt.
- 602-01 (Kind Feiertag, Tod 27.1.1874) und Taufe LA873_1-593-05 (geb. 29.1.1874): Widerspruch steht so im Buch, beide Bilder geprüft.

## Zweitschriften der Zivilstandsregister (ZR002, ZR004, ZR006, ZR008, ZR012, ZR017, ZR019)
- Voll erfassen nach denselben Festlegungen wie die erste Ausfertigung (ZR001, ZR003, ZR005, ZR007, ZR013, ZR016, ZR018).
- Unabhängig lesen: Rohdateien und CSV-Zeilen der ersten Ausfertigung beim Lesen nicht öffnen. Der Abgleich folgt in einem eigenen Schritt.
- Bemerkung beginnt wie bei der ersten Ausfertigung, nach der Nummer kommt „Zweitschrift“.
- Register und Index am Schluss als `!`-Zeilen. Leere Seiten ebenso.

## Orte
Dorf Oer, Alten Oer, Siepen, Sinsen, Rapen und Steinrapen, Groß- und Klein-Erkenschwick, Esel, Leusing?, Speckhorn, Börste.
