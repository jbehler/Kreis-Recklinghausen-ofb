# Kreisnetz Recklinghausen

Die Ansicht verbindet die bestehenden Netze von Horneburg, Datteln, Ahsen und Oer beim Bau der Website. Waltrop kann folgen, sobald Personen und Familien mit eigenen IDs vorliegen. Die Ortsregister, ihre Entscheidungen und ihre Statistiken bleiben unabhängig.

## Eine Person verbinden

1. In beiden `pid_register.csv` die Person anhand von Eintrag **und Rolle** bestimmen. Datum, Namen, Eltern und weitere Lebensereignisse prüfen. Bei einem auswärtigen Auszug die Position auf dem Bild mit der aktuellen Erfassung vergleichen.
2. In [verknuepfungen.csv](verknuepfungen.csv) für das Paar beide Ortsnamen, PIDs und Erwähnungen aus den Registern eintragen. Im deutschen Begründungstext beide Quellen als `[[ID]]` nennen. Für denselben Beleg in zwei Registern genügt ein Verweis. Kein Semikolon im Text.
3. `AUTO` kennzeichnet einen anhand konkreter Belege eindeutigen Abgleich. `J` steht für eine bestätigte Entscheidung. `Vorschlag` und leere Entscheidungen bleiben außerhalb des Kreisnetzes. `N` und `VERBOTEN` sperren auch Verbindungen über weitere Orte. Entscheidungen erhalten. Vor einer Änderung die bisherigen Entscheidungen beider Ortsbücher prüfen.
4. Vom Projektverzeichnis aus `python -m unittest discover -s website` und `python website/bauen.py` ausführen. In der lokalen Website die Person unter beiden IDs aufrufen und Familie, Zeitstrahl und Beleglinks prüfen.

Für einen neuen Treffer braucht es eine Zeile in der Tabelle. Der Bau schließt aus Namensgleichheit, übereinstimmenden WikiTree-IDs oder identischen Quellen-IDs allein keine neuen Identitäten. Er folgt den PID-Verläufen und prüft die Rolle im heutigen Register. Fehlt eine Person, wurde sie aufgeteilt oder passen die Rollen nicht mehr, ist eine erneute Quellenprüfung erforderlich.

## Gemeinsame Ansicht

Die Kreisansicht bildet aus den freigegebenen Paaren zusammenhängende Gruppen von Orts-IDs. Pro Gruppe bleibt eine bestehende PID als Anzeigeschlüssel. Vorrang haben reguläre Orts-IDs vor auswärtigen Horneburger IDs, danach gilt die Reihenfolge Horneburg, Datteln, Ahsen, Oer. Die anderen aktiven Orts-IDs führen zur gleichen Person. Die Zuordnung ist aus der Tabelle reproduzierbar.

Der Bau stoppt bei gesperrten Verbindungen, zwei aktuellen PIDs desselben Orts in einer Gruppe, abweichenden Lebensdaten zwischen den Karten, unvereinbaren Elternfamilien oder einem neuen Abstammungskreis. Abweichende Daten in den einzelnen Originalbelegen bleiben sichtbar. Familien mit demselben vollständigen Elternpaar werden ortsübergreifend zusammengeführt. Ein gemeinsamer Elternteil allein genügt nicht. Die lokalen Bezeichnungen und Belege bleiben auf den Ortsseiten erhalten.

## Besonderheiten der ersten Übernahme

- Bei Michalak und Drüing ist die bisherige Horneburger Kennung `AHS_KB019-015-03` für die Heirat vom 16.11.1895 in der Kreisansicht auf [[AHS_KB019-015-11]] abgebildet. Der dritte Eintrag auf dem Bild gehört in Ahsen zu Albers und Kemmann vom 27.6.1893. Die [Buchseite](https://data.matricula-online.eu/de/deutschland/muenster/ahsen-st-marien/KB019/?pg=15) enthält beide Trauungen. Die bestätigten Horneburger Zuordnungen zu [[HOR_KB008_1-015-02]] bleiben bestehen.
- Bei Joseph Hermann Lucas ist die Dattelner Taufe [[DAT_KB019-042-06]] über dieselbe Kindrolle eingebunden. Die Dattelner Heirat [[DAT_KB020-125-04]] steht dort noch unter einer zweiten PID. Erst die Dublette vor Ort klären, danach die Verknüpfung erneut prüfen. Ähnliche Mehrfachzuordnungen bei Michels und Sindern sind noch offen.
- Das Horneburger OFB führt die beiden Ehen der Maria Catharina Otte genannt Droste weiterhin getrennt. Nur die Braut von 1862 ist über den Geburtstag mit der Oerer Taufe verbunden. Die Zuordnung der zweiten Ehe und des Sterbefalls gehört in die Horneburger Bearbeitung.
- Bereits im Ortsnetz dargestellte auswärtige Familien behalten ihren lokalen Bearbeitungsstand. Insbesondere begründet ein ungeprüfter Ahsener Vorschlag allein keine Identität mit einer Dattelner PID.
