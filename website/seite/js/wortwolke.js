/* Die Wortwolke und die Listen verwenden dieselben Namensgruppen wie die Auswertung. */
(() => {
  const element = (tag, text, klasse) => {
    const el = document.createElement(tag);
    if (text) el.textContent = text;
    if (klasse) el.className = klasse;
    return el;
  };
  const version = '?v=' + document.documentElement.dataset.version;
  const alphabet = new Intl.Collator('de', {sensitivity: 'base'});
  let sortierung = 'erste';

  function quellenansichten(el, belege, personen, chronik) {
    // Die Reihenfolge folgt der jeweils ersten Nennung. Namen sind keine Schlüssel.
    const gruppen = new Map();
    for (const b of belege) {
      const id = b.pid || b.bezug || '';
      if (!gruppen.has(id)) gruppen.set(id, []);
      gruppen.get(id).push(b);
    }
    if (![...gruppen.keys()].some(Boolean)) {
      el.append(chronik);
      return;
    }

    const schalter = element('div', '', 'wortansichten');
    schalter.setAttribute('role', 'group');
    schalter.setAttribute('aria-label', 'Quellen anzeigen');
    const gruppiert = element('div', '', 'wortpersonen');
    const listen = new Map();
    const reihenfolge = [];
    function gruppe(id, eintraege) {
      const details = element('details');
      const kopf = element('summary');
      const titel = id ? personen[id] || eintraege[0].name : 'Ohne eindeutige Zuordnung';
      const jahre = eintraege.map(b => b.datum.slice(0, 4)).filter(j => /^\d{4}$/.test(j));
      const zeitraum = jahre.length && jahre[0] !== jahre.at(-1) ? jahre[0] + '–' + jahre.at(-1) : jahre[0];
      const anzahl = eintraege.length;
      kopf.append(element('strong', titel), element('small', [id, zeitraum].filter(Boolean).join(' · ')),
        element('span', anzahl + (anzahl === 1 ? ' Nennung' : ' Nennungen')));
      const liste = element('ol', '', 'wortliste');
      listen.set(id, liste);
      details.append(kopf);
      if (eintraege[0].pid) {
        kopf.prepend(ofbMerkliste.kaestchen(id, titel));
        const aktionen = element('div', '', 'wortaktionen');
        const ziel = '#' + window.ofbOrt() + '/netz/' + encodeURIComponent(id);
        for (const [text, pfad] of [['Nachfahren', '/nachfahren'], ['Vorfahren', '/vorfahren'], ['Familiennetz', '/merken']]) {
          const link = element('a', text);
          if (pfad === '/merken') link.title = 'Im Familiennetz anzeigen und merken';
          link.href = ziel + pfad;
          aktionen.append(link);
        }
        details.append(aktionen);
      }
      details.append(liste);
      if (id) reihenfolge.push({details, titel, anzahl});
      else gruppiert.append(details);
    }
    for (const [id, eintraege] of gruppen) if (id) gruppe(id, eintraege);
    if (gruppen.has('')) gruppe('', gruppen.get(''));

    const sortierfeld = element('label', 'Sortieren nach');
    const auswahl = element('select', '', 'dash-select');
    auswahl.add(new Option('Erste Nennung (älteste zuerst)', 'erste'));
    auswahl.add(new Option('Name (A–Z)', 'name'));
    auswahl.add(new Option('Anzahl der Nennungen (meiste zuerst)', 'anzahl'));
    auswahl.value = sortierung;
    sortierfeld.append(auswahl);
    function sortieren() {
      sortierung = auswahl.value;
      // Stabil sortieren, damit bei Gleichstand die erste Nennung entscheidet.
      const sortiert = [...reihenfolge];
      if (sortierung === 'name') sortiert.sort((a, b) => alphabet.compare(a.titel, b.titel));
      if (sortierung === 'anzahl') sortiert.sort((a, b) => b.anzahl - a.anzahl);
      // Der Block ohne eindeutige Zuordnung bleibt am Ende.
      gruppiert.prepend(...sortiert.map(g => g.details));
    }
    auswahl.onchange = sortieren;
    sortieren();

    // Dieselben Quellenzeilen in beiden Ansichten verwenden, offene Personen merken.
    const zeilen = [...chronik.children];
    function zeigen(nachPerson) {
      sortierfeld.hidden = !nachPerson;
      gruppiert.hidden = !nachPerson;
      chronik.hidden = nachPerson;
      person.setAttribute('aria-pressed', String(nachPerson));
      zeit.setAttribute('aria-pressed', String(!nachPerson));
      zeilen.forEach((zeile, i) => {
        const b = belege[i];
        const ziel = nachPerson ? listen.get(b.pid || b.bezug || '') : chronik;
        ziel.append(zeile);
      });
    }
    const person = element('button', 'Nach Personen');
    const zeit = element('button', 'Chronologisch');
    person.type = zeit.type = 'button';
    person.onclick = () => zeigen(true);
    zeit.onclick = () => zeigen(false);
    schalter.append(person, zeit, sortierfeld);
    el.append(schalter, gruppiert, chronik);
    zeigen(true);
  }

  function liste(el, ort, name, daten) {
    const {belege, weitere} = daten;
    const zugeordnet = Object.keys(daten.personen).length;
    const zusaetzlich = Object.keys(weitere).length;
    const kopf = element('div', '', 'wortkopf');
    kopf.append(element('h3', name + ' · ' + belege.length + (belege.length === 1 ? ' Nennung' : ' Nennungen')));
    if (zugeordnet + zusaetzlich) {
      const netz = element('button', 'Im Familiennetz anzeigen');
      netz.onclick = () => {
        location.hash = ort + '/netz/name/' + encodeURIComponent(name);
        window.scrollTo(0, 0);
      };
      kopf.append(netz);
    }
    const zurueck = element('a', 'Auswahl aufheben');
    zurueck.href = '#' + ort + '/namen/wolke';
    kopf.append(zurueck);
    el.replaceChildren(kopf);
    if (ort === 'Horneburg' || ort === 'Kreis') {
      const hinweis = zugeordnet + (zugeordnet === 1 ? ' Person mit Nennungen' : ' Personen mit Nennungen') +
        (zusaetzlich ? ' · ' + zusaetzlich + (zusaetzlich === 1 ? ' weitere Person' : ' weitere Personen') + ' im Ortsfamilienbuch' : '');
      el.append(element('p', hinweis + '. Im Netz wird jede Person einmal markiert.'));
    }
    const zeilen = element('ol', '', 'wortliste');
    for (const b of belege) {
      const li = element('li');
      const datum = b.datum.replace(/^(\d{4})-(\d{2})-(\d{2})$/, '$3.$2.$1');
      const rolle = {Vater: 'Taufe · Vater', Mutter: 'Taufe · Mutter', Braut: 'Heirat · Braut', Bräutigam: 'Heirat · Bräutigam'}[b.rolle] || b.rolle;
      const person = element('span', b.name);
      if (ort === 'Horneburg' || ort === 'Kreis') {
        person.append(element('small', [b.ort, b.pid || 'Ohne eindeutige Zuordnung'].filter(Boolean).join(' · ')));
      }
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
    quellenansichten(el, belege, daten.personen, zeilen);
    if (belege.some(b => b.band)) el.append(element('small', 'Digitalisate des Landesarchivs NRW, Abt. Ostwestfalen-Lippe · CC BY-SA 4.0'));
    if (zusaetzlich) {
      el.append(element('h3', 'Weitere Personen im Ortsfamilienbuch'),
        element('p', 'Diese Personen tragen den Namen im OFB, fehlen aber unter diesem Namen in den oben gezählten Quellenstellen. Sie sind im Netz mit markiert.'));
      const ul = element('ul', '', 'wortweitere');
      for (const [pid, person] of Object.entries(weitere)) ul.append(element('li', person + ' · ' + pid));
      el.append(ul);
    }
  }

  function bildansicht(bild) {
    const rahmen = element('div', '', 'wortansicht');
    const leiste = element('div', '', 'wortwerkzeuge');
    const fenster = element('div', '', 'wortfenster');
    fenster.tabIndex = 0;
    fenster.setAttribute('role', 'group');
    fenster.setAttribute('aria-label', 'Wortwolke mit Plus und Minus zoomen, mit Umschalt- und Pfeiltasten verschieben');
    fenster.append(bild);
    rahmen.append(leiste, fenster);
    function knopf(text, titel, aktion) {
      const b = element('button', text);
      b.type = 'button';
      b.title = titel;
      b.setAttribute('aria-label', titel);
      b.onclick = aktion;
      leiste.append(b);
      return b;
    }

    const flaeche = d3.select(fenster);
    const offen = () => document.fullscreenElement === rahmen || rahmen.classList.contains('wortvoll');
    const zoom = d3.zoom().scaleExtent([1, 4]).clickDistance(4)
      .filter(ev => {
        if (ev.type === 'wheel') return offen() || ev.ctrlKey || ev.metaKey;
        // D3 unterbindet das Scrollen, sobald es eine Wischgeste übernimmt.
        if (ev.type === 'touchstart') return offen() || ev.touches.length >= 2;
        return !ev.button && !ev.ctrlKey;
      })
      .on('zoom', ({transform: t}) => {
        bild.style.transform = 'translate(' + t.x + 'px,' + t.y + 'px) scale(' + t.k + ')';
        prozent.textContent = Math.round(t.k * 100) + ' %';
        minus.disabled = t.k <= 1;
        plus.disabled = t.k >= 4;
        fenster.classList.toggle('vergroessert', t.k > 1);
      });
    const skalieren = faktor => flaeche.call(zoom.scaleBy, faktor);
    const einpassen = () => flaeche.call(zoom.scaleTo, 1);
    const minus = knopf('−', 'Verkleinern', () => skalieren(1 / 1.25));
    const prozent = element('output');
    leiste.append(prozent);
    const plus = knopf('+', 'Vergrößern', () => skalieren(1.25));
    knopf('Einpassen', 'Einpassen', einpassen);
    const voll = knopf('⛶ Vollbild', 'Vollbild öffnen', async () => {
      if (offen()) return schliessen();
      try {
        await rahmen.requestFullscreen();
      } catch {
        // Auch auf Geräten ohne Vollbild-API den verfügbaren Bildschirm nutzen.
        if (rahmen.isConnected) rahmen.classList.add('wortvoll');
        vollbildstatus();
      }
    });
    function vollbildstatus() {
      const aktiv = offen();
      voll.textContent = aktiv ? '× Beenden' : '⛶ Vollbild';
      voll.title = aktiv ? 'Vollbild beenden' : 'Vollbild öffnen';
      voll.setAttribute('aria-label', voll.title);
      voll.setAttribute('aria-pressed', String(aktiv));
    }
    function schliessen() {
      if (document.fullscreenElement === rahmen) document.exitFullscreen();
      rahmen.classList.remove('wortvoll');
      vollbildstatus();
    }
    rahmen.onfullscreenchange = vollbildstatus;
    vollbildstatus();
    rahmen.onkeydown = ev => {
      if (ev.key === 'Escape' && offen()) return schliessen();
      if (ev.target !== fenster) return;
      const pfeile = {ArrowLeft: [1, 0], ArrowRight: [-1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1]};
      if (ev.key === '+' || ev.key === '=') skalieren(1.25);
      else if (ev.key === '-') skalieren(1 / 1.25);
      else if (ev.key === '0') einpassen();
      else if (Object.hasOwn(pfeile, ev.key) && (offen() || ev.shiftKey || pfeile[ev.key][0])) {
        const schritt = 60 / d3.zoomTransform(fenster).k;
        flaeche.call(zoom.translateBy, ...pfeile[ev.key].map(n => n * schritt));
      } else return;
      ev.preventDefault();
    };
    bild.ondragstart = ev => ev.preventDefault();
    flaeche.call(zoom).on('dblclick.zoom', null);
    // Beim Größenwechsel denselben Bildausschnitt um die Mitte behalten.
    let vorher;
    const groesse = new ResizeObserver(() => {
      const w = fenster.clientWidth, h = fenster.clientHeight;
      if (!w || !h) return;
      const breite = Math.min(w, h * 16 / 9), hoehe = breite * 9 / 16;
      const t = d3.zoomTransform(fenster);
      const x = vorher ? t.invertX(vorher.w / 2) / vorher.breite : 0.5;
      const y = vorher ? t.invertY(vorher.h / 2) / vorher.hoehe : 0.5;
      vorher = {w, h, breite, hoehe};
      bild.style.width = breite + 'px';
      bild.style.height = hoehe + 'px';
      zoom.translateExtent([[0, 0], [breite, hoehe]]);
      flaeche.call(zoom.translateTo, x * breite, y * hoehe);
    });
    groesse.observe(fenster);
    return {rahmen, schliessen, abbauen: () => { schliessen(); groesse.disconnect(); }};
  }

  function hervorheben(bild, positionen, link) {
    const img = bild.querySelector('img');
    bild.querySelector('canvas')?.remove();
    bild.querySelector('a[aria-current]')?.removeAttribute('aria-current');
    bild.classList.toggle('wortgewaehlt', !!link);
    img.onload = null;
    if (!link) return;
    link.setAttribute('aria-current', 'true');
    const name = link.title;
    if (!img.naturalWidth) {
      img.onload = () => hervorheben(bild, positionen, link);
      return;
    }
    // Nur den gewählten Ausschnitt in Originalfarbe über das graue Bild legen.
    const pixel = box => box.map((wert, i) => Math.round(wert * (i % 2 ? img.naturalHeight : img.naturalWidth)));
    const [x, y, w, h] = pixel(positionen[name]);
    const farbig = element('canvas');
    farbig.width = w;
    farbig.height = h;
    const ctx = farbig.getContext('2d');
    ctx.drawImage(img, x, y, w, h, 0, 0, w, h);
    // Später gesetzte Wörter in Buchstabenlücken gehören zum grauen Hintergrund.
    const namen = Object.keys(positionen);
    for (const anderes of namen.slice(namen.indexOf(name) + 1)) {
      const [l, t, b, d] = pixel(positionen[anderes]);
      ctx.clearRect(l - x, t - y, b, d);
    }
    link.append(farbig);
  }

  let ansicht;
  window.addEventListener('hashchange', () => {
    const [ort, seite, thema] = location.hash.slice(1).split('/');
    if (ort !== ansicht?.ort || seite !== 'namen' || (thema && thema !== 'wolke')) ansicht?.schliessen();
  });
  function wolke(el, ort, namen, positionen) {
    const pfad = '#' + ort + '/namen/wolke/';
    const kopf = element('div', '', 'wortkopf');
    const auswahl = element('select', '', 'dash-select');
    auswahl.setAttribute('aria-label', 'Familienname');
    auswahl.add(new Option('Familienname auswählen', ''));
    const bild = element('div', '', 'wortbild');
    const links = new Map();
    if (positionen) {
      const img = element('img');
      img.alt = 'Wortwolke der Familiennamen in ' + ort;
      img.src = 'bilder/wolke_' + ort.toLowerCase() + '.png' + version;
      bild.append(img);
    }
    for (const name of namen.sort((a, b) => a.localeCompare(b, 'de'))) {
      auswahl.add(new Option(name, pfad + encodeURIComponent(name)));
    }
    // Die Wortwolke setzt spätere Wörter in die freien Flächen früherer Wörter.
    // Ihre Links müssen deshalb auch bei überlappenden Rechtecken oben liegen.
    for (const [name, [x, y, w, h]] of Object.entries(positionen || {})) {
      const a = element('a');
      // Für die Tastatur steht die alphabetische Namensauswahl bereit.
      a.tabIndex = -1;
      a.href = pfad + encodeURIComponent(name);
      a.title = name;
      a.setAttribute('aria-label', name);
      Object.assign(a.style, {left: x*100+'%', top: y*100+'%', width: w*100+'%', height: h*100+'%'});
      bild.append(a);
      links.set(name, a);
    }
    auswahl.onchange = () => {
      location.hash = auswahl.value || pfad.slice(0, -1);
    };
    const hinweis = element('span', 'Wähle einen Familiennamen für die Liste aller Nennungen.');
    const springen = element('button', 'Zur Quellenliste ↓');
    springen.type = 'button';
    const quellen = element('div', '', 'wortquellen');
    springen.onclick = () => quellen.scrollIntoView({block: 'start'});
    const aktion = element('div', '', 'wortaktion');
    aktion.append(hinweis, springen);
    kopf.append(auswahl, aktion);
    el.replaceChildren(kopf);
    if (positionen) {
      ansicht = bildansicht(bild);
      ansicht.ort = ort;
      el.append(ansicht.rahmen);
    }
    el.append(quellen);
    return ziel => {
      const name = ziel?.Familienname;
      hinweis.style.visibility = name ? 'hidden' : 'visible';
      springen.style.visibility = name ? 'visible' : 'hidden';
      auswahl.value = name ? pfad + encodeURIComponent(name) : '';
      if (positionen) hervorheben(bild, positionen, links.get(name));
      quellen.replaceChildren();
      return quellen;
    };
  }

  let waehlen;
  dash.draw('wolke', el => {
    const ort = window.ofbOrt();
    const d = dash.data('nachnamen');
    if (d.status === 'loading') return;
    const daten = window.ofbF(d.data);
    if (!daten.length) return window.ofbLeer(el, 'Keine Familiennamen verfügbar.');
    const ziel = daten.find(r => encodeURIComponent(r.Familienname) === location.hash.split('/')[3]);
    const key = ziel?.Datei || ort;
    if (el.dataset.anzeige === key) return;
    if (el.dataset.wolkenort !== ort) {
      const pos = dash.data('wortpositionen');
      if (pos.status === 'loading') return;
      ansicht?.abbauen();
      ansicht = null;
      waehlen = wolke(el, ort, daten.map(r => r.Familienname), pos.data[ort]);
      el.dataset.wolkenort = ort;
    }
    const quellen = waehlen(ziel);
    if (ziel) {
      quellen.textContent = 'Nennungen werden geladen …';
      d3.json('daten/nennungen/' + ziel.Datei + version).then(d => {
        if (el.dataset.anzeige !== key) return;
        if (d.ort !== ort || d.familienname !== ziel.Familienname) {
          delete el.dataset.anzeige;
          return window.ofbLeer(quellen, 'Die Nennungen passen nicht zur Auswahl. Bitte die Seite neu laden.');
        }
        liste(quellen, ort, ziel.Familienname, d);
      }).catch(() => {
        if (el.dataset.anzeige !== key) return;
        delete el.dataset.anzeige;
        window.ofbLeer(quellen, 'Die Nennungen konnten nicht geladen werden. Bitte die Seite neu laden.');
      });
    }
    el.dataset.anzeige = key;
  });
})();
