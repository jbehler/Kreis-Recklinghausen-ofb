# Auftrag: Taufen Horneburg gegen die Taufregister prüfen (Dez. 2026)

Ziel: Lesefehler bei Familiennamen finden. Die alphabetischen Register (20. Jh.) nennen je Familienname die Seiten (KB_Seite) im Taufbuch.
Für jede Taufe prüfen, ob ihr Familienname (Vater, sonst Mutter) auf ihrer Seite im Register steht – und umgekehrt, ob jeder Registereintrag (Name + Seite) eine Taufe findet.

## Quellen
- `horneburg/agenten/register_teil1.txt` – Register 1642–1712 (KB001_1), nur A bis Hilberg
- `horneburg/agenten/register_teil2.txt` – Register 1712–1778 (KB002_1), nur A bis Körver
- `horneburg/register_R001_RT.csv` – Register R001_RT (Spalten Teil;Bild;Name;Varianten_Verweise;Seiten)
- `horneburg/register_KB003_RT.csv` – Register zu KB003 ab 1779 (Name, Jahr, KB_Seite); Vollständigkeit zuerst prüfen
- `horneburg/taufen.csv` – Spalten Signatur, KB_Seite, Vater_Nachname, Mutter_Nachname, Ausschnitt, Link

## Vorgehen
1. Skript `horneburg/register_pruefung.py` schreiben (nur lesen, keine Daten ändern). Vorsicht beim Parsen: Seitenangaben wie „21(2x)“, „17a“, „~55“, Namen mit Klammern „Be(h)ler(s)“, „Ha(h)ne“, „Doe(h)ne“ (beide Formen erzeugen), Seitenbereiche „56-57“ in taufen.csv.
2. Namensvergleich tolerant (Lautcode/Normalisierung nur im Skript: ck/k, c/k, y/i, th/t, Doppelbuchstaben, Endung -s), Taufen außerhalb des Buchstabenbereichs des Registers nicht werten.
3. Ausgabe `horneburg/register_abweichungen.csv`: ID; Signatur; KB_Seite; Lesung; Register_Namen_auf_Seite; Art (nicht_im_Register / Register_ohne_Taufe / aehnlich); Ähnlichster_Registername; Link; Ausschnitt. Sortiert nach Seite.
4. Probelauf Dez. 2026 (grob) fand u. a.: S. 70 „Huxel?“ ↔ Register „Hurel“; S. 75 „?an“ ↔ „Joeman“; S. 41/49 „Hemman?“, S. 69 „Herman?“, S. 93 „Kenneman?“ nicht im Register.
5. Ergebnis Jörg vorlegen (Anzahl je Art, die eindeutigsten Fälle mit Link). **Korrekturen in taufen.csv nur nach Jörgs Entscheidung am Bild**, dann mit Vermerk „Nachname lt. Register …“ und `ofb_link.py` (PYTHONHASHSEED=0) + `pruefe.py`.
