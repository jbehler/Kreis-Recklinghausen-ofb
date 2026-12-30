# Website zu den Ortsfamilienbüchern

Öffentliche Übersicht über alle OFBs (Horneburg, Datteln, Waltrop, Ahsen, Oer): Ereignisse je Jahr und Monat, Familiennamen, Wortwolke, Familiennetz, Kindersterblichkeit, Vornamen, Quellen und Bearbeitungsstand.
Sie ersetzt das frühere Claude-Artefakt „Ortsfamilienbuch Horneburg – Übersicht“, damit alle Agenten (Claude, ChatGPT, Gemini) sie über das Repository pflegen können.

## So entsteht die Seite
```
website/
  seite/              Seite selbst – hier wird gestaltet (HTML, JS, CSS, d3)
    index.html          alle Abschnitte und Zeichenfunktionen
    js/dash.js          lädt die Datensätze (Liste QUELLEN) und ruft die Zeichenfunktionen auf
    js/entdecken.js     globale Sofortsuche und datengetriebene Einstiegsgeschichten
    js/zeitmaschine.js  Jahreswahl, Personen nach Altersgruppen, Chronik und Forschungshinweise
    impressum.html      Impressum und Datenschutz, verlinkt im Fuß von Übersicht und Personenseite
    weihnachtsbote-2026/  Horneburger Weihnachtsbote 2026, eine fertige Datei, feste Ausgabe mit Stand 25.12.2026 (wird nicht neu berechnet)
    css/basis.css       Farben, Schriften, Hell/Dunkel
    css/entdecken.css   Gestaltung der Sofortsuche und der Entdeckungskarten
    lib/                d3 v7.9.2 (ISC-Lizenz)
  bauen.py            erzeugt daraus website/_site/ mit daten/*.csv, daten/entdecken.json, familiennetz*.json und bilder/wolke_*.png
  entdecken.py        erzeugt daten/entdecken.json (Einstiegsgeschichten, Berufe, Todesursachen, Querverweis-Orte) und daten/suche_personen_<ort>.json
  zeitmaschine.py     erzeugt daten/zeitmaschine/index.json und eine JSON-Datei je Kalenderjahr für Horneburg
  quellen_stamm.csv   Bücherliste je Ort (Art, Zeitraum, Stand, Bemerkung, Link) – von Hand gepflegt
  namensgruppen.csv   Familiennamen, die zusätzlich zusammengefasst werden (z. B. Berse/Besse/Berz)
  vornamen_formen.csv lateinische/abgekürzte Vornamen -> eine Form (Henricus -> Heinrich)
  todesursachen_gruppen.csv  Todesursache im Wortlaut der Quelle -> Gruppe (Auszehrung, Schwindsucht …), mit Hinweis; Vorschlag, von Jörg noch zu prüfen
  berufe_gruppen.csv         Beruf im Wortlaut der Quelle -> Beruf und Berufsfeld, mit Hinweis (z. B. Kellner vor 1800 = Amt); Vorschlag, von Jörg noch zu prüfen. Ausgelesen von horneburg/berufe.py
```
`website/_site/` wird **nicht** eingecheckt. Bei jedem Push auf `main` baut GitHub Actions (`.github/workflows/website.yml`) die Seite neu und veröffentlicht sie mit GitHub Pages.

**Entdecken & Suchen** – Auf der Übersicht steht ganz oben ein Entdeckungs-Einstieg mit Sofortsuche, Beispiel-Chips und vier aus den aktuellen Daten berechneten Einstiegsgeschichten je Ort bzw. für den Kreis. Zusätzlich ist im Kopf ein kompaktes Schnellsuchfeld (Tastaturkürzel `/`) von allen Unterseiten aus erreichbar. Durchsucht werden gleichzeitig Personen (`daten/suche_personen_<ort>.json`, ohne auswärtige Personen `A…`), Familiennamen einschließlich Schreibvarianten (`nachnamen.csv`), Jahre und Jahrzehnte samt überlieferten Quellen (`jahre.csv`, `quellen_zeit.csv`), Berufe und Todesursachen (Horneburg), Querverweis-Orte (`querverweise.csv`), druckbare Ortsstammbäume und Themenansichten. Die Daten erzeugt `website/entdecken.py` bei jedem Bau (auch mit `--ohne-netz`). Tests: `python3 -m unittest discover -s website -p "test_entdecken.py"`.

