/* Die Wortwolke und die Listen verwenden dieselben Namensgruppen wie die Auswertung. */
(() => {
  const element = (tag, text, klasse) => {
    const el = document.createElement(tag);
    if (text) el.textContent = text;
    if (klasse) el.className = klasse;
    return el;
  };
  const version = '?v=' + document.documentElement.dataset.version;

  function liste(el, ort, name, daten) {
    const {belege, weitere} = daten;
    const ids = new Set([...belege.map(b => b.pid).filter(Boolean), ...Object.keys(weitere)]);
    const kopf = element('div', '', 'wortkopf');
    kopf.append(element('h3', name + ' · ' + belege.length + (belege.length === 1 ? ' Nennung' : ' Nennungen')));
    if (ids.size) {
      const netz = element('button', 'Im Familiennetz anzeigen');
      netz.onclick = () => {
        location.hash = 'Horneburg/netz/name/' + encodeURIComponent(name);
        window.scrollTo(0, 0);
      };
      kopf.append(netz);
    }
    const zurueck = element('a', 'Zur Wortwolke');
    zurueck.href = '#' + ort + '/namen/wolke';
    kopf.append(zurueck);
    el.replaceChildren(kopf);
    if (ort === 'Horneburg') {
      el.append(element('p', ids.size + ' verschiedene Personen in der Liste. Mehrfache Nennungen derselben Person haben dieselbe ID. Im Netz wird jede Person einmal markiert.'));
    }
    const zeilen = element('ol', '', 'wortliste');
    for (const b of belege) {
      const li = element('li');
      const datum = b.datum.replace(/^(\d{4})-(\d{2})-(\d{2})$/, '$3.$2.$1');
      const rolle = {Vater: 'Taufe · Vater', Mutter: 'Taufe · Mutter', Braut: 'Heirat · Braut', Bräutigam: 'Heirat · Bräutigam'}[b.rolle] || b.rolle;
      const person = element('span', b.name);
      if (ort === 'Horneburg') person.append(element('small', b.pid || 'Ohne eindeutige Zuordnung'));
      const quelle = element('span');
      if (/^https:\/\/(data\.matricula-online\.eu|dfg-viewer\.de|www\.archive\.nrw\.de)\//.test(b.link)) {
        const a = element('a', b.id + ' ↗');
        a.href = b.link;
        a.target = '_blank';
        a.rel = 'noopener';
        quelle.append(a);
      } else quelle.textContent = b.id;
      if (b.band) quelle.append(element('small', 'LAV NRW OWL, P 9/13 Nr. ' + b.band));
      li.append(element('span', datum || 'Ohne Datum'), person, element('span', rolle), quelle);
      zeilen.append(li);
    }
    el.append(zeilen);
    if (belege.some(b => b.band)) el.append(element('small', 'Digitalisate des Landesarchivs NRW, Abt. Ostwestfalen-Lippe · CC BY-SA 4.0'));
    if (Object.keys(weitere).length) {
      el.append(element('h3', 'Weitere Personen im Ortsfamilienbuch'),
        element('p', 'Diese Personen tragen den Namen im OFB, fehlen aber unter diesem Namen in den oben gezählten Quellenstellen. Sie sind im Netz mit markiert.'));
      const ul = element('ul', '', 'wortweitere');
      for (const [pid, person] of Object.entries(weitere)) ul.append(element('li', person + ' · ' + pid));
      el.append(ul);
    }
  }

  function wolke(el, ort, namen, positionen) {
    const pfad = '#' + ort + '/namen/wolke/';
    const kopf = element('div', '', 'wortkopf');
    const auswahl = element('select', '', 'dash-select');
    auswahl.setAttribute('aria-label', 'Familienname');
    auswahl.add(new Option('Familienname auswählen', ''));
    const bild = element('div', '', 'wortbild');
    if (positionen) {
      const img = element('img');
      img.alt = 'Wortwolke der Familiennamen in ' + ort;
      img.src = 'bilder/wolke_' + ort.toLowerCase() + '.png' + version;
      bild.append(img);
    }
    for (const name of namen.sort((a, b) => a.localeCompare(b, 'de'))) {
      const url = pfad + encodeURIComponent(name);
      auswahl.add(new Option(name, url));
      if (!positionen?.[name]) continue;
      const [x, y, w, h] = positionen[name];
      const a = element('a');
      a.href = url;
      a.title = name;
      a.setAttribute('aria-label', name);
      Object.assign(a.style, {left: x*100+'%', top: y*100+'%', width: w*100+'%', height: h*100+'%'});
      bild.append(a);
    }
    auswahl.onchange = () => { if (auswahl.value) location.hash = auswahl.value; };
    kopf.append(element('span', 'Wähle einen Familiennamen für die Liste aller Nennungen.'), auswahl);
    el.replaceChildren(kopf, bild);
  }

  dash.draw('wolke', el => {
    const ort = window.ofbOrt();
    const d = dash.data('nachnamen');
    if (d.status === 'loading') return;
    const daten = window.ofbF(d.data);
    if (!daten.length) return window.ofbLeer(el, 'Keine Familiennamen verfügbar.');
    const ziel = daten.find(r => encodeURIComponent(r.Familienname) === location.hash.split('/')[3]);
    const key = ziel?.Datei || ort;
    if (el.dataset.anzeige === key) return;
    if (!ziel) {
      const pos = dash.data('wortpositionen');
      if (pos.status === 'loading') return;
      wolke(el, ort, daten.map(r => r.Familienname), pos.data[ort]);
    } else {
      el.textContent = 'Nennungen werden geladen …';
      d3.json('daten/nennungen/' + ziel.Datei + version).then(d => {
        if (el.dataset.anzeige === key) liste(el, ort, ziel.Familienname, d);
      }).catch(() => {
        if (el.dataset.anzeige !== key) return;
        delete el.dataset.anzeige;
        window.ofbLeer(el, 'Die Nennungen konnten nicht geladen werden.');
      });
    }
    el.dataset.anzeige = key;
  });
})();
