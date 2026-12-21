#!/usr/bin/env python3
"""Entscheidungsseite (entscheidungsseite/STANDARD.md) für unsichere Lesungen in P 8 Nr. 124 und 125.
python3 juden/entscheidung_lesungen.py <arbeitsordner>
Grundlage ist juden/lesungen_P8_124_125.csv (Hauptquelle, Spalten Entscheidung/Lesung_Joerg/Kommentar_Joerg).
Erwartet die Bilder in juden/scans/LAV_P8_00<Band>/ (laden mit den index.csv-URLs). Seite entsteht in <arbeitsordner>/site."""
import csv, json, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / 'entscheidungsseite'))
from seite import ausschnitt, bauen
S = Path(sys.argv[1]); Z = S / 'site'

def idx(band):
    return {r['Bild']: r for r in csv.DictReader(open(R/f'juden/scans/LAV_P8_00{band}/index.csv', encoding='utf-8-sig'), delimiter=';')}
IDX = {b: idx(b) for b in ('112', '124', '125')}

# Bildausschnitte je ID: (Band, Bild, Box als Anteile), erster Eintrag = Hauptquelle
BILDER = {
 'JUD_P8-124-167-01': [('124', 167, (.5, .05, .97, .55)), ('124', 178, (.5, .05, .97, .7))],
 'JUD_P8-124-183-02': [('124', 183, (.5, .35, .97, .75))],
 'JUD_P8-124-182-01': [('124', 182, (.5, .05, .97, .72)), ('125', 118, (.5, .35, 1, .78))],
 'JUD_P8-124-184-01': [('124', 184, (.17, .27, .52, .63)), ('125', 118, (.5, .35, 1, .78))],
 'JUD_P8-125-012-01': [('125', 12, (.5, .1, .97, .6)), ('125', 118, (.5, .35, 1, .78))],
 'JUD_P8-125-118-04': [('125', 118, (.5, .35, 1, .78)), ('124', 182, (.5, .05, .97, .72))],
 'JUD_P8-125-010-02': [('125', 10, (.5, .5, .97, .95))],
 'JUD_P8-125-011-02': [('125', 11, (.48, .62, .92, .96)), ('125', 12, (.03, .05, .52, .3))],
 'JUD_P8-125-027-01': [('125', 27, (.5, .05, .97, .75))],
 'JUD_P8-125-028-01': [('125', 28, (.5, .12, .97, .75)), ('112', 9, (.5, 0, 1, 1)), ('125', 79, (.5, .5, .97, .95))],
 'JUD_P8-125-028-02': [('125', 28, (.5, .7, .97, .97)), ('125', 29, (.03, .03, .52, .4))],
 'JUD_P8-125-033-01': [('125', 33, (.5, .05, .97, .95))],
 'JUD_P8-124-100-02': [('124', 100, (.5, .05, .97, .62))],
 'JUD_P8-125-055-01': [('125', 55, (.5, .05, .97, .55))],
 'JUD_P8-125-144-01': [('125', 144, (.5, .1, 1, .95))],
 'JUD_P8-125-179-03': [('125', 179, (.5, 0, 1, .55))],
 'JUD_P8-125-146-01': [('125', 146, (.25, .08, .6, .5)), ('125', 144, (.5, .75, 1, 1)), ('112', 9, (.5, 0, 1, 1))],
 'JUD_P8-125-139-02': [('125', 139, (.25, .38, .62, .78)), ('112', 15, (0, 0, .5, 1))],
 'JUD_P8-125-139-01': [('125', 139, (.25, .05, .62, .42))],
 'JUD_P8-125-116-03': [('125', 116, (.5, .6, 1, 1)), ('125', 118, (0, 0, .56, .3))],
 'JUD_P8-125-188-01': [('125', 188, (.5, .2, 1, .75))],
}
FARBE = 'abc'
zeilen = list(csv.DictReader(open(R/'juden/lesungen_P8_124_125.csv', encoding='utf-8-sig'), delimiter=';'))
eintraege, nach_id = [], {}
for z in zeilen:
    i = z['ID']
    if i not in nach_id:
        k = z['Nr']
        bilder = []
        for n, (band, b, box) in enumerate(BILDER[i]):
            r = IDX[band][str(b)]
            ziel = f'img/{k}_{FARBE[n]}.jpg'
            ausschnitt(R/f'juden/scans/LAV_P8_00{band}'/r['Datei'], box, Z/ziel, grau=True)
            bilder.append({'quelle': f'LAV NRW OWL, P 8 Nr. {band}, Bild {b}', 'datei': ziel, 'link': r['DFG_Link'],
                           'linktext': 'im DFG-Viewer', 'farbe': FARBE[n]})
        e = {'id': i, 'k': k, 'bilder': bilder, 'felder': []}
        nach_id[i] = e; eintraege.append(e)
    werte = [{'quelle': 'bisher', 'text': z['Bisher'], 'farbe': 'a'}]
    if z['Vergleich']:
        werte.append({'quelle': z['Vergleich_Quelle'], 'text': z['Vergleich'], 'farbe': 'b'})
    nach_id[i]['felder'].append({'feld': z['Feld'], 'werte': werte, 'ergebnis': z['Einschaetzung'], 'hinweis': z['Hinweis']})
daten = {'titel': 'Lesungen Zivilregister der Israeliten (P 8 Nr. 124 und 125)', 'kennung': 'lesungen_juden_p8_124_125',
  'hinweis': 'Je Fall: oben (rot) der Eintrag selbst, darunter (blau, grün) Vergleichsstellen aus anderen Einträgen derselben Familie.\n'
             'Übernehmen: bei gestützt bzw. vorschlag wird die Vergleichsform bzw. Verknüpfung übernommen und das ? entfernt, bei unklar oder widerspruch gilt die bisherige Lesung als bestätigt.\n'
             'Beibehalten: bleibt wie bisher mit ?. Eigene Lesung: dein Text gilt.\n'
             'gestützt = eine andere Stelle hat die Form deutlich. unklar = nur das Original hilft. widerspruch = zwei Angaben im Eintrag passen nicht zusammen.',
  'lizenz': 'Landesarchiv NRW Abt. Ostwestfalen-Lippe, P 8 Nr. 112, 124 und 125, CC BY-SA 4.0.',
  'optionen': [{'w': 'J', 'text': 'Übernehmen'}, {'w': 'N', 'text': 'Beibehalten'}, {'w': 'E', 'text': 'Eigene Lesung', 'eingabe': True}],
  'pakete': [{'paket': '1', 'titel': 'Namen, Daten und Zuordnungen', 'quelle': 'juden/lesungen_P8_124_125.csv', 'eintraege': eintraege}]}
bauen(daten, Z)
print(len(eintraege), 'Fälle,', len(zeilen), 'Felder')