### Zeitmaschine für Horneburg

Unter „Zeitmaschine“ öffnet sich das Beispieljahr 1842. Die Eingabe einer Jahreszahl
in der Suche führt ebenfalls zur passenden Ansicht. Beim Wechsel mit Regler, Eingabefeld,
Jahresschritten oder Wiedergabe folgt die Adresse dem Jahr, etwa `#Horneburg/zeitmaschine/1842`.
Ein Punkt öffnet die Personenkarte und hebt die zugehörigen Einträge in der Chronik hervor.
Ein Klick auf einen Eintrag zeigt die zugeordneten Beteiligten. Die Auswahl der Belegarten
filtert Punktdiagramm und Namensliste, die Suche unter dem Diagramm nur die Liste.

Jede örtliche OFB-Person erscheint pro Jahr höchstens einmal. Die Zuordnung erfolgt nach
Quellen-ID und Rolle. Es gilt diese Reihenfolge:

1. **Eigener Beleg** aus Geburt, Taufe, Heirat oder Tod. Bei widersprüchlichen Todesjahren
   bleibt der Tod als Zeitgrenze unberücksichtigt.
2. **Zwischen eigenen Belegen** für die Jahre dazwischen. Die Spanne sagt nichts über
   den Wohnort im gewählten Jahr aus.
3. **Weitere Erwähnung** etwa als Elternteil in einem Taufeintrag. Diese Gruppe ist
   anfangs ausgeblendet. Aufgebote und Begräbnisse allein begründen keine Lebensspanne.

Das Alter ist die Differenz der Kalenderjahre. Ohne belegtes Geburtsjahr bleibt es offen.
Die Punktzahlen hängen von Erfassung und Verknüpfungen ab und sind keine Einwohnerzahlen.
Die Farbwahl hebt die häufigsten Familiennamen oder eindeutig zugeordneten Berufsfelder
der sichtbaren Personen hervor. Berufsnennungen beziehen sich auf das Quellenjahr.

Die Chronik übernimmt die Ereignisse aus der Jahresstatistik mit derselben Behandlung
von Doppelbelegen. Sie unterscheidet Aufgebot und Trauung sowie Begräbnis und Tod.
Die Bücherliste berücksichtigt zusätzlich zu den Laufzeiten die tatsächlich vertretenen
Signaturen. Zeitungen erscheinen nach Erscheinungsdatum mit Verweis zur jeweiligen Seite.
Die Forschungshinweise zeigen fehlende Verknüpfungen und zählen offene Vorschläge einmal
je betroffenem Jahr. Entscheidungen bleiben im bisherigen Forschungsablauf.

`ds_zeitmaschine()` erzeugt die Jahresdateien bei jedem Bau, auch mit `--ohne-netz`.
Die Personenkarten und weiterführenden Personenseiten benötigen den vollständigen Bau.
Tests mit `python -m unittest discover -s website -p "test_zeitmaschine.py"`.

### Weitere Ansichten

**Ereignisse im Zeitverlauf** – Die Zahlen über dem Diagramm schalten die Linien (Wunsch Jörg 12/2026): Sind alle sichtbar,
zeigt ein Klick nur diese Ereignisart, die anderen Zahlen werden grau. Ein Klick auf eine graue Zahl blendet ihre Linie wieder ein,
ein Klick auf eine farbige blendet sie aus. Nach der letzten erscheinen wieder alle. Der Maßstab der senkrechten Achse bleibt dabei fest (Jörg 12/2026).
Die Zahlen sind als Schalter gerahmt: eingeschaltet Rand in Linienfarbe und gefüllter Punkt, ausgeschaltet grauer Rand und hohler Punkt.
Hat ein Ort nur eine Ereignisart, entfällt der Rahmen.

