#!/usr/bin/env python3
"""Entscheidungsseite (entscheidungsseite/STANDARD.md) für die Querverweise mit Ziel JUD_ aus querverweise.csv.
python3 juden/entscheidung_querverweise.py <arbeitsordner>
Erwartet <arbeitsordner>/qvbild/STA_<Band>_<Bild>.jpg (Bild_URL aus horneburg/scans/LAV_P9-13_0<Band>/index.csv)
und die Ahsener Bilder in ahsen/scans/KB003 (ahsen/bilder_laden.py). Seite entsteht in <arbeitsordner>/qvseite/site."""
import csv, json, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / 'entscheidungsseite'))
from seite import ausschnitt, bauen
S = Path(sys.argv[1])  # Arbeitsordner außerhalb des Repositorys, darin qvbild/ mit den Standesamtsbildern
Z = S / 'qvseite/site'
JIDX = {r['Bild']: r for r in csv.DictReader(open(R/'juden/scans/LAV_P8_00030/index.csv', encoding='utf-8'), delimiter=';')}
JBOX = {'039': (0, .14, 1, .5), '008': (.49, .1, 1, .62), '012': (.49, .03, 1, .85), '046': (0, .14, 1, .5),
        '017': (.49, .1, 1, .85), '015': (.49, .1, 1, .75), '064': (0, .14, 1, .5)}
STA = {'STA_S_1883-103': ('2162', 106), 'STA_S_1876-059': ('2155', 62), 'STA_S_1884-091': ('2163', 94),
       'STA_S_1890-007': ('2169', 10), 'STA_S_1894-101': ('2173', 104), 'STA_S_1898-032': ('2177', 35),
       'STA_S_1888-088': ('2167', 91)}
AHS = {r['ID']: r for r in csv.DictReader(open(R/'ahsen/taufen_ahsen.csv', encoding='utf-8-sig'), delimiter=';')}
AIDX = {r['pg']: r for r in csv.DictReader(open(R/'ahsen/scans/KB003/index.csv', encoding='utf-8-sig'), delimiter=';')}
qv = [r for r in csv.DictReader(open(R/'querverweise.csv', encoding='utf-8-sig'), delimiter=';') if r['Ziel_ID'].startswith('JUD_')]
eintraege = []
for i, q in enumerate(qv, 1):
    k = f'{i:02d}'
    bilder = []
    qid = q['Quelle_ID']
    if qid in STA:
        band, b = STA[qid]
        idx = {int(r['Bild']): r for r in csv.DictReader(open(R/f'horneburg/scans/LAV_P9-13_0{band}/index.csv', encoding='utf-8-sig'), delimiter=';')}
        ausschnitt(S/f'qvbild/STA_{band}_{b:03d}.jpg', (.08, .02, 1, .72), Z/f'img/{k}_a.jpg', grau=True)
        bilder.append({'quelle': f'{qid}: LAV NRW OWL, P 9/13 Nr. {band}, Bild {b}', 'datei': f'img/{k}_a.jpg',
                       'link': idx[b]['DFG_Link'], 'linktext': 'im DFG-Viewer', 'farbe': 'a'})
    else:
        a = AHS[qid]; pg = a['Matricula_Bild']
        b0 = [float(x) for x in a['Ausschnitt'].split()]; box = (b0[0], max(0, b0[1]-.03), b0[2], min(1, b0[3]+.03))
        ausschnitt(R/'ahsen/scans/KB003'/AIDX[pg]['Datei'], box, Z/f'img/{k}_a.jpg', grau=True)
        bilder.append({'quelle': f'{qid}: Ahsen St. Marien KB003, Matricula Bild {pg}', 'datei': f'img/{k}_a.jpg',
                       'link': a['Link'], 'linktext': 'Original bei Matricula', 'farbe': 'a'})
    zb = q['Ziel_ID'].split('-')[2]
    ausschnitt(R/f'juden/scans/LAV_P8_00030/{JIDX[str(int(zb))]["Datei"]}', JBOX[zb], Z/f'img/{k}_b.jpg', grau=True)
    bilder.append({'quelle': f'{q["Ziel_ID"]}: LAV NRW OWL, P 8 Nr. 30, Bild {int(zb)}', 'datei': f'img/{k}_b.jpg',
                   'link': JIDX[str(int(zb))]['DFG_Link'], 'linktext': 'im DFG-Viewer', 'farbe': 'b'})
    eintraege.append({'id': f'{qid} → {q["Ziel_ID"]}', 'k': k, 'titel': q['Person'],
        'text': f'Ziel: {q["Ziel_Art"]} {q["Ziel_Ort"]} {q["Ziel_Datum"]}', 'bilder': bilder,
        'felder': [{'feld': 'Verknuepfung', 'werte': [
            {'quelle': qid, 'text': q['Hinweis'], 'farbe': 'a'},
            {'quelle': q['Ziel_ID'] + ' (' + q['Ziel_Art'] + ')', 'text': q['Ziel_ID'], 'farbe': 'b'}],
            'ergebnis': q['Status'], 'hinweis': q['Begruendung']}]})
daten = {'titel': 'Querverweise Zivilregister der Israeliten (P 8 Nr. 30)', 'kennung': 'qv_juden_p8_030',
  'hinweis': 'Je Fall: oben (rot) der Eintrag aus Standesamt bzw. Ahsener Taufbuch, darunter (blau) der Eintrag im Zivilregister der Israeliten, Bürgermeisterei Datteln.\n'
             'Ja, verknüpfen: gleiche Person bzw. gleiche Familie, Zeile in querverweise.csv bekommt J. Nein: N. Anders: andere Ziel-ID oder Bemerkung eintragen.\n'
             'vorschlag = Alter, Ort und Namen passen. offen = Familienbezug wahrscheinlich, aber Lücke oder Widerspruch (siehe Hinweis).\n'
             'Die Standesamts-Sterbefälle 1876–1898 sind bisher nur als Kurzzeilen erfasst, die Angaben aus dem Volleintrag stehen im Hinweis.',
  'lizenz': 'Landesarchiv NRW Abt. Ostwestfalen-Lippe, P 8 Nr. 30 und P 9/13 (Standesamt Waltrop), CC BY-SA 4.0. Bistumsarchiv Münster, Ahsen St. Marien KB003, über Matricula, CC BY-NC-ND (nur private Arbeitsseite).',
  'optionen': [{'w': 'J', 'text': 'Ja, verknüpfen'}, {'w': 'N', 'text': 'Nein'}, {'w': 'E', 'text': 'Anders', 'eingabe': True}],
  'pakete': [{'paket': '1', 'titel': 'Standesamt Waltrop und Taufbuch Ahsen zu P 8 Nr. 30', 'quelle': 'querverweise.csv, Ziel JUD_', 'eintraege': eintraege}]}
json.dump(daten, open(S/'qvseite/daten.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
bauen(daten, Z)
print(len(eintraege), 'Fälle')
