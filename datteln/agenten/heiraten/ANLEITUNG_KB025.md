# Anleitung: Heiratsbuch Datteln St. Amandus KB025 (1860–1893)

Quelle: Matricula, 144 Bilder. Ablauf und Kurzformat stehen in `erfassung/README.md`. Diese Datei regelt nur die Besonderheiten des Buchs.

## Aufbau
- Bild 1 und 2 Vorsatz, Bild 3 = pag. 1/2 (Beginn 1860), Bild 143 = S. 281/282, Bild 144 = S. 283/284 mit handschriftlichem Kopf und Schluss 29.11.1893. Je Doppelseite eine Tabelle über beide Seiten, 8 bis 14 Zeilen. KB_Seite = linke Seitenzahl.
- Links: Nr., Bräutigam, Vater des Bräutigams (Name, Stand, Wohnort), Alter (Jahr, Monat, Tag), Einwilligung, schon verehelicht, Braut.
- Rechts: Vater der Braut, Alter, Einwilligung, schon verehelicht, Tag der Trauung mit Pfarrer, Zeugen.
- Das Jahr steht rechts im Kopf und kann mitten auf einer Seite wechseln. Der Pfarrer steht oft nur beim ersten Eintrag der Seite.
- Ab 1866 (Bild 20) steht der Familienname bei den Trauungen vorn („Sindern, Franz“). In Br_VN/Br_NN und Braut_VN/Braut_NN trennen.
- Die rechte Zeile kann gegenüber der linken verschoben sein. Über die Reihenfolge und die Vaternamen zuordnen.

## Zwei Arten von Einträgen, beide als Heirat erfassen
1. **Trauung in Datteln:** mit Registernummer. Bemerkung beginnt mit „Nr. 9/1872; …“.
2. **Aufgebot ohne Registernummer** („Aufgeboten und nach Henrichenburg entlassen den 10. Juli“): ebenfalls eine Datenzeile mit eigener Position, Zeugen leer. Datum_Quelle = Wortlaut des Vermerks, Datum_ISO = Tag der Entlassung. Bemerkung beginnt mit „Aufgebot ohne Nr., nach Henrichenburg entlassen; nicht in Datteln getraut, Datum ist das der Entlassung; …“. Dort kein „Nr. x/Jahr“ schreiben, sonst stört es die Nummernprüfung.

Die ID zählt alle Zeilen der Doppelseite von oben nach unten, also nicht die Registernummer.

Zwei Einträge in `horneburg/auswaertige_eintraege.csv` waren bis 26.12.2026 mit der Registernummer statt der Position benannt. Sie heißen jetzt `DAT_KB025-047-09` (Michels × Sinder, Nr. 15/1872) und `DAT_KB025-074-10` (Michels × Schroeder, Nr. 13/1877). `DAT_KB025-108-09` (Lukas × Großhonacker) entsprach schon der Position.

## Felder
- Br_Eltern, Braut_Eltern: Vater (selten Mutter) mit Stand und Wohnort im Wortlaut, z. B. Name, Stand in Ort. Bei Wiederholungszeichen nur auflösen, wenn der Bezug eindeutig ist.
- Br_Herkunft_Stand, Braut_Herkunft_Stand: nur was beim Bräutigam bzw. bei der Braut selbst steht (eigener Stand, Wohnort, „Wwe Heinrich Alfs in Oer“). Angaben des Vaters nicht übertragen.
- „gt“/„gnt“ mit Beinamen gehört zum Nachnamen, im Wortlaut.
- Witwenstand aus der Spalte „schon verehelicht“: leer, „Br. Witwer“, „Braut Witwe“ oder „Br. Witwer, Braut Witwe“. Bei „ja“ zusätzlich in der Bemerkung „Br. schon verehelicht: ja“.
- Bemerkung, Reihenfolge: Nr. oder Aufgebot; Alter Br. … J. … M. … T., Braut … J. … M. … T.; Einwilligung Br.: …, Braut: …; Pfarrer …; weitere Vermerke. „cons.“ (consentiunt), „todt“, „mündlich“, „schriftlich“ im Wortlaut. Vertretung („ex deleg. Jansen parochi“) mit angeben.
- Streichungen, Überschreibungen, Nachträge und Randvermerke in die Bemerkung. Rote Striche beim Namen sind spätere Bearbeitungszeichen und werden nicht erfasst, rote oder andersfarbige Texte schon.
- Jahresabschluss, Visitationsvermerk, Zettel und leere Bilder unter `!`.
- Häufige Stände: Ackersmann, Höfner, Kötter, Taglöhner, Schneider, Schuster, Weber, Wollspinner, Zimmermann, Bergmann. Weber/Maler und Höfner/Kötter sehen ähnlich aus. Was nicht klar lesbar ist, mit `?` markieren und das Feld unter Unsicher nennen.

