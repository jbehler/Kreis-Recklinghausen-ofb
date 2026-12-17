# Website

**Website** (alle Agenten dürfen sie ändern, Regeln in `website/LIESMICH.md`)
1. Seite in `website/seite/` bzw. Auswertungen in `website/bauen.py` ändern, keine Zahlen von Hand.
2. `python3 website/bauen.py` muss fehlerfrei laufen, Seite lokal ansehen (`cd website/_site && python3 -m http.server`).
3. Pull Request auf `main`; nach dem Merge baut `.github/workflows/website.yml` die Seite neu und veröffentlicht sie.
4. Ist ein Buch fertig erfasst, in `website/quellen_stamm.csv` den Stand auf `erfasst` setzen.
## Stand (Dezember 2026)

- Website (Dez. 2026): ersetzt das Claude-Artefakt „Ortsfamilienbuch Horneburg – Übersicht“, damit Claude, ChatGPT und Gemini sie pflegen können. Quelle `website/`, Veröffentlichung über GitHub Pages (Workflow `website.yml`). Vor dem Start muss Jörg das Repository öffentlich schalten und unter Settings → Pages die Quelle „GitHub Actions“ wählen.

- Todesursachen (Dez. 2026): Kirchenbücher nennen 1810–1909 meist eine Ursache (989 Einträge), davor/danach kaum, das Standesamt nie. Zuordnung der 226 Schreibweisen zu Gruppen in `website/todesursachen_gruppen.csv` (Vorschlag, Jörg prüft noch). Mit Jörg abgestimmt: ganze Pfarrei, Auszehrung und Schwindsucht getrennt, „Schwäche“ nach Alter geteilt (unter 1 Lebensschwäche, ab 50 Altersschwäche), bei mehreren Ursachen zählt die erste. Website-Abschnitt „Todesursachen nach Jahrzehnt und Alter“ mit Zusatzzeile „Mutter starb um eine Geburt“: Frauen ±42 Tage um den Tod ihres Kindes unter 1 Jahr oder ≤42 Tage nach einer Geburt, dazu alle mit Ursache Kindbett; gezählt werden OFB-Verknüpfung, Name der Mutter im Sterbeeintrag des Kindes oder J von Jörg, nur gleicher Nachname = Vorschlag (`horneburg/mutter_kind_tod_pruefung.csv`). Kinder ohne Taufe sind im OFB nie mit einer Familie verknüpft, deshalb findet die reine OFB-Auswertung nur wenige Fälle.