**Quellen im Zeitverlauf** (Übersicht, unter „Ereignisse im Zeitverlauf“) – `ds_quellen_zeit()` in `bauen.py` schreibt
`daten/quellen_zeit.csv`: nur erfasste Bücher und Bücher in Arbeit (Wunsch Jörg 12/2026), gegliedert nach
Kategorie → Band → Teil. Mischbücher (`KB001_1`, `KB001_2` …) bilden einen Band `KB001`. Dazu kommen die auswärtigen
Kirchenbücher aus `horneburg/auswaertige_eintraege.csv` (je Pfarrei) und die Entnazifizierungs- und NS-Akten aus `horneburg/entnazifizierung.csv`.
Heller Balken = Laufzeit laut Matricula/Register (`Zeitraum` in `quellen_stamm.csv`), kräftiger Balken = Jahre der
erfassten Einträge, schraffiert = in Arbeit. Kategorie „Entnazifizierungs- und NS-Akten“: Zeitraum der
Entnazifizierung = erstes bis letztes Datum „Fragebogen/Bescheid vom …“ in den Texten, NSDAP-Mitgliederkartei (NARA)
1927–1945 laut Jörg 12/2026; kräftiger Balken = datierte Vorgänge der einzelnen Akte.

**Personenkarte im Familiennetz** – `personenbelege()` in `bauen.py` erzeugt aus Personen, Familien,
Originaleinträgen und den Identifizierungsnotizen des zugehörigen GEDCOM-Exports kleine JSON-Dateien
unter `daten/personen/`. Die Karte lädt beim Anklicken nur die Gruppe der jeweiligen Personen-ID.
Eigene Einträge und weitere Familienbelege bleiben getrennt. Bei Änderungen der Verknüpfungen müssen
Personen, Familien und GEDCOM aus demselben OFB-Lauf stammen. Zeitungsbelege werden in
`horneburg/zeitung/website_zuordnungen.csv` über stabile eigene Eintrags-IDs zugeordnet.
Mehrere Funde auf derselben Zeitungsseite erscheinen bei jeder Person als ein Link.
Die Website übernimmt Titel, Datum und Seite aus dem Deutschen Zeitungsportal.

**Oer** – `bauen.py` liest `oer/taufen_oer.csv`, `oer/heiraten_oer.csv` und `oer/sterbefaelle_oer.csv`. Die Sterbefälle
1779–1781 stehen in KB003_3 und KB009. `oer/sterbefaelle_oer_dubletten.csv` (erzeugt `oer/sterbefaelle2csv.py` aus den
Vermerken „auch OER_KB003_3-…“) sorgt dafür, dass sie nur einmal zählen, Haupteintrag ist KB009. Das
Familiennetz (`familiennetz_oer()`) entsteht aus `oer/ofb_personen.csv` und `oer/ofb_familien.csv` (`oer/ofb_link.py`).
Es enthält auch Familien ohne Heiratseintrag, Personen-ID ist `OER00001` …, Familien-ID `OERF00001` ….
Sterbefälle kommen aus der Spalte `Tod_ID`.
`ortsnetz_ausgeben()` ist der gemeinsame Teil für Datteln, Ahsen und Oer.

**Datteln** – `bauen.py` liest `datteln/taufen_datteln.csv` und `datteln/heiraten_datteln.csv`. Das Familiennetz (`familiennetz_datteln()`) entsteht aus `datteln/ofb_personen.csv` und `datteln/ofb_familien.csv` (`datteln/ofb_link.py`, feste IDs `DAT00001` … / `DATF00001` …). Sterbefälle werden automatisch einbezogen, sobald sie vorliegen.

**Familiennetz Ahsen** – `familiennetz_ahsen()` in `bauen.py` bildet Personen und Familien aus
`ahsen/ofb_familien.csv` und nutzt für die Lage `netz_berechnen()` aus `horneburg/netzwerk.py`. Enthalten sind alle
Heiraten mit den zugeordneten Kindern. Taufen ohne zugeordnete Heirat der Eltern und Sterbefälle fehlen noch.
Personen-ID ist die feste PID `AHS00001` … aus `ahsen/pid_register.csv`, Familien-ID ist die Heirat. Suche und ältere
Links verstehen auch die Taufe (`AHS_KB009-031-03`) und die Heirat mit Rolle (`AHS_KB013-032-05:B` Bräutigam, `:F`
Braut), die Zuordnung steht in `daten/ahsen_eintraege.json`.
Welche Orte ein Netz haben, steht in `window.ofbNetze` in `index.html`. Beim Ortswechsel wird das Netz neu aufgebaut.

