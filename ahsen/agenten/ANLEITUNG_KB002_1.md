# Ahsen KB002_1, Heiraten 1746–1780

Teil des Mischbuchs KB002, 27 Bilder. Ergänzt `AGENTS.md` und `erfassung/README.md`. Felder wie in `ahsen/agenten/heiraten/KB007_*`.

## Aufbau
- Schmales Hochformat, je Bild zwei Seiten, lateinischer Fließtext ohne Vordruck und Nummern.
- Bild 1 Einband mit Archivzettel, Bild 2 Titel des Registers: je eine `!`-Zeile. Die Heiraten beginnen auf Bild 3 rechts (Seite 1) mit dem 21.5.1746. Das Buch endet auf Bild 27 (April 1780).
- Hände: zuerst Pastor J. W. Schroeder, dann mindestens ein weiterer Geistlicher um 1753, später Pastor Tremblau (dieselbe Hand wie in KB002_4). Wechsel melden.
- Schroeder schreibt das Jahr in jeden Eintrag, später steht es als Überschrift (`!`-Zeile „Jahresüberschrift“ wie in KB002_4).
- Einträge laufen oft auf die nächste Seite: am Beginn erfassen, Hinweis in der Bemerkung. Beginnt die Fortsetzung auf einem neuen Bild, dort eine `!`-Zeile „Fortsetzung“ mit der ID.
- Nachträge mit Verweiszeichen (z. B. Bild 27 oben) in Buchreihenfolge erfassen, Verweis in der Bemerkung. Das Jahr gilt nach dem Verweis, nicht nach der Überschrift davor. Bleibt es offen, `?` und Unsicher.

## Felder
- Schroeder nennt die Brautleute im Akkusativ („Joannem Henricum … cum Elisabetha …“), die Zeugen stehen im Ablativ („testibus Wilhelmo …“): Vornamen in den Nominativ setzen (Joannes Henricus, Wilhelmus). Sonst quellengetreu, Kürzungen wie „Joes“ bleiben. Familiennamen unverändert, bei Schroeder kleingeschriebene Anfangsbuchstaben groß.
- Herkunft („Asensem“, „Halterensi“, „origine Dattelensi, domicilio Asensem“) wie im Buch in Br_/Braut_Herkunft_Stand.
- „viduus“, „vidua“ mit dem Namen des verstorbenen Partners in Witwenstand, wie in KB007 („Bräutigam verw. (viduus)“). Wortlaut mit Namen auch in die Bemerkung.
- „condictus“, „sive“, „alias“, „vulgo“, „nunc“ gehören zum Familiennamen.
- Eltern nennt das Buch meist nicht: Felder leer, kein Hinweis je Eintrag. Steht nur „Parentes sponsi, sponsae“ ohne Namen, Hinweis in der Bemerkung.
- Aufgebote („tribus vicibus proclamatum“) nur vermerken, wenn etwas abweicht (Dispens). Dimissoriale mit Pfarrer und Ort, Trauung an anderem Ort und Trauender in die Bemerkung.
- Mehr als drei Zeugen: weitere in die Bemerkung.
- Gestrichenes und Verbessertes: gültige Fassung ins Feld, Gestrichenes in die Bemerkung.

## Lesen
- Namen mit `ahsen/taufen_ahsen.csv` (KB001) und den Sterbefällen KB002_4 derselben Jahre vergleichen, abweichende Schreibweisen nicht übernehmen.
- Fimpeler/Timpeler: großer Anfangsbuchstabe F oder T bleibt `?`.

## Überschneidung mit KB006
KB006 beginnt 1779 und ist noch nicht erfasst. KB002_1 wird voll erfasst, die Zusammenführung folgt später.

