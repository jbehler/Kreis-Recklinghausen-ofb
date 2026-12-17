# Blindtest der Kurzform mit GPT-6.2 Sol

Am 17. Dezember 2026 las GPT-6.2 Sol mit mittlerem Denkaufwand zehn bereits erfasste Doppelseiten aus Horneburg und Datteln. Der separate Lesedurchgang erhielt den Zeitraum und das Buch, den neutralen Kurzauftrag und die Bildausschnitte. Er hatte keinen bisherigen Chatverlauf und öffnete keine Referenzlesungen. Die Prüfung der ersten Antworten erfolgte getrennt. Bestehende Kirchenbucheinträge blieben unverändert.

## Ergebnis

Alle zehn Bildzählungen stimmen mit der Referenz überein. Unter 102 Taufen fand das Vergleichsskript 101 Paare. Bei [Horneburg KB001_1, Bild 4](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB001_1/?pg=4) blieb Position 8 auf beiden Seiten ohne automatische Zuordnung. Sie geht nicht in die Feldquote ein.

| Gruppe | Taufen | Gleich | Ähnlich | Abweichend | Fehlt | Gleich oder ähnlich | Abweichend ohne Unsicherheitsvermerk |
|---|---:|---:|---:|---:|---:|---:|---:|
| Frühe Handschriften 1651–1665 | 18 | 52 | 13 | 15 | 1 | 80,2 % | 7 |
| Fließtext 1698–1782 | 36 | 155 | 79 | 18 | 0 | 92,9 % | 11 |
| Tabellen 1824–1885 | 48 | 348 | 47 | 9 | 0 | 97,8 % | 6 |
| **Gesamt** | **102** | **555** | **139** | **42** | **1** | **94,2 %** | **24** |

Die Quote ist 694 von 737 gewerteten Feldern. Davon sind 555 nach Normalisierung gleich und 139 ähnlich. Ein Ähnlichkeitswert ab 0,8 genügt. Das Skript fasst die Paten zu einem Vergleichsfeld zusammen. 66 unsichere Referenzfelder und ein zusätzliches Feld bleiben außerhalb der Quote. Randvermerke, Berufe, Koordinaten und die neun sonstigen Einträge sind nicht Teil der Feldbewertung.

Die 24 unmarkierten Abweichungen sind Prüffälle. Zum Beispiel beeinflussen lateinische Fallformen und längere Patenzusätze den Vergleich. In sieben Fällen betrifft die unmarkierte Abweichung das Taufdatum. Bei [Datteln KB024, Bild 71, Nr. 7](https://data.matricula-online.eu/de/deutschland/muenster/datteln-st-amandus/KB024/?pg=71) nennt die Erstlesung den 14. Januar 1861 bei einer Geburt am 15. Januar. Die daraufhin ergänzte Plausibilitätsprüfung meldet diesen Widerspruch. Der vergrößerte Ausschnitt stützt den 17. Januar in der Referenz. Die Blindantwort blieb für die Auswertung unverändert.

## Aufwand und Textmenge

Das [Protokoll](antworten/gpt-6.2-sol-mittel/aufwand.csv) enthält zusammen 405 Sekunden für die einzelnen Bilder und sieben Zusatzansichten. Die Zeiten sind vom lesenden Modell protokolliert. Die Tabelle vergleicht jeweils die gleiche Lesung mit ihrer automatisch erzeugten Langform. Für den Vergleich zählen die Taufzeilen samt Kurzformköpfen. Die neun Notizen unter Sonstiges sind aus beiden Spalten ausgeschlossen.

| Bild | Taufen | Sekunden | Kurzform in Tokens | Langform in Tokens | Gleich oder ähnlich |
|---|---:|---:|---:|---:|---:|
| HOR_KB001_1_004 | 10 | 33 | 694 | 934 | 77,3 % |
| HOR_KB001_1_020 | 8 | 43 | 601 | 779 | 83,8 % |
| HOR_KB001_1_047 | 13 | 39 | 842 | 1.163 | 90,8 % |
| HOR_KB002_1_025 | 8 | 37 | 710 | 894 | 94,9 % |
| HOR_KB003_007 | 15 | 54 | 1.082 | 1.433 | 93,2 % |
| HOR_KB003_049 | 9 | 46 | 893 | 1.125 | 98,8 % |
| HOR_KB006_1_019 | 10 | 42 | 1.037 | 1.297 | 98,8 % |
| HOR_KB007_041 | 7 | 27 | 681 | 845 | 96,7 % |
| DAT_KB024_071 | 10 | 38 | 987 | 1.247 | 96,2 % |
| DAT_KB028_005 | 12 | 46 | 1.129 | 1.445 | 97,9 % |
| **Gesamt** | **102** | **405** | **8.656** | **11.162** | **94,2 %** |

Die Kurzform spart geschätzt **2.506 Texttokens oder 22,5 %**. Mit den neun sonstigen Einträgen umfassen die zehn Kurzdateien zusammen rund 8.926 Tokens. Die gemeinsame AGENTS.md sank separat von rund 10.447 auf 1.678 Tokens. Die ausgelagerten Anleitungen kommen bei Bedarf hinzu.

Gezählt wurde lokal mit der öffentlichen Wortliste `o200k_base` und einer Nachbildung der Tokenisierung. Für den Langtext wurden die Einträge mit `erfassung/kurz.py`, Funktion `langzeile`, erweitert. Beide Textvarianten haben einen einfachen Zeilenumbruch je Zeile. Die Zahlen sind Schätzungen. Bildtokens, Toolaufrufe, interne Modellberechnungen und die tatsächliche Abrechnung des Gesamtlaufs sind unbekannt.

## Einordnung

Bei erneuter Auswertung der alten GPT-6-Antworten mit derselben aktuellen Referenz und demselben Vergleichsskript ergeben sich 705 von 737 gleichen oder ähnlichen Feldern (95,7 %) und 11 unmarkierte Abweichungen. Die Tabellen erreichen dort 97,5 %, die frühesten Bilder 87,7 %. Die alte Ergebnisdatei wurde nicht überschrieben. Modell, Bildaufbereitung und Aufgabenformat unterscheiden sich. Der Vergleich isoliert daher keine Ursache für den Qualitätsunterschied.

Für Tabellen eignet sich die Kurzform zur Erstlesung mit anschließender Bildprüfung. Bei frühen Handschriften auch scheinbar sichere Daten und Namen nachlesen. Für Einzelfälle stehen [Feldauswertung](ergebnis_gpt-6.2-sol-mittel.csv), [unveränderte Antworten](antworten/gpt-6.2-sol-mittel/) und [Quellenlinks](testbilder.csv) bereit.

Erneut auswerten mit `python -X utf8 modelltest/vergleich.py gpt-6.2-sol-mittel`. Der [Ablauf](../erfassung/README.md) beschreibt die Trennung von Blindlesung und Auswertung.
