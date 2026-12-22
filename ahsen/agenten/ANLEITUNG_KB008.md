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
- Mehrere Personen in einem Eintrag: je Person eine Zeile, gegenseitig verweisen.
- Namenlose Totgeburten, Jahresüberschriften, Jahresabschlüsse, Vermerke, Zettel, Gestrichenes und Leerseiten als `!`-Zeilen. Nennt ein Abschluss Zahlen, mit den Einträgen des Jahres abgleichen.
- Echte Sterbefälle, die nachgetragen sind, normal erfassen und den Nachtrag in der Bemerkung nennen.

## Lesen
- T und F sehen in der ersten Hand (bis Anfang 1784) fast gleich aus, mit „Theodorus“ und „Feldhues“ vergleichen. Bei Zweifel `?`.
- Gegenprobe für Namen in `ahsen/taufen_ahsen.csv` und `ahsen/heiraten_ahsen.csv` derselben Jahre, abweichende Schreibweisen nicht übernehmen.
- Schreiberwechsel in der Bemerkung des ersten Eintrags nennen.
