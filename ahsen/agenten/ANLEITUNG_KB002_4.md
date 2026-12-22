# Ahsen KB002_4, Sterbefälle 1739–1781

Teil des Mischbuchs KB002, 21 Bilder. Ergänzt `AGENTS.md` und `erfassung/README.md`. Für Felder und Sonderfälle gilt `ANLEITUNG_KB008.md` entsprechend, dieses Buch ist der Vorgänger.

## Aufbau
- Schmales Hochformat, je Bild zwei Seiten. Lateinisch, ohne Vordruck und Nummern. Jahr als Überschrift.
- Bild 2 links gehört noch zu den Erstkommunionen (KB002_2, 1833–1836): nicht erfassen, eine `!`-Zeile. Die Sterbefälle beginnen rechts (Seite 1) mit Pastor Drian.
- Anfangs kurze Listen: „sepulti sunt sequentes“ und darunter Tag und Name. Das Datum ist dann der Begräbnistag: Datum_Begraebnis füllen, Datum_Tod leer. Nur bei „obiit“ ist es der Todestag.
- Datum_Quelle bei solchen Listen: „Begr. 12 April“, Buchform beibehalten.
- Monate 7br, 8br, 9br, xbr = September, Oktober, November, Dezember.
- Der Tag steht mal vor, mal hinter dem Namen (1742, 1743, 1745). Zuordnung an der ganzen Jahresliste prüfen, nicht Zeile für Zeile annehmen. Bleibt sie offen, `?` und Unsicher.
- Namen ohne eigenes Datum (z. B. 1746): Datum leer, nur das Jahr als ISO-Datum, Hinweis in der Bemerkung. Kein Datum aus den Nachbarn erschließen.
- Durchgestrichene Einträge als `!`-Zeile „Gestrichen“. Stehen sie an anderer Stelle neu (1745), auf die ID verweisen.
- Verbesserungen im Namen: gültige Fassung ins Feld, Gestrichenes in die Bemerkung.
- Geschlecht nach dem Vornamen oder sepultus/sepulta.

## Überschneidung mit KB008
Die Jahre 1779–1781 (Bild 20 rechts und Bild 21) stehen auch in KB008. Sie werden trotzdem voll erfasst, wie bei den Taufbüchern (Jörg 12/2026). Die Zusammenführung folgt später per Skript.
- Nur eintragen, was in KB002_4 steht. Nichts aus KB008 übernehmen und KB008 nicht ändern.
- Abweichungen zu KB008 und dort im Falz fehlende Tage nur im Bericht melden, mit beiden IDs.

## Lesen
- Lange s, C und S sowie T und F sind leicht zu verwechseln. Namen mit `ahsen/taufen_ahsen.csv` (KB001) und `ahsen/heiraten_ahsen.csv` derselben Jahre vergleichen, abweichende Schreibweisen nicht übernehmen.
- Fimpeler/Timpeler (z. B. 1746) wie in KB008: großer Anfangsbuchstabe bleibt `?`.

## Ergänzungen aus den Bildern 1–6
- Ab 1753 (Bild 5) ausführliche Einträge mit Todesstunde. Das Datum am Anfang gehört zum Tod („obiit“, „defunctus“), „sepultus“ am Schluss zum Begräbnis. Beginnt der Eintrag mit „sepultus est“, steht der Todestag weiter hinten.
- Die 1 ist oft nur ein langer Schrägstrich vor der nächsten Ziffer („/5ta“ = 15ta). Tod und Begräbnis gegeneinander prüfen.
- Der erste Schreiber beginnt Namen oft klein: groß schreiben, ohne Hinweis bei jedem Eintrag.
- „Jois“, „Joes“ wie geschrieben. „eodem dato“ übernimmt das Datum des vorigen Eintrags, mit Verweis auf dessen ID.
- Hat ein ganzes Jahr keine Überschrift und keine Einträge, das melden. Zwischen dem 22.11.1750 und dem 1.5.1752 steht nichts.

## Ergänzungen aus den Bildern 7–12
- Ab Bild 10 Hand von Pastor Tremblau (Antritt 15.10.1758), dieselbe Hand wie am Anfang von KB008.
- „circiter“ mit Tag oder eine Todesnacht über zwei Tage: ISO-Datum nur Jahr und Monat, Wortlaut in Datum_Quelle, Hinweis in der Bemerkung. Kein Eintrag unter Unsicher, denn die Lesung ist sicher.
- Sammeleinträge namenloser Kinder: je Kind eine Zeile, VN „infans“, gegenseitig verweisen. Ohne Datum nur das Jahr.
- Begräbnis ohne Tag: Feld leer, Hinweis in der Bemerkung.
- Unmögliche Tage („39na Jan.“) wörtlich in Datum_Quelle, ISO-Datum nur Jahr und Monat, vermutete Lesung in der Bemerkung.
- Nachträge zu früheren Jahren unter dem Jahr erfassen, das der Eintrag nennt, Verweiszeichen in der Bemerkung.
- Schreibt das Buch ein offenbar falsches Jahr (007-08), gilt das Jahr des Buches, der Zweifel kommt in die Bemerkung.

## Ergänzungen aus den Bildern 13–18
- Sterbefall ohne Namen im Buch: VN und NN leer, Hinweis in der Bemerkung.
- Todesursache als Randvermerk für mehrere Einträge („Variolis exstincti“, 014-13 bis -16): bei jedem eindeutig umfassten Eintrag eintragen. Ist offen, ob ein Eintrag dazugehört, nur in die Bemerkung.
- Datum nach dem Kirchenjahr ohne Tag („in hebdomada post Septuagesimam“): Wortlaut in Datum_Quelle, ISO-Datum nur Jahr und Monat, wenn die ganze Woche in einem Monat liegt.
- Zwei Begräbnistage für zwei Kinder ohne klare Zuordnung: bei beiden nur Jahr und Monat.
- Umrandete Nachträge in Buchreihenfolge erfassen, das Datum gilt nach dem Eintrag.
