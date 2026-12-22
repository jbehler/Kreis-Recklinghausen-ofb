# Ahsen KB008, Sterbefälle 1779–1828

Ergänzt `AGENTS.md` und `erfassung/README.md`. Muster: `sterbefaelle/KB008_002-002.txt` bis `KB008_005-005.txt` samt `_sonstiges`.

## Aufbau
- Lateinischer Fließtext ohne Vordruck und ohne Registernummern, je Bild zwei Seiten, Jahr als Überschrift. In der Bemerkung keine Nummer erfinden.
- Randdatum: Tag als Ordnungszahl, Monat gekürzt. 7br, 8br, 9br, xbr = September, Oktober, November, Dezember.
- Üblich: „Sacramentis praemunitus/a obiit …, [Tag] rit. Cath. sepult. R.I.P.“ Das Randdatum gehört dann zum Tod, der zweite Tag zum Begräbnis.
- „sepult. infans …“: Das Randdatum ist der Begräbnistag, Datum_Tod bleibt leer.
- Fehlt „obiit“ und „sepult.“, bleibt offen, welcher Tag gemeint ist (Unsicher).

## Felder
- Datum_Quelle „Tod …; Begr. …“ in Buchform (18va, xbr.). „rit. Cath. sepult. R.I.P.“ nicht wiederholen.
- Im Falz abgeschnittene Ziffern als `?` („?ma febr.“), ISO-Datum dann nur Jahr und Monat. Keinen Tag erschließen.
- Namen und Beinamen (condictus, alias, vulgo) in Buchform. „Joes“ für Jo'es, Kürzung in der Bemerkung nennen.
- Kind ohne Vornamen: VN „infans“ (oder das Wort des Buches, z. B. Puella), NN vom Vater. Ist nur die Mutter genannt, deren NN mit Hinweis.
- Geschlecht nur nach filius/filia, puellula, Vorname oder ausgeschriebener Form (sepultus, suffocatus), sonst `?`.
- vidua/uxor in Stand_Beruf_Ort, der Mann unter Ehepartner. Eigener Name der Frau nicht genannt: NN leer, Hinweis in der Bemerkung.
- Alter wörtlich gekürzt, „circ.“ = circiter: „circiter 3 J.“.
- Sakramente und Todesursache (z. B. variolis extincti) wörtlich in die eigenen Felder.
- Kind mit Vornamen: „infans“ (ebenso puella, adolescens) in Stand_Beruf_Ort. Eltern im Genitiv wie im Buch.
- „X nata Y“: Wortlaut bzw. Geburtsname im Feld NN, der Ehename unter Ehepartner, Hinweis in der Bemerkung. Unterstrichenes „s“ zwischen zwei Namen als „s.“ übernehmen (wohl sive).
- Altersangaben ohne Zahl („minor quinquennio“) wörtlich ins Feld Alter. Kind ohne Vornamen und ohne „infans“: VN „filius“/„filia“.
- Monatssummen („in Martio mortui sunt …“) als `!`-Zeile „Monatsvermerk“, mit den Einträgen abgleichen.
- Summen, die nicht zu den Einträgen passen: Seiten des Zeitraums noch einmal auf übersehene Einträge prüfen, dann die Abweichung in der `!`-Zeile nennen. 1804 zählt das Buch 16, eingetragen sind 15 (am Original geprüft).
- Witwe, deren Mann nicht genannt ist: Name ins Feld NN, Hinweis, dass Geburts- oder Ehename offen ist.
- Ausgelassene Sakramente samt Grund („excepto viatico propter vomitum“) ins Feld Sakramente. Eine Todesursache nur, wenn das Buch sie als solche nennt (submersus, mors subitanea).
- filia, adolescens ohne Elternangabe in Stand_Beruf_Ort.
- Begräbnis nicht genannt: Feld leer, Hinweis in der Bemerkung.
- Überschriebene, nicht sicher lesbare Tagesziffer: ISO-Datum nur Jahr und Monat, mögliche Lesungen in der Bemerkung.
- Einträge außerhalb der Zeitfolge in Buchreihenfolge lassen, Hinweis in der Bemerkung. Unterschriften unter den Jahren als `!`-Zeilen.
- Mehrere Personen in einem Eintrag: je Person eine Zeile, gegenseitig verweisen.
- Namenlose Totgeburten sind normale Sterbefälle (Jörg 12/2026): VN Wortlaut des Buches, NN vom Vater (unehelich: von der Mutter), Alter „Todtgeboren“, in der Bemerkung „totgeboren“. Kinder, die nach der Geburt noch gelebt haben („statim post partum“), sind keine Totgeburten.
- Jahresüberschriften, Jahresabschlüsse, Vermerke, Zettel, Gestrichenes und Leerseiten als `!`-Zeilen. Nennt ein Abschluss Zahlen, mit den Einträgen des Jahres abgleichen.
- Echte Sterbefälle, die nachgetragen sind, normal erfassen und den Nachtrag in der Bemerkung nennen.