## Festlegungen aus den Bildern 1–6
- Entlassung zur Trauung („ad pastorem … pro benedictione/solemnizatione matrimonii dimisi“): als Heirat ohne Zeugen erfassen. Bemerkung: nicht in Ahsen getraut, Datum ist das der Entlassung (Muster 004-07).
- Einträge außerhalb der Zeitfolge in Buchreihenfolge erfassen, Jahr wie geschrieben, Hinweis in der Bemerkung (Muster 006-06).
- Steht der Familienname zweier Zeugen nur einmal, beiden zuordnen, den nur erschlossenen als unsicher führen (Muster 005-08).
- Fortsetzung auf der rechten Seite desselben Bildes: nur Hinweis in der Bemerkung, keine `!`-Zeile.
- Weibliche Vornamen ebenfalls in den Nominativ (Gertrude → Gertrudis, Agnete → Agnes). Herkunft im gebeugten Fall belassen (Asensem, Asensi).
- Fehlt der Monat oder ist er unlesbar, in Datum_ISO nur das Jahr.

## Festlegungen aus den Bildern 7–12
- Schroeders letzter Eintrag ist der 18.1.1752. Danach schreibt Pastor J. C. Settegast (ab Bild 7, sein S gleicht oft einem L).
- Jahreszahl oben auf der Seite: `!`-Zeile „Jahresüberschrift“ nur beim ersten Vorkommen eines Jahres. Sonst „Jahr aus der Seitenüberschrift“ in der Bemerkung.
- Gemeinsame Herkunft („parochiani Ahsenses“) bei beiden Brautleuten eintragen, Hinweis in der Bemerkung. Ist der Bezug auf beide nicht sicher, Unsicher setzen.
- Braut zuerst genannt: Felder trotzdem nach Bräutigam und Braut, Hinweis in der Bemerkung.
- Abgebrochener, gestrichener Eintrag: `!`-Zeile „Gestrichener Eintrag“ mit Verweis auf die gültige Fassung, nicht als Heirat zählen.
- Weiterer Name eines Bräutigams aus dem Aufgebot (Brockman, in Datteln Brockhoff): nur in die Bemerkung.
- Deutsche Vornamen (Joan Henrich, Willem) unverändert lassen.

## Festlegungen aus den Bildern 13–18
- Letzter Eintrag Settegasts 20.6.1758, erster Eintrag E. H. Tremblaus 12.8.1759. 1760 fehlt ohne Vermerk.
- Leer gelassene Zeugennamen: Feld leer, Hinweis in der Bemerkung, nicht unter Unsicher.
- „coram me Parocho sponsi/sponsae“ ohne Ortsnamen: Herkunftsfeld leer, Wortlaut in die Bemerkung.
- Ungefähres Datum („circiter 20. 8br.“): Tag in Datum_ISO, Unsicher = Datum_ISO.
- Nachträge mit Verweiszeichen: Buchreihenfolge, gegenseitige Verweise [[ID]] in den Bemerkungen. Aus der Zeitfolge erschlossene Zuordnungen als solche benennen.
- Am Zeilenende getrennte Namen zusammenschreiben (Heinc=Holt → Heincholt).
- Übertritt, Legitimierung, Eid über den ledigen Stand, Vertretung des Pastors: in die Bemerkung.

## Festlegungen aus den Bildern 19–24
- Titel und Stand (Praenobilis Dnus, Consiliarius): bei Brautleuten in Herkunft_Stand, bei Zeugen vor dem Namen im Zeugenfeld.
- Fehlt ein Vorname im Text, nur den Familiennamen eintragen, Hinweis in der Bemerkung.
- „eodem dato“: Datum_Quelle wörtlich, Datum_ISO vom Eintrag davor.
- Nachtrag unter einem anderen Jahr („NB 1775“): Buchreihenfolge, Jahr nach dem Vermerk, gegenseitige Verweise (Muster 022-05 und 023-06). Die Meldung „Datum vor dem vorigen Eintrag“ ist dann richtig.
- Gestrichene Ansätze ohne gültige Fassung: `!`-Zeile „Gestrichener Eintrag“ ohne Verweis.