**Kreis Recklinghausen** – In der Ortsauswahl steht „Kreis Recklinghausen“ direkt unter Oer.
Für die Übersicht unter `#Kreis`, das Netz, die Stammbäume, Namen, Auswertungen und Quellen
gilt dieselbe Navigation wie in den Orten. Für Zeitreihen, Jahreslauf, Familiennamen, Wortwolke und
Vornamen werden die Einträge aller fünf Orte vor der Rangbildung und vor Anwendung der
Mindestfallzahlen zusammengefasst. Ein in zwei Orten eingetragener Vorgang kann zweimal vorkommen.
Die Wortwolke zeigt den Herkunftsort jeder Nennung und nutzt die zusammengeführten Personen-IDs.
Die Quellenzeitleiste trennt gleichnamige Bände nach Ort. Bei Auswertungen aus einem Teil der
Orte steht die Datengrundlage am Diagramm. Das Heiratsalter beruht auf den Einzelangaben aus
Horneburg, Datteln und Ahsen, der Abstand zum ersten Kind auf Familien aus Horneburg und Ahsen.

**Kreisnetz** – Unter „Kreis Recklinghausen“ → „Familiennetz“ oder über `#Kreis/netz/<PID>` sind die vier Ortsnetze
gemeinsam zugänglich. Die Auswahl „In mehreren Orten belegt“ führt zu den verbundenen Personen.
`kreisnetz.py` erzeugt nach den Ortsnetzen `daten/familiennetz_kreis.json` und
`daten/kreis_personen.json` für ergänzte Personenkarten. Unveränderte Karten kommen aus
den Ortspaketen. Der Parameter `netz=kreis` hält die Personenseite und die Links zu Angehörigen
in der Kreisansicht. Die Kreisansicht hat eigene PDF-Tafeln.
Zuordnungen und Prüfregeln stehen im [Verzeichnis Kreis](../kreis/README.md).

**Horneburg mit Nachbarorten** – Die Standardansicht zeigt alle zusammenhängenden Gruppen des
Kreisnetzes mit mindestens einer Person aus dem Horneburger Netz. Die Diagramme und Namen für
Horneburg bleiben ortsbezogen. Das ursprüngliche Ortsnetz ist über „Nur Horneburg“ unter
`?netz=ort#Horneburg/netz` erreichbar. Der Bau erzeugt getrennte Netze und PDF-Verzeichnisse
für Horneburg, Horneburg mit Nachbarorten (`horneburgplus`) und den Kreis. Gruppen- und
Teilgruppennummern gelten nur innerhalb der jeweiligen Ansicht und des jeweiligen Datenstands.

**Personenseite** – Die Personenkarten in Familiennetz, Stammbäumen und Beziehungsdiagrammen
verlinken auf `person.html?id=…`. Die Seite nutzt dieselben Personenpakete wie die Quellenkarte.
Sie zeigt belegte Lebensdaten, eine Zeitleiste mit Originalverweisen, verknüpfte Familienmitglieder
und Quellen einschließlich der Zuordnungsbegründungen. Familienlinks führen zu weiteren Personenseiten.
Bei widersprüchlichen Sterbedaten bleiben die einzelnen Einträge im Zeitstrahl sichtbar.

**WikiTree-Links** – Unter „Namen“ stehen die verknüpften Profile des OFB Horneburg und des Familiennetzes Ahsen.
Die Liste gruppiert nach dem OFB-Familiennamen oder sortiert nach Nachname und Vorname
bzw. nach WikiTree-ID. Bei gleicher WikiTree-ID zeigt die ID-Ansicht alle zugeordneten
OFB-Namen neben einem gemeinsamen Link. Die Daten erzeugt `ds_wikitree()` aus der OFB-Personenliste.
Für Ahsen stehen die IDs in `ahsen/wikitree_ids_manuell.csv` (Erwähnung wie in Horneburg: `T:<Taufe>:K`, `H:<Heirat>:B`/`:F`) und erscheinen in dieser Liste, im Familiennetz und auf der Personenkarte.