## Prüfung
- Registernummern je Jahr lückenlos. Bei einem Sprung erst am Bild suchen, ob eine Zeile fehlt.
- Das Trauungsdatum steht in Buchstaben und Ziffern. Beides vergleichen, Widersprüche in die Bemerkung.
- Bei jeder Zeile prüfen, ob Alter, Einwilligung und Zeugen aus derselben Zeile stammen.
- Keine Verknüpfungen, Querverweise oder Horneburger Dateien ändern. Auffällige Bezüge zu Horneburg nur melden.

## Ergänzungen nach Bild 1–12
- 1860 stehen die Aufgebote gesammelt am Jahresende als Liste mit Buchstaben (Bild 6). Jedes Paar ist eine eigene Datenzeile, der Buchstabe steht in der Bemerkung, die Überschrift der Liste unter `!`.
- Gekürzte Vaternamen: „Wortlaut (Auflösung)“, z. B. „Theod. Sch. Ladbeck (Schulte-Ladbeck)“, nur wenn der Name in derselben Zeile ausgeschrieben ist.
- Standeskürzel so schreiben, wie sie dastehen (Ackersm., Ack., Taglöhn.), nicht auflösen. Ist nur das Wortende unklar, kein `?`.
- Monat aus einem Wiederholungszeichen oder der Zeile darüber in Datum_Quelle in Klammern ergänzen: „elften /11/ „ (Novemb.)“.
- Steht beim Eintrag kein Pfarrer, „Pfarrer nicht genannt“ schreiben. Steht er nur am Kopf der Seite oder beim ersten Eintrag, „Pfarrer lt. Seitenkopf Jansen“.
- Steht die Mutter in der Vaterspalte, im Wortlaut übernehmen und in der Bemerkung vermerken.

## Ergänzungen nach Bild 13–24
- Ab August 1865 (Bild 17) stehen die Aufgebote einzeln zwischen den Trauungen.
- Steht in der Vaterspalte nur ein Ort („aus Milte“): Ort in Br_/Braut_Herkunft_Stand, Eltern leer, Hinweis in der Bemerkung.
- „verehelicht“ oder „durch den Tod getrennt“ statt „ja“: als Witwer/Witwe eintragen, Wortlaut in die Bemerkung.
- Aufgebot ohne Tagesdatum: Datum_ISO nur Jahr oder Jahr-Monat, Hinweis in der Bemerkung.
- Striche im Buch als „—“ in der Bemerkung, leere Felder „nicht angegeben“.
- Lesehilfe: Jansens „Suderwich“ sieht leicht wie „Ludernrich“ aus, S und L sind bei ihm ähnlich.

## Ergänzungen nach Bild 25–36
- Nachträge von späterer Hand (Namen, Geburtsdaten): der ursprüngliche Text steht im Feld, der Nachtrag im Wortlaut mit „von späterer Hand“ in der Bemerkung. Geburtsdaten mit dem Alter vergleichen, Abweichungen nennen.
- Fehlt der Vorname des Vaters, den Rest im Wortlaut eintragen und in der Bemerkung „Vorname des Vaters der Braut nicht angegeben“.
- Lesehilfe: Jansens J, S und T am Wortanfang sind schwer zu trennen (Joemann, Seibmann?, Jeismann?). Datumsfolge: Aufgebote stehen öfter nicht genau in der Reihe.

## Ergänzungen nach Bild 37–48
- Läuft eine Angabe vom Namen in die Vaterspalte hinüber („Wittwer in Oer“, „aus Milte“), gehört sie zur Person selbst: Br_/Braut_Herkunft_Stand, Hinweis in der Bemerkung.
- Konfessionsangaben („evangelisch“, „Convertitin“) im Wortlaut in die Bemerkung.
- Lesehilfe: „cons.“ sieht bei Jansen wie „corf.“ oder „irof.“ aus. Bochum und Bockum sind kaum zu trennen, bei Zweifel `?`.

## Ergänzungen nach Bild 49–60
- „Aufgeboten und Testimonialien ausgestellt“ ohne Ort: „Aufgebot ohne Nr., Testimonialien ausgestellt, Ort der Entlassung nicht genannt; nicht in Datteln getraut, Datum ist das der Ausstellung; …“.
- Überschriebene, nicht sicher lesbare Altersangabe: `?` an der Zahl, „Bemerkung“ unter Unsicher.
- „X geb. Y“ bei einer Witwe im Wortlaut in Braut_NN. Bei „Y, Wwe X“ steht Y in Braut_NN und „Wwe X“ in Braut_Herkunft_Stand.
- Lesehilfe: Jansens F hat wie das T einen Deckstrich, dazu einen kleinen Querstrich (Fimpler, Flume). x sieht wie „tt“ oder „H“ aus (Brox, Huxel, Höxter). Schneider und Schreiner am d-Bogen unterscheiden.

