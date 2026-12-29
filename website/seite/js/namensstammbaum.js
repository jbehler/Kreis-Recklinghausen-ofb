// Namensstammbaum: Wer gab wem den Rufnamen? Linien führen vom Paten zum Taufkind, nicht von Eltern zu Kindern.
(() => {
  const {adresse, datumText, element} = ofbPersonen;
  const auswahl = document.querySelector('#ns-name');
  const umfang = document.querySelector('#ns-umfang');
  const suche = document.querySelector('#ns-suche');
  const SVG = 'http://www.w3.org/2000/svg';
  const ZEILE = 26, RAND = 270, LINKS = 24, KOPF = 26;
  let daten, namen, aktuell = '', gewaehlt = '', gezeichnet = '';

  const jahrVon = d => d.slice(0, 4);
  const titel = id => {
    const p = daten.personen[id];
    return p.name + (p.taufe ? ' (getauft ' + jahrVon(p.taufe) + ')' : ' (belegt ab ' + p.jahr + ')');
  };
  function svg(tag, attribute, text) {
    const el = document.createElementNS(SVG, tag);
    for (const [k, v] of Object.entries(attribute)) el.setAttribute(k, v);
    if (text) el.textContent = text;
    return el;
  }
  function original(l) {
    const a = element('a', l.taufe + ' ↗');
    a.href = l.link;
    a.target = '_blank';
    a.rel = 'noopener noreferrer';
    return a;
  }

  // Bäume eines Namens: Wurzeln sind Paten, deren eigener Namenspate nicht zugeordnet ist.
  function baeume(name, nurGestuetzt) {
    const linien = daten.linien.filter(l => l.name === name && (!nurGestuetzt || l.art === 'gestuetzt'));
    const kinder = d3.group(linien, l => l.pate);
    const vonPate = new Map(linien.map(l => [l.kind, l]));
    const jahr = id => daten.personen[id].jahr;
    const zeilen = (id, tiefe = 0) => [{id, tiefe, linie: vonPate.get(id)},
      ...[...(kinder.get(id) || [])].sort((a, b) => a.datum.localeCompare(b.datum)).flatMap(l => zeilen(l.kind, tiefe + 1))];
    return [...kinder.keys()].filter(id => !vonPate.has(id)).map(id => zeilen(id))
      .sort((a, b) => b.length - a.length || jahr(a[0].id) - jahr(b[0].id));
  }

  function einrichten() {
    namen = d3.rollups(daten.linien, v => v.length, l => l.name).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0], 'de'));
    auswahl.replaceChildren(...namen.map(([name, zahl]) => new Option(name + ' (' + zahl + ')', name)));
    const liste = document.querySelector('#ns-personen');
    const ids = new Set(daten.linien.flatMap(l => [l.pate, l.kind]));
    liste.replaceChildren(...[...ids].sort((a, b) => titel(a).localeCompare(titel(b), 'de')).map(id => new Option(id, titel(id) + ' · ' + id)));
    const z = daten.zahlen;
    const text = document.querySelector('#ns-einleitung');
    text.textContent = 'In Horneburg trägt bei ' + Math.round(100 * z.mit_patenname / z.taufen) + ' % der Taufen das Kind einen Rufnamen seines Paten (' +
      z.mit_patenname.toLocaleString('de') + ' von ' + z.taufen.toLocaleString('de') + '). Bei ' + z.verknuepft.toLocaleString('de') +
      ' davon ließ sich der Pate einer Person im OFB zuordnen. So wird sichtbar, wie ein Name über Generationen und Familien weiterwandert.';
    document.querySelector('#ns-vertretung').textContent = ' (' + z.vertretung + ' Taufen mit Patennamen)';
    const prozent = (feld, art) => daten.gegenprobe.map(g => g[feld][art].toLocaleString('de') + ' %').join(' und ');
    document.querySelector('#ns-gegenprobe').textContent = 'Gegenprobe: Verschiebt man die Patendaten absichtlich um 100 Jahre, dürfte kein Pate mehr passen. ' +
      'Durch Zufall finden sich trotzdem gestützte Zuordnungen bei ' + prozent('zufall', 'gestuetzt') + ' der Taufen mit Patennamen (echt: ' + prozent('echt', 'gestuetzt') +
      ') und Vorschläge bei ' + prozent('zufall', 'vorschlag') + ' (echt: ' + prozent('echt', 'vorschlag') + '), jeweils für ' +
      daten.gegenprobe.map(g => g.von + '–' + g.bis).join(' und ') + '.';
    // Einstieg: der Name mit dem größten Baum
    aktuell = d3.greatest(namen, ([name]) => baeume(name, false)[0].length)[0];
  }

  function ausAdresse() {
    const [, , thema, name, id] = decodeURIComponent(location.hash.slice(1)).split('/');
    if (thema !== 'namensstammbaum' || !name || !namen.some(([n]) => n === name)) return;
    aktuell = name;
    gewaehlt = daten.linien.some(l => l.name === name && (l.pate === id || l.kind === id)) ? id : '';
  }
  function merken() {
    history.replaceState(history.state, '', '#Horneburg/namen/namensstammbaum/' + encodeURIComponent(aktuell) + (gewaehlt ? '/' + gewaehlt : ''));
  }

  // Alle Glieder vor und nach der gewählten Person
  function kette(linien) {
    if (!gewaehlt) return null;
    const ids = new Set([gewaehlt]);
    for (let l; (l = linien.find(x => x.kind === [...ids].at(-1)));) ids.add(l.pate);
    const nach = id => linien.filter(l => l.pate === id).forEach(l => { ids.add(l.kind); nach(l.kind); });
    nach(gewaehlt);
    return ids;
  }

  function karte(ziel) {
    ziel.hidden = !gewaehlt;
    if (!gewaehlt) return;
    const p = daten.personen[gewaehlt];
    const von = [...daten.linien, ...daten.offen].find(l => l.name === aktuell && l.kind === gewaehlt);
    const an = daten.linien.filter(l => l.name === aktuell && l.pate === gewaehlt).sort((a, b) => a.datum.localeCompare(b.datum));
    const inhalt = [];
    const h = element('h3', '');
    const a = element('a', p.name);
    a.href = adresse(gewaehlt);
    h.append(a);
    inhalt.push(h, element('p', [p.taufe ? 'Getauft ' + datumText(p.taufe) : 'Taufe nicht zugeordnet, belegt ab ' + p.jahr,
      p.tod ? 'gestorben ' + datumText(p.tod) : '', gewaehlt].filter(Boolean).join(' · ')));
    const auch = daten.auch[aktuell]?.[gewaehlt];
    if (auch) inhalt.push(element('p', 'In einem anderen Eintrag „' + auch + '“ genannt.'));
    if (von) {
      const absatz = element('p', '');
      absatz.append('Name „' + aktuell + '“ ' + (!von.pate ? 'laut Taufeintrag von ' : daten.personen[von.pate].frau ? 'von der Patin ' : 'vom Paten '), element('strong', von.pate ? daten.personen[von.pate].name : von.text),
        von.pate ? ' (im Taufeintrag „' + von.text + '“). ' : ', im OFB keiner Person zugeordnet. ', original(von));
      inhalt.push(absatz);
      if (von.pate) inhalt.push(element('p', begruendung(von)));
    } else if (p.taufe) {
      inhalt.push(element('p', 'Bei der eigenen Taufe ist kein Pate mit dem Namen „' + aktuell + '“ gefunden.'));
    }
    if (an.length) {
      const liste = element('ul', '');
      for (const l of an) {
        const li = element('li', '');
        const kind = element('a', daten.personen[l.kind].name);
        kind.href = adresse(l.kind);
        li.append(datumText(l.datum) + ' ', kind, l.verwandt ? ' · ' + l.verwandt + ' des Kindes' : '', l.art === 'vorschlag' ? ' · Vorschlag' : '', ' · ', original(l));
        liste.append(li);
      }
      inhalt.push(element('p', 'Gab den Namen als ' + (p.frau ? 'Patin' : 'Pate') + ' weiter an:'), liste);
    }
    ziel.replaceChildren(...inhalt);
  }
  function begruendung(l) {
    const grund = l.art === 'gestuetzt'
      ? 'Gestützte Zuordnung: Nur diese Person passt nach Name und Lebenszeit' + (l.verwandt ? ', und sie ist nach dem OFB mit dem Kind verwandt (' + l.verwandt + ').' : ', mit mindestens zwei übereinstimmenden Vornamen.')
      : 'Vorschlag: Name und Lebenszeit passen' + (l.verwandt ? ', nach dem OFB verwandt (' + l.verwandt + ').' : '.');
    return grund + (l.text.includes('?') ? ' Die Lesung des Patennamens ist unsicher.' : '') + (l.weitere.length
      ? ' Auch möglich, eventuell dieselbe Person unter anderer ID: ' + l.weitere.map(id => daten.personen[id].name + ' (' + id + ')').join(', ') + '.' : '');
  }

  function zeichnen(el) {
    const nur = umfang.value === 'gestuetzt';
    const linien = daten.linien.filter(l => l.name === aktuell && (!nur || l.art === 'gestuetzt'));
    const gruppen = baeume(aktuell, nur);
    const hervor = kette(linien);
    const ohne = daten.ohne_zuordnung[aktuell] || 0;
    document.querySelector('#ns-stand').textContent = aktuell + ' · ' + linien.length + (linien.length === 1 ? ' Weitergabe' : ' Weitergaben') + ' an ein Patenkind' +
      (ohne ? ' · bei ' + (ohne === 1 ? 'einer weiteren Taufe' : ohne + ' weiteren Taufen') + ' trägt der Pate den Namen ebenso, ist aber keiner Person zugeordnet' : '');
    if (!gruppen.length) { el.replaceChildren(element('p', 'Für diesen Namen gibt es keine gestützte Zuordnung.')); return; }
    const breite = Math.max(el.clientWidth, 760);
    const jahre = gruppen.flat().map(k => daten.personen[k.id].jahr);
    const x = d3.scaleLinear([d3.min(jahre), Math.max(d3.max(jahre), d3.min(jahre) + 50)], [LINKS, breite - RAND]);
    const hoehe = KOPF + d3.sum(gruppen, g => g.length * ZEILE + 16);
    const bild = svg('svg', {width: breite, height: hoehe, role: 'group', 'aria-label': 'Weitergabe des Namens ' + aktuell});
    for (const t of x.ticks(6)) {
      bild.append(svg('line', {x1: x(t), x2: x(t), y1: KOPF - 4, y2: hoehe, class: 'ns-gitter'}),
        svg('text', {x: x(t), y: 14, 'text-anchor': 'middle', class: 'ns-achse'}, String(t)));
    }
    const ebeneLinien = svg('g', {}), ebeneKnoten = svg('g', {});
    let y = KOPF + ZEILE / 2;
    for (const gruppe of gruppen) {
      const ort = new Map();
      for (const {id, linie} of gruppe) {
        const p = daten.personen[id];
        const px = x(p.jahr);
        ort.set(id, [px, y]);
        if (linie) {
          const [vx, vy] = ort.get(linie.pate);
          const weg = svg('path', {d: `M${vx},${vy}V${y}H${px}`, class: 'ns-linie' + (linie.art === 'vorschlag' ? ' ns-vorschlag' : '') +
            (hervor && !(hervor.has(id) && hervor.has(linie.pate)) ? ' ns-matt' : ''), stroke: linie.verwandt ? 'var(--ns-verwandt)' : 'var(--ns-fremd)'});
          ebeneLinien.append(weg);
        }
        const g = svg('g', {class: 'ns-knoten' + (id === gewaehlt ? ' ns-gewaehlt' : '') + (hervor && !hervor.has(id) ? ' ns-matt' : ''),
          tabindex: 0, role: 'button', 'data-id': id, 'aria-pressed': id === gewaehlt, 'aria-label': titel(id)});
        const text = svg('text', {x: px + 11, y: y + 5}, p.name + ' ');
        text.append(svg('tspan', {class: 'ns-jahr'}, p.taufe ? String(p.jahr) : 'ab ' + p.jahr));
        const hinweis = linie ? 'Pate laut Eintrag: ' + linie.text + (linie.verwandt ? ' (' + linie.verwandt + ')' : '') : titel(id);
        g.append(svg('title', {}, hinweis), svg('rect', {x: px - 10, y: y - ZEILE / 2, width: Math.min(breite - px + 10, 30 + 7.6 * (p.name.length + 7)), height: ZEILE, rx: 6, class: 'ns-flaeche'}),
          svg('circle', {cx: px, cy: y, r: 5.5, class: p.taufe ? '' : 'ns-ohne'}), text);
        ebeneKnoten.append(g);
        y += ZEILE;
      }
      y += 16;
    }
    bild.append(ebeneLinien, ebeneKnoten);
    el.replaceChildren(bild);
  }

  function neu(fokus) {
    gezeichnet = '';
    merken();
    dash.draw('namensstammbaum');
    const knoten = fokus && document.querySelector('#namensstammbaum [data-id="' + fokus + '"]');
    if (!knoten) return;
    knoten.focus({preventScroll: true});
    // Die Karte klebt am unteren Rand und darf die gewählte Person nicht verdecken.
    const verdeckt = gewaehlt ? knoten.getBoundingClientRect().bottom + 12 - document.querySelector('#ns-karte').getBoundingClientRect().top : 0;
    if (verdeckt > 0) window.scrollBy(0, verdeckt);
  }
  auswahl.addEventListener('change', () => { aktuell = auswahl.value; gewaehlt = ''; suche.value = ''; neu(); });
  umfang.addEventListener('change', () => neu());
  suche.addEventListener('change', () => {
    const id = suche.value.match(/I\d{5,}$/)?.[0];
    const linie = id && (daten.linien.find(l => l.name === aktuell && (l.kind === id || l.pate === id)) || daten.linien.find(l => l.kind === id || l.pate === id));
    if (!linie) return;
    aktuell = linie.name;
    gewaehlt = id;
    umfang.value = 'alle';
    neu();
    document.querySelector('#namensstammbaum [data-id="' + id + '"]')?.scrollIntoView({block: 'center'});
  });
  const flaeche = document.querySelector('#namensstammbaum .ns-rollen');
  const waehlen = ev => {
    const id = ev.target.closest('[data-id]')?.dataset.id;
    if (!id) return;
    ev.preventDefault();
    gewaehlt = gewaehlt === id ? '' : id;
    neu(id);
  };
  flaeche.addEventListener('click', waehlen);
  flaeche.addEventListener('keydown', ev => { if (ev.key === 'Enter' || ev.key === ' ') waehlen(ev); });

  dash.draw('namensstammbaum', el => {
    const satz = dash.data('namensstammbaum');
    if (satz.status !== 'ok') {
      el.textContent = satz.status === 'loading' ? 'Namensstammbaum wird geladen …' : 'Der Namensstammbaum konnte nicht geladen werden.';
      return;
    }
    if (!daten) { daten = satz.data; einrichten(); }
    ausAdresse();
    const stand = [aktuell, gewaehlt, umfang.value, el.clientWidth].join('|');
    if (stand === gezeichnet) return;
    gezeichnet = stand;
    auswahl.value = aktuell;
    zeichnen(el);
    karte(document.querySelector('#ns-karte'));
  });
})();