**Wortwolke** – Die Positionen in `wortpositionen.json` folgen der Zeichenreihenfolge
der PNG-Dateien. Diese Reihenfolge für die Klickflächen beibehalten, damit Namen in
Buchstabenlücken erreichbar bleiben. Nur die Auswahlliste alphabetisch sortieren.
Sie funktioniert auch ohne das Paket wordcloud.
Bei einer Auswahl bleibt die Wolke über der Quellenliste sichtbar. Nur der gewählte
Name bleibt farbig, auch wenn weitere Namen in seinen Buchstabenlücken stehen.
Die Liste lädt nur die Datei des ausgewählten Namens unter `daten/nennungen/`.
Der Dateiname enthält einen Hash des Inhalts, damit sich bei geänderter Rangfolge
keine Zuordnungen verschieben. Vor der Anzeige prüft die Seite Ort und Familiennamen.
Sie verwendet dieselben Rollen und Schreibvarianten wie die Familiennamenauswertung.
In Horneburg ordnen Quellen-ID und Rolle die Nennungen den Personen zu. Weitere
Namensträger aus dem OFB stehen separat darunter. Das Familiennetz markiert die
vereinigten Personen-IDs einmalig und unabhängig von der Merkliste.

Die Quellenliste öffnet sich nach Personen gruppiert, sobald Zuordnungen vorliegen.
Die Personen lassen sich nach erster Nennung (älteste zuerst), angezeigtem Namen
(A–Z) oder Anzahl der Nennungen (meiste zuerst) sortieren. Bei Gleichstand gilt
die Reihenfolge der ersten Nennung. Die Quellen je Person bleiben chronologisch.
Bei Personen mit Horneburger Netz-ID führen „Nachfahren“, „Vorfahren“ und
„Familiennetz“ vor der ersten Quellenzeile direkt zur ausgewählten Person.
„Familiennetz“ setzt diese Person zugleich auf die Merkliste, sofern sie dort noch fehlt.
Kästchen in der Wortwolke, der Personenkarte, der Verbindungsstrecke und auf den
Kacheln des Stammbaums und des Beziehungsdiagramms ändern dieselbe Merkliste.
Der Browser speichert lokal nur die Personen-IDs unter `ofb.horneburg.merkliste.v1`
und übernimmt Änderungen aus anderen Tabs. Beim Entfernen der letzten Person
entfällt der Eintrag. Ist der Browserspeicher gesperrt, gilt die Liste nur für
die geöffnete Seite. Im PNG-Export erscheinen keine Kästchen.
Das Verbindungssymbol vor dem × öffnet „Verbindung“ und übernimmt die gemerkte
Person ins erste freie Feld. Bereits ausgewählte Personen werden nur fokussiert.
Sind alle drei Felder belegt, bleiben sie unverändert. „Verbindung zeigen“ startet die Suche.
Das × im jeweiligen Suchfeld entfernt nur diese Person aus der Verbindung.
Die übrigen Felder und die Merkliste bleiben erhalten.
In Horneburg und Ahsen zählt die feste PID. Die Zeitspanne bezeichnet die Jahre
der Nennungen. Einträge ohne Zuordnung stehen separat. „Chronologisch“ zeigt dieselben
Nennungen in zeitlicher Folge und ist ohne Zuordnungen die einzige Ansicht.

Die Wortwolke lässt sich bis auf 400 % vergrößern und durch Ziehen verschieben.
Die Anordnung entsteht auf 1600 × 900 Punkten, die PNG-Datei mit 6400 × 3600 Pixeln.
Beim Wechsel des Familiennamens im selben Ort bleiben Scrollposition, Ausschnitt
und Vollbild erhalten. „Zur Quellenliste“ springt gezielt zu den Nennungen.
Zum Zoomen dienen Plus und Minus, zwei Finger oder Strg/⌘ mit Mausrad.
Ein Finger scrollt die Seite auch über der vergrößerten Wolke. Zwei Finger verschieben
den Ausschnitt. Im Vollbild genügen ein Finger zum Verschieben und das Mausrad zum Zoomen.
Bei fokussierter Wolke verschieben Umschalt- und Pfeiltasten den Ausschnitt.
„Einpassen“ oder die Taste 0 zeigt wieder das ganze Bild.

**Teilgruppen im Familiennetz** – Eine farbige Linie verbindet eine Person mit einer
Familie in einer anderen Teilgruppe. Jedes Ende trägt die Farbe seiner Teilgruppe.
In der Gruppenübersicht hebt die Maus die direkten Nachbarn hervor. Nach Auswahl
einer Teilgruppe sind dieselben Nachbarn unter dem Netz verlinkt. Grundlage sind
die Kanten im Netz. Mehrere Kanten zur selben Gruppe ergeben nur einen Link.

