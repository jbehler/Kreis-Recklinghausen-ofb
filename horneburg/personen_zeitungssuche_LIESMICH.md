# personen_zeitungssuche.csv – OFB Horneburg (Westfalen)

Auszug aus dem Ortsfamilienbuch Horneburg (kath. Kirchenbücher St. Maria Magdalena 1642–1924, Matricula; Standesamt Waltrop 1874–1938, Landesarchiv NRW Abt. Ostwestfalen-Lippe, P 9/13).
Enthalten: 4.182 Personen (Stand 20.12.2026), die nach 1850 gelebt haben oder gelebt haben können (letztes Ereignis ab 1850, oder geboren ab 1775 ohne bekannten Tod). Wer vor 1850 gestorben ist, fehlt.
Format: Semikolon, UTF-8 (mit BOM), eine Zeile pro Person.

| Spalte | Inhalt |
|---|---|
| PID | Personennummer im OFB (I00001 …), fester Schlüssel der Person (seit 12/2026, `pid_register.csv`) – bei Funden bitte angeben |
| Familienname, Vornamen | beste Namensform (Taufname bevorzugt) |
| Namensvarianten | alle Schreibweisen aus den Quellen |
| Suchnamen | Familiennamen-Teile für die Suche (auch „genannt“-Namen und Geburtsnamen) |
| Taufe | Taufdatum (ISO) |
| Geburt_lt_Angabe | Geburtsdatum aus Heirats-/Sterbeeintrag oder „ca. Jahr“ aus Altersangabe (mit Quell-ID) |
| Tod, Sterbeort | Sterbedatum und -ort (Standesamt) |
| Ereignisse_von_bis | erstes und letztes Jahr, in dem die Person in den Quellen vorkommt |
| Beruf_Stand, Wohnort_Adresse | aus Heirats-, Sterbe- und Taufeinträgen (ab 1910 Straßen in Horneburg: Hauptstraße, Kreuzstraße, Im Ort, Am breiten Teich, Schulstraße, Grenzstraße …) |
| Ehepartner, Eltern | Name (PID) und Heiratsdatum |
| Kinder | Name und Taufjahr |
| Quellen_IDs | Eintrags-IDs: KB… = Kirchenbuch (Matricula), STA_H/STA_S = Standesamt Waltrop Heirat/Sterbefall |

Hinweise: Lesungen mit „?“ sind unsicher. Horneburg gehörte bis 1974 zum Amt Waltrop (heute Datteln).
