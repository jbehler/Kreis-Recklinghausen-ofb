/* Kleine Ersatzschicht für die Funktionen des früheren Claude-Artefakts,
   damit der Zeichencode in index.html unverändert weiterläuft.

   dash.data(id)            -> {status: 'loading'|'ok'|'error', data, columns}
                               lädt daten/<id>.csv bzw. .json (siehe QUELLEN)
   dash.calc(id, {inputs, fn})  abgeleiteter Datensatz aus anderen Datensätzen
   dash.draw(name, fn)      registriert eine Zeichenfunktion für alle Elemente mit data-draw="name"
                            (fn(el) oder {mount(el), update(el, made), unmount(el, made)})
   dash.draw(name)          zeichnet neu (z. B. nach Änderung einer Auswahl)
   dash.colors              Farben der Datenreihen

   Neue Datensätze: Datei in website/bauen.py erzeugen und hier in QUELLEN eintragen. */
window.dash = (() => {
  const QUELLEN = {
    jahre: 'daten/jahre.csv',
    zeitmaschine: 'daten/zeitmaschine/index.json',
    monate: 'daten/monate.csv',
    familien: 'daten/familien.csv',
    familien_jahrzehnte: 'daten/familien_jahrzehnte.csv',
    nachnamen: 'daten/nachnamen.csv',
    wortpositionen: 'daten/wortpositionen.json',
    wikitree: 'daten/wikitree.json',
    familiennetz: 'daten/familiennetz.json',
    familiennetz_horneburgplus: 'daten/familiennetz_horneburgplus.json',
    familiennetz_datteln: 'daten/familiennetz_datteln.json',
    familiennetz_ahsen: 'daten/familiennetz_ahsen.json',
    familiennetz_kreis: 'daten/familiennetz_kreis.json',
    familiennetz_oer: 'daten/familiennetz_oer.json',
    ortsstammbaeume: 'daten/ortsstammbaeume.json',
    kindersterblichkeit: 'daten/kindersterblichkeit.csv',
    erstes_kind: 'daten/erstes_kind.csv',
    lebensalter: 'daten/lebensalter.csv',
    sterbealter_abdeckung: 'daten/sterbealter_abdeckung.csv',
    heiratsalter: 'daten/heiratsalter.csv',
    todesursachen: 'daten/todesursachen.csv',
    todesursachen_abdeckung: 'daten/todesursachen_abdeckung.csv',
    mutter_kind: 'daten/mutter_kind.csv',
    berufe: 'daten/berufe.csv',
    vornamen: 'daten/vornamen.csv',
    quellen: 'daten/quellen.csv',
    quellen_zeit: 'daten/quellen_zeit.csv',
    entscheidungen: 'daten/entscheidungen.csv',
    entdecken: 'daten/entdecken.json'
  };
  const zustand = {};
  const calcs = {};
  const zeichner = {};
  let geplant = false;

  function alleNeu() {
    if (geplant) return;
    geplant = true;
    requestAnimationFrame(() => { geplant = false; Object.keys(zeichner).forEach(zeichne); });
  }

  function laden(id) {
    if (zustand[id]) return zustand[id];
    const url = QUELLEN[id];
    if (!url) return (zustand[id] = {status: 'error', data: [], message: 'unbekannter Datensatz ' + id});
    zustand[id] = {status: 'loading', data: []};
    const v = document.documentElement.dataset.version;   // von bauen.py gesetzt, gegen alte Daten im Browser-Cache
    const voll = v ? url + '?v=' + v : url;
    (url.endsWith('.json') ? d3.json(voll) : d3.csv(voll))
      .then((d) => { zustand[id] = {status: 'ok', data: d, columns: d.columns}; alleNeu(); })
      .catch((e) => { zustand[id] = {status: 'error', data: [], message: String(e)}; alleNeu(); });
    return zustand[id];
  }

  function data(id) {
    const c = calcs[id];
    if (!c) return laden(id);
    const ein = c.inputs.map(data);
    const nichtOk = ein.find((e) => e.status !== 'ok');
    if (nichtOk) return {status: nichtOk.status, data: null};
    if (!c.ergebnis || c.ein.some((e, i) => e !== ein[i].data)) {
      c.ein = ein.map((e) => e.data);
      try { c.ergebnis = {status: 'ok', data: c.fn(...c.ein)}; }
      catch (e) { console.error(e); c.ergebnis = {status: 'error', data: null, message: String(e)}; }
    }
    return c.ergebnis;
  }

  function calc(id, def) { calcs[id] = {inputs: def.inputs || [], fn: def.fn}; }

  function zeichne(name) {
    const z = zeichner[name];
    if (!z) return;
    document.querySelectorAll('[data-draw="' + name + '"]').forEach((el) => {
      if (el.closest('[hidden]') && name !== 'lead') return;
      try {
        if (typeof z.fn === 'function') { z.fn(el); return; }
        if (!z.made.has(el)) z.made.set(el, z.fn.mount ? z.fn.mount(el) : {});
        z.fn.update(el, z.made.get(el));
      } catch (e) { console.error('Zeichnen von ' + name + ' fehlgeschlagen', e); }
    });
  }

  function draw(name, fn) {
    if (fn) zeichner[name] = {fn, made: new Map()};
    zeichne(name);
  }

  let breite = window.innerWidth;
  window.addEventListener('resize', () => {
    if (Math.abs(window.innerWidth - breite) < 8) return;
    breite = window.innerWidth;
    alleNeu();
  });

  return {
    data, calc, draw,
    colors: ['#158378', '#cf772c', '#6576be', '#a33673', '#6348a5', '#737d88'],
    onData: (fn) => { fn(); },
    _quellen: QUELLEN
  };
})();
