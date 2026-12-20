# Juden-Personenstandsregister Bürgermeisterei Datteln (LAV NRW OWL, P 8 Nr. 30)

**Quelle:** Landesarchiv NRW Abt. Ostwestfalen-Lippe, P 8 Nr. 30 – Zivilregister der Israeliten, Datteln Kr. Recklinghausen, mit den Orten Ahsen, Datteln, Flaesheim, Horneburg, Waltrop. Jahrgänge 1822–1835, 1837–1842, 1845–1846 (1836, 1843, 1844 fehlen laut Bleistiftvermerken). Duplikate der Bürgermeisterei, ab 1838 vom Bürgermeister in Waltrop beglaubigt.

- METS: https://www.landesarchiv-nrw.de/digitalisate/Abt_Ostwestfalen-Lippe/P8/~000/00030/mets.xml
- DFG-Viewer: https://dfg-viewer.de/show/?tx_dlf[id]=https%3A%2F%2Fwww.landesarchiv-nrw.de%2Fdigitalisate%2FAbt_Ostwestfalen-Lippe%2FP8%2F%7E000%2F00030%2Fmets.xml
- Digitalisate CC BY-SA 4.0 (nicht eingecheckt), Erschließung CC0. Zitierform „LAV NRW OWL, P 8 Nr. 30“.
- Bilder neu laden: `python3 horneburg/lav_dl.py <METS-URL> juden/scans` (71 Doppelseiten, `scans/LAV_P8_00030/index.csv` enthält je Bild den DFG-Link).

**IDs:** `JUD_P8-030-<Bild dreistellig>-<Nr. zweistellig>`, z. B. `JUD_P8-030-010-02`.

**Stand:** `uebersicht_P8_030.csv` – je Bild Jahr, Art (G Geburten, H Heiraten, T Todesfälle, S Scheidungen, Titel/Deckel), Wohnorte, Zahl der Einträge, Bemerkungen. Einzelerfassung in `geburten_P8_030.csv`, `todesfaelle_P8_030.csv`, `heiraten_P8_030.csv` (ID aus Bild und Position, Spalte `Nr` = Nummer der Quelle). Vollständig erfasst (53 Geburten, 25 Todesfälle, 3 Heiraten, keine Scheidungen). Das Anschreiben Bild 53 ist kein eigener Eintrag, seine Abweichungen stehen in der Bemerkung zu JUD_P8-030-052-01 und -02.

Hinweise aus der Übersicht:
- 1822–1826 Fließtext bzw. einfache Tabellen, ab 1827 einheitliche Tabellen „Familien-Register“ (Geburten, Heirathen, Ehescheidungen, Todesfälle).
- Bild 53 ist ein Anschreiben, das die beiden Sterbefälle 1838 von Bild 52 wiederholt (keine zusätzlichen Fälle).
- Bild 47 (Todesfälle 1835, 4 Einträge) widerspricht dem Randvermerk auf Bild 45, dort heißt es, Sterbefälle seien nicht vorgekommen? (Lesung unsicher).
- Bild 69: Bemerkung zum Vater, offenbar Namenswechsel Levy zu Löwenberg? – wichtig für Verknüpfungen.