## Lesen
- T und F sehen in der ersten Hand (bis Anfang 1784) fast gleich aus, mit „Theodorus“ und „Feldhues“ vergleichen. Bei Zweifel `?`.
- Hände: bis Anfang 1784 wohl Pastor Tremblau, ab 28.6.1784 Pastor B. Rensing (R. C. = Ritu Catholico, 1 oft wie Л), ab 31.10.1792 wohl P. Marius, ab Februar 1793 Pastor F. F. Schumacher. Zuschreibung nach den Unterschriften, nicht im Einzelnen geprüft.
- Fimpeler/Timpeler: 016-01, 018-05, 019-18 und 023-03 haben eindeutig „fimbler“ mit kleinem f, die Großbuchstaben sind mehrdeutig. In Buchform erfassen, bei großem Anfangsbuchstaben mit `?` und Beschreibung. Endgültige Entscheidung bei Jörg.
- Schlüter mit unterstrichenem s und Beiname (017-03, Film?/Trilm?): vgl. „vulgo Trilm“ 008-05.
- Gegenprobe für Namen in `ahsen/taufen_ahsen.csv` und `ahsen/heiraten_ahsen.csv` derselben Jahre, abweichende Schreibweisen nicht übernehmen.
- Schreiberwechsel in der Bemerkung des ersten Eintrags nennen.

## Ergänzungen aus den Bildern 30–35

- Läuft ein Eintrag auf das nächste Bild über, steht er beim Bild, auf dem er beginnt. Auf dem Folgebild kommt nur eine `!`-Zeile „Fortsetzung“ mit Verweis auf die ID.
- Wiederholt das Buch einen Eintrag, wird er nur beim ersten Mal erfasst. Die Wiederholung kommt als `!`-Zeile „Doppelter Eintrag“ mit Verweis auf die ID.
- Ab Bild 31 (Juni 1811) ist die Schrift feiner. Fimbler oder Timbler bleibt bei großem Anfangsbuchstaben unsicher: `Fimbler?`, Feld unter Unsicher.
- Ordensleute nur mit Ordensname: Name in VN, NN leer.
- Mehrere Familiennamen des Vaters (sive, modo, condicti) beim Kind wörtlich in NN übernehmen.

## Ergänzungen aus den Bildern 36–41

- Ab Januar 1816 nennt das Buch auf Deutsch Krankheit und Todesart (A) und ärztliche Hilfe (B). Die Krankheit kommt wörtlich ins Feld Todesursache, ohne die Rubrik „Krankheit“ davor. Der Arzt kommt in die Bemerkung: „ärztliche Hilfe: …“.
- Die Uhrzeit des Todes steht wörtlich in Datum_Quelle und auf Deutsch in der Bemerkung.
- Nachgetragene Einträge, die der Monatsvermerk nicht mitzählt, trotzdem erfassen und die Abweichung vermerken.
- Weicht der Vorname von der Taufe ab, bleibt der Name des Sterbebuches. Die Abweichung nur melden.

## Ergänzungen aus den Bildern 42–47

- Tot aufgefunden ohne genannten Todestag: Datum_Quelle „aufgefunden …“, Datum_Tod nur Jahr und Monat, Feld unter Unsicher, Tag des Auffindens in die Bemerkung.
- Steht derselbe Sterbefall zweimal im Buch (Ertrinken, später Auffinden und Begräbnis): einmal beim ersten Eintrag erfassen, Begräbnisdatum aus dem zweiten übernehmen und das in der Bemerkung sagen. Der zweite Eintrag wird eine `!`-Zeile „Doppelter Eintrag“.
- Offenbar verschriebene Daten bleiben wie im Buch, Feld unter Unsicher, Grund in die Bemerkung.

## Ergänzungen aus den Bildern 48–53

- Lateinische Totgeburten („mortuus natus est“, „in partu modo mortua“) nach der Regel für Totgeburten: VN Wortlaut („infans masculus“), Alter „Todtgeboren“, Datum der Geburt in Datum_Tod.
- Irrtümlich im Sterbebuch eingetragene Geburten kommen als `!`-Zeile „Vermerk“.
- Zusätze mit Sternchen oder am Seitenfuß gehören in den Eintrag, auf den sie verweisen, dazu eine `!`-Zeile „Nachtrag“.
- Nicht auflösbare Abkürzungen wörtlich lassen und in der Bemerkung nennen.

## Ergänzungen aus den Bildern 54–59

- Einträge über Nichtkatholiken (z. B. jüdische Kinder) stehen im katholischen Buch und werden normal erfasst, Hinweis in die Bemerkung. „Nur katholische Bücher“ in AGENTS.md betrifft die Auswahl der Bücher.
- Ist ein Begräbnistag nicht sicher lesbar, Datum_Begraebnis nur mit Jahr und Monat, Feld unter Unsicher.