## Ergänzungen nach Bild 61–72
- Ab 1875 stehen zeitweise beide Eltern im Buch: „Vater und Mutter, Stand in Ort“ im Wortlaut in Br_/Braut_Eltern.
- „Aufgeboten und die Braut nach … entlassen“ (ab Bild 71): wie ein Aufgebot erfassen, in der Bemerkung „nur die Braut entlassen“ bzw. „nur der Bräutigam entlassen“.
- Amtliche Namensberichtigung von späterer Hand: Regel für Nachträge, ursprünglicher Name im Feld, Berichtigung im Wortlaut in der Bemerkung.
- Lesehilfe: „Max“ sieht wie „Matt“ aus. 5 und 3 sind ähnlich, die 5 trägt oben einen Haken. Alter mit überschriebener Ziffer in der Bemerkung vermerken.

## Ergänzungen nach Bild 73–84
- Pfarrer „derselbe“: Wortlaut mit Auflösung, „Pfarrer: „derselbe“ (Kpl. Natrop ex deleg. Jansen par.)“.
- „ja“ und „nein“ bei „schon verehelicht“ übereinander: „Br. Witwer?“ bzw. „Braut Witwe?“, Witwenstand unter Unsicher, Befund in der Bemerkung.
- Lesehilfe: Das Schluss-n in Jansens „den“ trägt oft einen Punkt, „den 9.“ sieht dann wie „19.“ aus. „lebt“ sieht wie „coxt“ aus. Geistliche dieser Jahre neben Jansen: Kpl. Natrop, Vikar Hockenbeck.
- Umlautstriche über dem o beachten: Der Name aus Natrop lautet auf Bild 64 und 74 „Jöemann“, nicht „Joemann“. Jede Stelle am Bild prüfen, nicht angleichen.

## Ergänzungen nach Bild 85–96
- „Aufgeboten und (die) Braut nach X entlassen“, fester Wortlaut: „Aufgebot ohne Nr., nur die Braut nach X entlassen; nicht in Datteln getraut, Datum ist das der Entlassung; …“, beim Bräutigam entsprechend.
- Fehlt der Tag der Entlassung: Datum_ISO nur das Jahr, in der Bemerkung „Tag der Entlassung nicht angegeben“.
- Lesehilfe: Das k in Bockum hat meist die Form wie in „Speckbrock“, Bochum ein einfaches h (Vergleich in 091-07). Jansens großes H am Zeilenanfang sieht wie N aus, mit „Heinrich“ in derselben Zeile vergleichen.
- Weitere Geistliche: Vikar Laackhove (auch „Laackove“), Professor Dr. Schwane (1882).

## Ergänzungen nach Bild 97–108
- Ab Bild 100 steht der Pfarrer meist nur am Seitenkopf: „Pfarrer lt. Seitenkopf Jansen“, auch bei Aufgeboten.
- „Eltern leben“, „Mutter lebt“ usw. in der Einwilligungsspalte im Wortlaut übernehmen.
- Lesehilfe: Jansens 5 sieht wie eine 3 mit langem Haken nach rechts oben aus, die 3 hat keinen Haken. Beim lt beginnt der Querstrich erst am zweiten Buchstaben (Hölter), beim tt geht er durch beide (Kötter). R und B sind ähnlich.
- Die Standardausschnitte sind verkleinert. Namen und Altersangaben bei Zweifel mit `--detail` in voller Auflösung lesen.

## Ergänzungen nach Bild 109–120
- Vater und Kind mit verschiedenen Namensformen (Vater „Siemann gt. Lobeck“, Sohn „Lobeck“): beides im Wortlaut lassen, Abweichung in der Bemerkung nennen.
- Lesehilfe: Jansens großes P hat einen geschlossenen Bogen nach rechts (Prott, Pflips, Peveling), das T einen freien Deckstrich (Tigges, Tüllmann). Die 4 am Wortende ist klein und offen, fast wie h, mit dem Zahlwort vergleichen.

## Ergänzungen nach Bild 121–132
- ÿ mit zwei deutlichen Punkten quellengetreu als ÿ schreiben (Haÿnau, Meÿer), wie in den übrigen Dattelner Büchern.
- Ausgewischte oder gestrichene Registernummer bei einem Aufgebot nur in der Bemerkung im Wortlaut nennen, nicht in der Form „Nr. x/Jahr“.
- Fehlt der Tag der Entlassung, „Datum ist das der Entlassung“ weglassen und „Tag der Entlassung nicht angegeben“ schreiben.
- Lesehilfe: Jansens D hat links oben eine geschlossene Schleife (Düllmann), das T einen freien Deckstrich (Tüllmann).
- S/J/T am Wortanfang („Seibmann“, „Jeibmann“): am Bild mit sicheren Namen derselben Seite vergleichen, bei Zweifel `?`.
- Steht der Monat nur als Überschrift in der Trauspalte (Bilder 134, 142, 144), in Datum_Quelle in Klammern ergänzen und in der Bemerkung nennen.