**Navigation im Familiennetz** – „Zurück“ neben dem Vollbildschalter und „Zurück“ am
Navigationspfad verwenden denselben Verlauf. Ohne vorherigen Schritt im Netz geht
es zur übergeordneten Gruppe. Der Pfeil ↑ führt unabhängig vom Verlauf eine Ebene
im angezeigten Pfad höher. Im Gesamtnetz ist er deaktiviert. Das Vollbild bleibt dabei geöffnet.

**Zeitstrahl und Stammbäume** – Das Familiennetz erhält für jede Person mit datierten eigenen
Ereignissen den Zeitraum `lebensjahre[PID] = [erstes Jahr, letztes Jahr]`. Beide Grenzen zählen.
Bei widersprüchlichen Sterbejahren entfällt der Tod als Grenze. Begräbnisse und Erwähnungen als
Elternteil zählen nicht als eigener Lebensbeleg. Auswärtige Taufen werden über die eigene Taufe
im GEDCOM-Export erkannt. Die Vorfahren- und Nachfahrenansicht nutzt dieselbe Personenkarte wie
das Netz. Ein Wechsel der Ausgangsperson im Baum verändert die Auswahl im Netz nicht.
Heiraten zwei Nachfahren der Ausgangsperson untereinander (z. B. Cousin und Cousine), steht das Paar
mit seinen Kindern im Nachfahrenbaum nur einmal (Wunsch Jörg 12/2026). Beide Partner sind mit ihren Eltern
verbunden, ihre Zweige rücken dafür nebeneinander. Stehen die Partner in verschiedenen Generationen oder
haben beide weitere Ehen, bleibt es bei der doppelten Darstellung mit Hinweis im Kopf.
Im Vorfahrenbaum stehen gemeinsame Vorfahren beider Elternteile ebenso nur einmal, ihre Kinder hängen an
einer Geschwisterlinie. Auch hier bleibt bei verschieden langen Abstammungslinien die doppelte Darstellung.
Oben rechts zeigt jede Stammbaumkarte die Gesamtzahl der Quellen und darunter in Klammern
die darin enthaltenen „Weiteren Familienbelege“ aus der Personenkarte.
Beide Werte stehen in `quellenanzahl[PID] = [gesamt, familienbelege]`.
Eigene Einträge, weitere Familienbelege und Verweise in Zuordnungsnotizen zählen zusammen
einmal je Quellen-ID. Archivakten zählen einmal je Signatur. WikiTree-Profillinks zählen nicht mit.
Die Personenkarte zeigt alle zugeordneten WikiTree-Profile unter der OFB-ID. In der Vorfahren-
und Nachfahrenansicht führt das Logo zum ersten hinterlegten Profil. Die Grafik stammt aus
den [zur Verwendung freigegebenen WikiTree-Logos](https://www.wikitree.com/wiki/Space:WikiTree_Images_New).

**Verbindung** – Die dritte Person ist optional. Bei drei Personen wird die gewählte
Suchart auf jedes Paar einzeln angewendet. Das Netz hebt die gefundenen Wege gemeinsam
hervor. Blau verbindet Person 1 und 2, Grün 1 und 3, Violett 2 und 3.
Auf gemeinsamen Strecken laufen die Farben nebeneinander. Jedes verbundene Paar hat ein eigenes Beziehungsdiagramm mit PNG-Export.

**Ortsstammbäume** – Bei jedem vollständigen Bau erzeugt `ortsstammbaum.py`
je Ort A0-Tafeln für die 15 größten Gruppen und Teilgruppen zusammen.
Maßgeblich ist die Personenzahl im Familiennetz ohne Auswärtige. Bei gleicher
Größe kommt zuerst Gruppe 1, danach entscheiden Titel und Kennung.
Das Netz enthält weiter alle Gruppen. Nur für die im Feld `ortsstammbaeume`
aufgeführten Kennungen erscheint ein PDF-Link. Die Links unter dem
Netz und in der Rubrik „Ortsstammbäume“ öffnen dieselbe Datei unter
`ortsstammbaeume/<ort>/g<Nr>.pdf` oder `t<Nr>.pdf`. Die Nummern gelten nur
innerhalb eines Datenstands. Das Verzeichnis `daten/ortsstammbaeume.json`
enthält die Familiennamen der ausgewählten Stammbäume für die Suche.
Auswärtige werden getrennt ausgewiesen. Für Teilgruppen
werden nur Kanten mit beiden Endpunkten in der Teilgruppe übernommen.

Partner stehen in derselben Spalte, Kinder weiter rechts. Bei unterschiedlich
langen Abstammungswegen überspringen Linien Generationen. Die Kennungen auf
der Tafel verbinden Eltern mit Kindern und sind wie die Registerfelder
anklickbar. Ein Widerspruch in der Generationenfolge stoppt den Bau.
Mit `--ohne-netz` entfallen auch die PDFs. Lokaler Test mit
`python -m unittest discover -s website -p "test_ortsstammbaum.py"`.

## Lokal ansehen
```
pip install numpy wordcloud "scipy>=1.9" "reportlab>=4.4,<5"   # einmalig
python3 website/bauen.py
cd website/_site && python3 -m http.server 8000   # dann http://localhost:8000
```

## Regeln für Änderungen (alle Agenten)
1. **Zahlen nie von Hand in die Seite schreiben.** Neue Auswertungen gehören als Funktion `ds_…` in `bauen.py`. Die Datei kommt in `dash.js` unter `QUELLEN`, gezeichnet wird in `index.html` mit `dash.draw('name', (el) => …)` und einem Element `data-draw="name"`.
2. **Quelldaten bleiben unverändert.** Zusammenfassen von Schreibweisen gibt es nur in `bauen.py` und den Zuordnungsdateien. Eine neue Todesursache ohne Zeile in `todesursachen_gruppen.csv` meldet `bauen.py` beim Lauf, sie wird dann von Hand einer Gruppe zugeordnet. Ebenso meldet `python3 horneburg/berufe.py` unbekannte Wörter nach „Vater“; echte Berufe kommen in `berufe_gruppen.csv`. Jede neue Zeile in `namensgruppen.csv` braucht eine Begründung. Was Jörg nicht geprüft hat, ist als Vorschlag zu kennzeichnen.
3. **Stand eines Buchs** (`offen`/`erfasst`/`ergänzend`/`ausgeschlossen`) steht in `quellen_stamm.csv`. „in Arbeit (x von y Bildern)“ ergibt sich automatisch aus `agenten/fortschritt.txt`. Ist ein Buch fertig, setzt man `Stand` auf `erfasst`.
4. **Keine Bilder von Matricula** auf der Seite (CC BY-NC-ND), nur Links. Bei Material aus dem Landesarchiv NRW gehört der Lizenzhinweis CC BY-SA 4.0 dazu.
5. Vor dem Commit `python3 website/bauen.py` laufen lassen (muss ohne Fehler durchlaufen) und die Seite einmal im Browser öffnen: Die Konsole muss ohne Fehler bleiben.
6. Arbeiten in einem eigenen Branch, Pull Request auf `main`. Erst nach dem Merge ändert sich die öffentliche Seite.

**Auswärtige Personen und Familien** (Horneburg, PIDs `A…`, FIDs `FA…`, Spalte `Auswaertig = J` in `ofb_personen.csv`/`ofb_familien.csv`, GEDCOM-Tag `_AUSW`): Sie stammen aus Kirchenbüchern anderer Pfarreien (`horneburg/auswaertige_eintraege.csv`) und verbinden nur Teilbäume. Im Familiennetz erscheinen sie hohl mit gestricheltem Rand, ihre Verbindungen gestrichelt; in keiner Statistik zählen sie mit (mit Jörg abgestimmt 12/2026). Neue Auswertungen lesen Horneburg deshalb über `hor_ofb("ofb_personen.csv")` bzw. `hor_ofb("ofb_familien.csv")` in `bauen.py`.

**Farbskala der Heatmaps:** einheitlich `window.ofbFarbe` in `seite/index.html`, Rot (wenig) → Gelb → Grün (viel), von Jörg 12/2026 gewünscht. Rot–Grün ist für Menschen mit Rot-Grün-Schwäche schwer zu unterscheiden, deshalb stehen in den Kästchen bzw. im Tooltip immer auch die Zahlen.
