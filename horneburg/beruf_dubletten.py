#!/usr/bin/env python3
"""Doppelte Personen über den Beruf finden (Vorschläge für Jörg, nichts wird automatisch verknüpft).

  python3 beruf_dubletten.py   -> beruf_dubletten_vorschlaege.csv (Spalte Entscheidung J/N bleibt bei jedem Lauf erhalten)
Läuft automatisch am Ende von ofb_link.py. Zu Beginn von ofb_link.py werden Zeilen mit J oder N
mit Begründung nach verknuepfungen_manuell.csv übernommen (uebernehmen()) und hier entfernt.

Gesucht werden zwei OFB-Familien, deren Männer gleich heißen (Rufname und Familienname, Kölner Phonetik),
im selben Beruf genannt werden (berufe.py) und höchstens 15 Jahre auseinander liegen, aber im OFB
zwei verschiedene Personen sind. Kategorien:
  K1 gleiches Paar (Name der Frau nur in anderer Schreibweise)  -> Taufen der einen Familie zur Heirat der anderen
  K2 Witwer, zweite Ehe (erste Frau vorher gestorben oder zweite Heirat nennt ihn Witwer) -> Mann = Mann
  K3 unklar (andere Ehefrau, Witwerschaft nicht belegt)
Schon entschiedene Paare (verknuepfungen_manuell.csv) werden übersprungen.
Vornamen: Kurzformen aus vornamen_kurzformen.csv (Dina = Bernardina, Billa = Sibilla, Fritz = Friedrich).
"""
import csv,re,sys,os
from collections import defaultdict,Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import berufe as B
import ofb

MAN_DATEI = os.path.join(B.D, 'verknuepfungen_manuell.csv')
AUS = os.path.join(B.D, 'beruf_dubletten_vorschlaege.csv')

def uebernehmen():
    """Zeilen mit J/N aus beruf_dubletten_vorschlaege.csv mit Begründung nach verknuepfungen_manuell.csv übernehmen."""
    if not os.path.exists(AUS):
        return 0
    import entscheidung_add
    rows = list(csv.DictReader(open(AUS, encoding='utf-8-sig'), delimiter=';'))
    neu, rest = [], []
    for r in rows:
        e = (r.get('Entscheidung') or '').strip().upper()
        if e not in ('J', 'N'):
            rest.append(r); continue
        beleg = ' '.join(f'[[{x}]]' for x in (r['Beleg_A'], r['Beleg_B']) if x)
        text = (f"{r['Mann_A']} ⚭ {r['Frau_A']} ({r['Zeit_A']}) und {r['Mann_B']} ⚭ {r['Frau_B']} ({r['Zeit_B']}): "
                f"gleicher Name und gleicher Beruf ({r['Beruf']}), {r['Kategorie']}"
                + (f", {r['Hinweis']}" if r['Hinweis'] else '') + f". {beleg} – " + ('von Jörg bestätigt' if e == 'J' else 'von Jörg abgelehnt: zwei verschiedene Personen'))
        for teil in r['Vorschlag'].split(' / '):
            m = re.match(r'(\S+) (\S+) = (\S+)$', teil.strip())
            if m:
                neu.append((e, m.group(1), m.group(2), m.group(3), 'Doppelperson über Beruf (beruf_dubletten.py)', f"{r['Mann_A']} {r['Zeit_A'][:4]}", text.replace(';', ',')))
    if neu:
        entscheidung_add.add(neu)
        with open(AUS, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, list(rows[0].keys()), delimiter=';'); w.writeheader(); w.writerows(rest)
    return len(neu)

def main():
    global P, F
    def L(f): return B.L(f)
    P={p['PID']:p for p in L('ofb_personen.csv')}; F={f['FID']:f for f in L('ofb_familien.csv')}
    N=B.nennungen()
    ber=defaultdict(Counter)
    for r in N:
        if r['Person'].startswith('I'): ber[r['Person']][r['Beruf']]+=1
    def jahr(s): 
        m=re.search(r'\d{4}',s or ''); return int(m.group()) if m else None
    def vn1(p): 
        t=[x for x in re.split(r'[\s\.]+',p['Vorname']) if x and x.lower() not in ('joannes','johann','johannes','joes','jois','joh','anna','maria','mar','a','m')]
        return B.koeln(t[0])[:3] if t else B.koeln(p['Vorname'])[:3]
    fam=[]
    for f in F.values():
        if not f['Mann']: continue
        kinder=[k.strip() for k in f['Kinder'].split(',') if k.strip() in P]   # Liste ist „I1, I2“ (mit Leerzeichen)
        js=[jahr(P[k]['Taufe']) for k in kinder if jahr(P[k]['Taufe'])]
        hj=jahr(f['Heirat'])
        if hj: js.append(hj)
        if not js: continue
        m=P[f['Mann']]; w=P.get(f['Frau'])
        fam.append(dict(fid=f['FID'],mann=f['Mann'],frau=f['Frau'],mname=f['Mann_Name'],fname=f['Frau_Name'],von=min(js),bis=max(js),heirat=f['Heirat'],
          key=(vn1(m),B.koeln(m['Familienname'])[:6]),fkey=(vn1(w),B.koeln(w['Familienname'])[:5]) if w else None,
          frau_tod=jahr(w['Tod']) if w else None, kinder=kinder, beruf=set(ber[f['Mann']])))
    g=defaultdict(list)
    for f in fam: g[f['key']].append(f)
    paare=[]
    for k,v in g.items():
        v.sort(key=lambda f:f['von'])
        for i in range(len(v)):
            for j in range(i+1,len(v)):
                a,b=v[i],v[j]
                if a['mann']==b['mann']: continue
                if P[b['mann']]['Eltern_Familie']==a['fid'] or P[a['mann']]['Eltern_Familie']==b['fid']: continue   # Vater und Sohn
                ta=jahr(P[a['mann']]['Tod'])
                if ta and ta<b['von']: continue   # Mann A war schon tot
                if b['von']-a['bis']>15: continue
                gb=a['beruf']&b['beruf']
                if not gb: continue
                if a['heirat'] and b['heirat']:
                    art='zwei Heiraten'   # evtl. Witwer
                if a['fkey'] and b['fkey'] and a['fkey']==b['fkey']: art='gleiches Paar'
                elif a['frau_tod'] and a['frau_tod']<=b['von']: art='Witwer, 2. Ehe'
                elif not a['fkey'] or not b['fkey']: art='Mutter fehlt'
                else: art='andere Mutter, keine Witwerschaft belegt'
                paare.append((art,a,b,gb))


    # ---------- Anreicherung
    import difflib
    H={h['ID']:h for h in csv.DictReader(open(B.D+'/heiraten.csv',encoding='utf-8-sig'),delimiter=';')}
    SH={h['ID']:h for h in csv.DictReader(open(B.D+'/standesamt_heiraten.csv',encoding='utf-8-sig'),delimiter=';')}
    T={t['ID']:t for t in csv.DictReader(open(B.D+'/taufen.csv',encoding='utf-8-sig'),delimiter=';')}
    def hids(f): return re.findall(r'\(([^)]+)\)',f['heirat'])
    def witwer(f):
        for i in hids(f):
            h=H.get(i) or SH.get(i)
            if not h: continue
            # nur Stand des Bräutigams und Spalte Witwenstand; Bemerkungen enthalten oft Vermutungen/Verneinungen
            # („nicht identisch mit dem Witwer …“, „Witwerstand nicht genannt“)
            txt=' '.join(v for k,v in h.items() if k and (k.startswith('Br') or k=='Witwenstand'))
            if re.search(r'Witwer|Wittwer|viduus|verheiratet gewesen|verehelicht gewesen|verwitwet',txt): return i
        return None
    def aehnlich(a,b):
        if not a or not b: return 0
        return difflib.SequenceMatcher(None,B.koeln(a),B.koeln(b)).ratio()
    def nn_frau(fid): 
        w=P.get(F[fid]['Frau']); return (w['Vorname'],w['Familienname']) if w else ('','')
    def link(i):
        t=T.get(i) or H.get(i)
        return (t or {}).get('Link','') if t else (SH.get(i) or {}).get('Link','')

    # Vornamen: Rufname-Formen (website/vornamen_formen.csv) und Kurzformen (Dina = Bernardina, Lena = Helena)
    RUF = {}
    _vf = os.path.join(B.D, '..', 'website', 'vornamen_formen.csv')
    if os.path.exists(_vf):
        for z in csv.DictReader(open(_vf, encoding='utf-8-sig'), delimiter=';'):
            for f in [z['Rufname']] + z['Formen'].split('|'):
                RUF[B.koeln(f)] = B.koeln(z['Rufname'])
    def _ruf(c):
        for _ in range(3): c = RUF.get(c, c)
        return c
    def vn_formen(v):
        return {_ruf(B.koeln(t)) for t in re.findall(r'[A-Za-zÄÖÜäöüß]+', v) if len(t) > 2}
    def vn_gleich(a, b):
        fa, fb = vn_formen(a), vn_formen(b)
        if not fa or not fb: return True
        if fa & fb: return True
        # bekannte Kurzformen (vornamen_kurzformen.csv): Dina = Bernardina, Billa = Sibilla
        na, nb = set(ofb.vorname_norm(a).split()) - {'Maria', 'Anna', 'Johann'}, set(ofb.vorname_norm(b).split()) - {'Maria', 'Anna', 'Johann'}
        if any(ofb.vornamen_vereinbar(x, y) for x in na for y in nb): return True
        ta = [t.lower() for t in re.findall(r'[A-Za-zÄÖÜäöüß]{3,}', a)]; tb = [t.lower() for t in re.findall(r'[A-Za-zÄÖÜäöüß]{3,}', b)]
        return any(difflib.SequenceMatcher(None, x, y).ratio() >= 0.8 for x in ta for y in tb)   # Elisabet/Elisabeth
    def nn_gleich(a, b):
        ta = [B.koeln(t) for t in re.findall(r'[A-Za-zÄÖÜäöüß]{3,}', a) if t.lower() not in ('genannt', 'gnt', 'gen', 'van', 'von', 'geb')]
        tb = [B.koeln(t) for t in re.findall(r'[A-Za-zÄÖÜäöüß]{3,}', b) if t.lower() not in ('genannt', 'gnt', 'gen', 'van', 'von', 'geb')]
        if any(difflib.SequenceMatcher(None, x, y).ratio() >= 0.7 for x in ta for y in tb): return True
        ra = [t.lower() for t in re.findall(r'[A-Za-zÄÖÜäöüß]{3,}', a)]; rb = [t.lower() for t in re.findall(r'[A-Za-zÄÖÜäöüß]{3,}', b)]
        return any(difflib.SequenceMatcher(None, x, y).ratio() >= 0.75 for x in ra for y in rb)
    def frau_gleich(va, na, vb, nb):
        if not na or not nb: return False
        return nn_gleich(na, nb) and vn_gleich(va, vb)
    rows=[]
    for art,a,b,gb in paare:
        va,na=nn_frau(a['fid']); vb,nb=nn_frau(b['fid'])
        w=witwer(b)
        gleichz=any((jahr(P[k]['Taufe']) or 0)>b['von'] for k in a['kinder'])   # Familie A hat noch Kinder nach Beginn von B
        if frau_gleich(va,na,vb,nb): kat='K1 gleiches Paar (Schreibvariante)'
        elif a['frau_tod'] and a['frau_tod']>b['von']+1: continue   # erste Frau lebte noch: zwei verschiedene Männer
        elif gleichz and na and nb and not nn_gleich(na, nb) and not vn_gleich(va, vb): continue   # gleichzeitige Familien mit ganz verschiedenen Frauen: zwei Männer
        elif (a['frau_tod'] and a['frau_tod']<=b['von']) or w: kat='K2 Witwer, zweite Ehe'
        elif gleichz: kat='K3 unklar (gleichzeitige Familien, Frau evtl. Lesevariante)'
        else: kat='K3 unklar (andere Ehefrau, Witwerschaft nicht belegt)'
        # vorgeschlagene Entscheidungszeilen
        ka=[k for k in a['kinder'] if P[k]['Taufe_ID']]; kb=[k for k in b['kinder'] if P[k]['Taufe_ID']]
        ha,hb=hids(a),hids(b)
        vor=[]
        if kat.startswith('K1'):
            if ha and not hb: vor=[('Taufe->Heirat',P[k]['Taufe_ID'],ha[0]) for k in kb]
            elif hb and not ha: vor=[('Taufe->Heirat',P[k]['Taufe_ID'],hb[0]) for k in ka]
            elif ha and hb: vor=[('Heirat=Heirat',ha[0]+':B',hb[0]+':B'),('Heirat=Heirat',ha[0]+':F',hb[0]+':F')]
            elif ka and kb: vor=[('Person=Person','T:'+P[ka[0]]['Taufe_ID']+':V','T:'+P[kb[0]]['Taufe_ID']+':V'),('Person=Person','T:'+P[ka[0]]['Taufe_ID']+':M','T:'+P[kb[0]]['Taufe_ID']+':M')]
        else:
            qa=(ha[0]+':B') if ha else ('T:'+P[ka[0]]['Taufe_ID']+':V' if ka else '')
            qb=(hb[0]+':B') if hb else ('T:'+P[kb[0]]['Taufe_ID']+':V' if kb else '')
            vor=[('Heirat=Heirat' if ha and hb else 'Person=Person', qa if ha and hb else (('H:'+qa) if ha else qa), qb if ha and hb else (('H:'+qb) if hb else qb))]
        bel_a=(ha[0] if ha else (P[ka[0]]['Taufe_ID'] if ka else '')); bel_b=(hb[0] if hb else (P[kb[0]]['Taufe_ID'] if kb else ''))
        rows.append(dict(Kategorie=kat,Familie_A=a['fid'],Mann_A=a['mname'],Frau_A=a['fname'],Zeit_A=f"{a['von']}–{a['bis']}",Familie_B=b['fid'],Mann_B=b['mname'],Frau_B=b['fname'],Zeit_B=f"{b['von']}–{b['bis']}",
            Beruf=', '.join(sorted(gb)),Hinweis=('Frau A † '+str(a['frau_tod']) if a['frau_tod'] else '')+(' | Witwer lt. '+w if w else ''),
            Vorschlag=' / '.join(f'{t} {q} = {z}' for t,q,z in vor),Beleg_A=bel_a,Link_A=link(bel_a),Beleg_B=bel_b,Link_B=link(bel_b),_vor=vor))

    # ---------- Entscheidungen von Jörg berücksichtigen, Datei schreiben
    MAN = [r for r in csv.DictReader(open(os.path.join(B.D, 'verknuepfungen_manuell.csv'), encoding='utf-8-sig'), delimiter=';')]
    entschieden = {(r['Typ'], r['Quelle'], r['Ziel']) for r in MAN} | {(r['Typ'], r['Ziel'], r['Quelle']) for r in MAN}
    alt = {}
    if os.path.exists(AUS):
        for r in csv.DictReader(open(AUS, encoding='utf-8-sig'), delimiter=';'):
            alt[r['Vorschlag']] = r['Entscheidung']
    FELDER = ['Entscheidung', 'Kategorie', 'Mann_A', 'Frau_A', 'Zeit_A', 'Mann_B', 'Frau_B', 'Zeit_B', 'Beruf', 'Hinweis', 'Vorschlag', 'Beleg_A', 'Link_A', 'Beleg_B', 'Link_B', 'Familie_A', 'Familie_B']
    aus = []
    for r in rows:
        vor = [v for v in r['_vor'] if (v[0], v[1], v[2]) not in entschieden and v[1] and v[2]]
        if not vor:
            continue
        r['Vorschlag'] = ' / '.join(f'{t} {q} = {z}' for t, q, z in vor)
        r['Entscheidung'] = alt.get(r['Vorschlag'], '')
        aus.append(r)
    aus.sort(key=lambda r: (r['Kategorie'], r['Zeit_A']))
    with open(AUS, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, FELDER, delimiter=';', extrasaction='ignore')
        w.writeheader()
        w.writerows(aus)
    print(len(aus), 'Vorschläge ->', AUS, dict(Counter(r['Kategorie'][:2] for r in aus)))

if __name__ == '__main__':
    uebernehmen()
    main()
