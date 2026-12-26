// Der ausgewählte Personenpfad bestimmt die Pfeile. Gemeinsame Eltern ergänzen den Kontext.
(() => {
  // Aufgelöste Farben bleiben auch im eigenständigen PNG erhalten.
  function farben() {
    const stil = getComputedStyle(document.documentElement);
    const wert = name => stil.getPropertyValue('--' + name).trim();
    return {akzent: wert('akzent'), grau: wert('color-fg-muted'), schrift: wert('color-fg'),
      linie: wert('color-border-line'), panel: wert('color-panel'), hell: wert('hell'), grund: wert('color-bg')};
  }
  const breite = 168, spalte = 348, paarAbstand = breite + 84;
  // Nur bei mehreren Partnerschaften hervorheben. Die gemeinsame Person
  // behält ihren eigenen Rahmen, die Farbe endet bei den direkten Kindern.
  function paarfarben(paare) {
    const palette = matchMedia('(prefers-color-scheme: dark)').matches
      ? ['#83baff', '#ffb467', '#daacff', '#ff91ac', '#bbd76d', '#70d7e6']
      : ['#2365b2', '#b5520b', '#8042b2', '#b33259', '#59751b', '#08798c'];
    const vergeben = new Map();
    for (const paar of paare) {
      if (paar.person.paare.length < 2) continue;
      const id = paar.familien[0];
      if (!vergeben.has(id)) vergeben.set(id, palette[vergeben.size % palette.length]);
      paar.farbe = vergeben.get(id);
      paar.partner.rahmen = paar.farbe;
      for (const kind of paar.person.children ?? []) {
        if (paar.familien.includes(kind.data.familie)) kind.rahmen = paar.farbe;
      }
    }
  }
  const messung = document.createElement('canvas').getContext('2d');
  function zeilen(text, platz, font) {
    messung.font = font;
    const liste = [];
    let zeile = '';
    for (const wort of text.split(' ')) {
      if (messung.measureText((zeile + ' ' + wort).trim()).width > platz && zeile) {
        liste.push(zeile);
        zeile = '';
      }
      for (const zeichen of (zeile ? ' ' : '') + wort) {
        if (messung.measureText(zeile + zeichen).width > platz) {
          liste.push(zeile);
          zeile = '';
        }
        zeile += zeichen;
      }
    }
    return [...liste, zeile];
  }

  function rolle(art, geschlecht) {
    const formen = {
      Elternteil: ['Vater', 'Mutter'], Kind: ['Sohn', 'Tochter'],
      Geschwister: ['Bruder', 'Schwester'], 'Partner/-in': ['Partner', 'Partnerin']
    };
    if (!geschlecht) return art;
    return formen[art][geschlecht === 'm' ? 0 : 1];
  }

  function bezeichnung(abstammung, schritte, geschlecht) {
    if (!abstammung || schritte.some(s => s.art === 'Partner/-in')) {
      return schritte.map(s => s.label).join(' → ');
    }
    const {a, b} = abstammung;
    const nah = Math.min(a, b), fern = Math.max(a, b);
    const form = (m, w, neutral) => geschlecht === 'm' ? m : geschlecht === 'w' ? w : neutral;
    if (!nah) {
      if (fern === 1) return rolle(a ? 'Elternteil' : 'Kind', geschlecht);
      if (fern > 5) return (a ? 'Vorfahre' : 'Nachkomme') + ' über ' + fern + ' Generationen';
      const name = a ? form('Großvater', 'Großmutter', 'Großelternteil') : form('Enkel', 'Enkelin', 'Enkelkind');
      return fern === 2 ? name : 'Ur' + 'ur'.repeat(fern - 3) + name.toLowerCase();
    }
    if (fern === 1) return rolle('Geschwister', geschlecht);
    if (nah === 1) {
      if (fern > 5) return 'Seitenlinie über Geschwister · ' + (fern - 1) + ' Generationen Unterschied';
      const name = a > b ? form('Onkel', 'Tante', 'Onkel oder Tante') : form('Neffe', 'Nichte', 'Neffe oder Nichte');
      if (fern === 2) return name;
      const vorsilbe = ['Groß', 'Urgroß', 'Ururgroß'][fern - 3];
      return name.split(' oder ').map(n => vorsilbe + n.toLowerCase()).join(' oder ');
    }
    const abstand = fern - nah;
    return form('Cousin', 'Cousine', 'Cousin/Cousine') + ' ' + (nah - 1) + '. Grades' +
      (abstand ? ' · ' + abstand + (abstand === 1 ? ' Generation' : ' Generationen') + ' Unterschied' : '');
  }

  function anordnen(weg, elternVon) {
    const karten = [];
    function karte(id, x, y) {
      const punkt = {id, x, y};
      karten.push(punkt);
      return punkt;
    }
    let links = karte(weg[0].von, 0, 0);
    const pfeile = [], familien = [], grade = [];
    const kontext = [];
    for (const [nr, s] of weg.entries()) {
      const dy = s.art === 'Elternteil' ? -1 : s.art === 'Kind' ? 1 : 0;
      const wende = dy && pfeile.at(-1)?.dy === -dy;
      const rechts = karte(s.bis, links.x + (!dy || wende ? spalte : 0), links.y + dy);
      pfeile.push({links, rechts, dy, label: s.label});
      if (s.art === 'Geschwister' || (wende && dy === 1)) {
        const start = wende ? pfeile[nr - 1].links : links;
        const gemeinsam = [...elternVon[start.id].keys()].filter(i => elternVon[rechts.id].has(i));
        const mitte = (start.x + rechts.x) / 2;
        kontext.push({start, rechts, gemeinsam, mitte, spitze: wende ? links : null});
        // Cousinengrade nur entlang zweier paralleler Abstammungslinien.
        const index = nr - (wende ? 2 : 1);
        for (let grad = 1; pfeile[index - grad + 1]?.dy === -1 && weg[nr + grad]?.art === 'Kind'; grad++) {
          grade.push({x: mitte, y: start.y + grad, text: 'Cousins ' + grad + '. Grades'});
        }
      }
      links = rechts;
    }
    // Erst nach dem Pfad die freien Plätze für zusätzliche Eltern belegen.
    for (const {start, rechts, gemeinsam, mitte, spitze} of kontext) {
      const eltern = spitze ? [spitze] : [];
      for (const id of gemeinsam) {
        if (karten.some(k => k.id === id)) continue;
        const y = start.y - 1;
        const ideal = spitze ? rechts.x : mitte + (eltern.length - (gemeinsam.length - 1) / 2) * 194;
        let x = ideal;
        for (let n = 1; karten.some(k => k.y === y && Math.abs(k.x - x) < breite + 12); n++) {
          x = ideal + (n % 2 ? 1 : -1) * Math.ceil(n / 2) * 194;
        }
        eltern.push(karte(id, x, y));
      }
      if (eltern.length) familien.push({start, rechts, eltern, wende: !!spitze});
    }
    return {karten, pfeile, familien, grade};
  }

  function zeichneBaum(daten, layout, enden, mitWikiTree = false) {
    const {karten, pfeile = [], familien = [], grade = [], aeste = [], geschwister = []} = layout;
    const palette = farben();
    const {akzent, grau, schrift, panel, hell, grund} = palette;
    for (const k of karten) {
      const [id, name] = daten.knoten[k.id];
      const [geburt, taufe, tod] = daten.lebensdaten[id] || [];
      const jahr = d => d.slice(0, 4) + (d.length > 4 && d.includes('?') ? '?' : '');
      const anfang = geburt ? '* ' + jahr(geburt) : taufe ? 'Taufe ' + jahr(taufe) : '* ?';
      k.daten = anfang + '  ·  † ' + (tod ? jahr(tod) : '?');
      k.zeilen = zeilen(name, breite - 20, 'bold 14px Arial');
    }
    const namenshoehe = Math.max(2, ...karten.map(k => k.zeilen.length)) * 17;
    const hoehe = 96 + namenshoehe;
    const reihe = hoehe + (layout.paare?.length ? 112 : 90);
    const x0 = d3.min(karten, k => k.x) - breite / 2 - 22;
    const platzOben = layout.paare?.some(p => p.versatz > 1) ? 54 : 22;
    const y0 = d3.min(karten, k => k.y) * reihe - hoehe / 2 - platzOben;
    const w = d3.max(karten, k => k.x) + breite / 2 + 22 - x0;
    const h = d3.max(karten, k => k.y) * reihe + hoehe / 2 + 22 - y0;
    const inhalt = d3.create('svg:g').attr('font-family', 'Arial, sans-serif').attr('text-anchor', 'middle');
    const bild = inhalt.append('g').attr('transform', 'translate(' + (-x0) + ',' + (-y0) + ')');
    function linie(punkte, farbe, dicke) {
      bild.append('path').attr('d', d3.line()(punkte)).attr('fill', 'none')
        .attr('stroke', farbe).attr('stroke-width', dicke).attr('stroke-linejoin', 'miter');
    }
    function text(gruppe, x, y, wert, groesse, farbe, fett = false) {
      return gruppe.append('text').attr('x', x).attr('y', y).attr('font-size', groesse)
        .attr('font-weight', fett ? 'bold' : 'normal').attr('fill', farbe).text(wert);
    }
    for (const {person, partner, heirat, versatz, farbe} of layout.paare ?? []) {
      const y = person.y * reihe;
      const mitte = (person.x + partner.x) / 2;
      const label = heirat ? (heirat === '?' ? 'Ehe' : '⚭ ' + heirat) : 'Elternpaar';
      // Ab der dritten Partnerschaft führt die Paarlinie oberhalb der anderen Karten entlang.
      const oben = y - hoehe / 2 - 26;
      if (versatz > 1) {
        const x = person.x + 36;
        linie([[x, y], [x, oben], [partner.x, oben], [partner.x, y]], farbe ?? grau, farbe ? 3 : 1.6);
      } else linie([[person.x, y], [partner.x, y]], farbe ?? grau, farbe ? 3 : 1.6);
      text(bild, mitte, (versatz > 1 ? oben : y) + 4, label, 13, farbe ?? akzent, true)
        .attr('stroke', grund).attr('stroke-width', 5).attr('paint-order', 'stroke');
    }
    // Eine waagerechte Linie je Geschwistergruppe. Überlappende Äste
    // verschiedener Paare liegen versetzt, damit sie nicht zusammenlaufen.
    for (const [ebene, generation] of d3.group(aeste, a => a.source.y)) {
      const y = ebene * reihe;
      const gruppen = d3.group(generation, a => a.source, a => layout.paare ? a.target.data.familie : null);
      const zweige = [];
      for (const [person, gruppenJePerson] of gruppen) {
        for (const [familie, kinder] of gruppenJePerson) {
          const paar = person.paare.find(p => p.familien.includes(familie));
          const x = !paar ? person.x : paar.versatz > 1 ? paar.partner.x : (person.x + paar.partner.x) / 2;
          const ziele = kinder.map(a => a.target.x);
          zweige.push({x, ziele, farbe: paar?.farbe, start: paar && paar.versatz <= 1 ? y + 10 : y,
            links: Math.min(x, ...ziele), rechts: Math.max(x, ...ziele), spur: 0});
        }
      }
      zweige.sort((a, b) => a.x - b.x);
      for (let i = 1; i < zweige.length; i++) {
        if (zweige[i].links <= zweige[i - 1].x) zweige[i].spur = zweige[i - 1].spur + 1;
      }
      for (let i = zweige.length - 2; i >= 0; i--) {
        if (zweige[i].rechts >= zweige[i + 1].x) zweige[i].spur = zweige[i + 1].spur + 1;
      }
      const zielY = generation[0].target.y * reihe;
      const mitte = (y + zielY) / 2;
      const max = d3.max(zweige, z => z.spur);
      for (const ast of zweige) {
        const knick = mitte + (ast.spur - max / 2) * Math.min(14, 48 / (max || 1));
        for (const ziel of ast.ziele) {
          linie([[ast.x, ast.start], [ast.x, knick], [ziel, knick], [ziel, zielY]], ast.farbe ?? akzent, ast.farbe ? 3 : 2);
        }
      }
    }
    // Die Geschwisterlinie zweigt unterhalb der Elternlinie ab.
    for (const [nr, [kind, erstes]] of geschwister.entries()) {
      const y = kind.y * reihe;
      const ast = y - reihe / 2 + 16 + 9 * (nr % 3);
      linie([[kind.x, y], [kind.x, ast], [erstes.x, ast]], akzent, 2);
    }
    for (const {start, rechts, eltern, wende} of familien) {
      const oben = (start.y - 1) * reihe;
      const mitte = d3.mean(eltern, k => k.x);
      const ast = oben + reihe / 2;
      if (eltern.length > 1) linie(eltern.map(k => [k.x, oben]), grau, 1.5);
      if (wende) continue;
      linie([[mitte, oben], [mitte, ast]], grau, 1.5);
      const unten = start.y * reihe - hoehe / 2;
      linie([[start.x, unten], [start.x, ast], [rechts.x, ast], [rechts.x, unten]], grau, 1.5);
    }
    for (const {links, rechts, dy, label} of pfeile) {
      const x = links.x, y = links.y * reihe, ziel = rechts.x;
      const mitte = (x + ziel) / 2, halb = y + dy * reihe / 2;
      const ende = dy ? ziel : ziel - breite / 2 - 3;
      const unten = dy ? rechts.y * reihe - dy * (hoehe / 2 + 3) : y;
      linie(dy ? [[x, y], [x, halb], [ziel, halb], [ziel, unten]] : [[x, y], [ende, y]], akzent, 2);
      const spitze = bild.append('g').attr('transform', 'translate(' + ende + ',' + unten + ') rotate(' + (90 * dy) + ')');
      spitze.append('path').attr('d', 'M-9,-5 L0,0 L-9,5').attr('fill', 'none').attr('stroke', akzent).attr('stroke-width', 2);
      text(bild, mitte, halb + 5, label, 14, akzent).attr('stroke', grund).attr('stroke-width', 6).attr('paint-order', 'stroke');
    }
    for (const grad of grade) text(bild, grad.x, grad.y * reihe + 4, grad.text, 13, grau);
    for (const k of karten) {
      const ende = enden.has(k.id);
      const karte = bild.append('g').datum(k.id).attr('class', 'baum-person').attr('transform', 'translate(' + k.x + ',' + (k.y * reihe - hoehe / 2) + ')');
      if (k.partner) karte.classed('baum-partner', true);
      if (k.rahmen) karte.classed('baum-zweig', true);
      function rahmen(y, farbe) {
        return karte.append('rect').attr('x', -breite / 2).attr('y', y).attr('width', breite)
          .attr('height', hoehe).attr('rx', 10).attr('fill', farbe);
      }
      rahmen(3, palette.linie);
      rahmen(0, ende ? hell : panel).attr('stroke', k.rahmen ?? (ende ? akzent : palette.linie))
        .attr('stroke-width', k.rahmen ? 3 : ende ? 2.5 : 1).attr('stroke-dasharray', daten.knoten[k.id][8] ? '5 3' : null);
      const [pid] = daten.knoten[k.id];
      const wikiTreeId = mitWikiTree && daten.wikitree?.[pid]?.[0];
      if (wikiTreeId) {
        // Der Profillink liegt über der Karte und ist getrennt von deren Schaltfläche bedienbar.
        const profil = bild.append('a').attr('class', 'baum-wikitree')
          .attr('transform', karte.attr('transform'))
          .attr('href', 'https://www.wikitree.com/wiki/' + encodeURIComponent(wikiTreeId))
          .attr('target', '_blank').attr('rel', 'noopener noreferrer');
        const titel = 'WikiTree-Profil öffnen · ' + wikiTreeId;
        profil.attr('aria-label', titel).append('title').text(titel);
        profil.append('image').attr('href', 'wikitree-logo.png')
          .attr('x', -18).attr('y', 10).attr('width', 36).attr('height', 36);
      } else {
        karte.append('circle').attr('cy', 28).attr('r', 18).attr('fill', ende || k.partner ? panel : hell)
          .attr('stroke', k.partner ? grau : 'none');
        karte.append('path').attr('d', 'M-12 38 Q-12 23 0 29 Q12 23 12 38 Q0 49 -12 38 M-6 22 a6 6 0 1 0 12 0 a6 6 0 1 0 -12 0')
          .attr('fill', ende ? akzent : grau);
      }
      const versatz = (namenshoehe - 17 * k.zeilen.length) / 2;
      k.zeilen.forEach((name, i) => text(karte, 0, 66 + versatz + 17 * i, name, 14, schrift, true));
      text(karte, 0, hoehe - 15, k.daten, 13, grau);
      const [gesamt, familie] = daten.quellenanzahl[pid];
      const zahlen = karte.append('g').attr('transform', 'translate(' + (breite / 2 - 22) + ',0)');
      zahlen.append('title').text('Quellen insgesamt: ' + gesamt + ', davon Familienbelege: ' + familie);
      text(zahlen, 0, 22, gesamt, 14, schrift, true);
      text(zahlen, 0, 39, '(' + familie + ')', 13, grau);
    }
    merkfelder(inhalt, daten);
    return {inhalt, w, h, palette, startX: karten[0].x - x0, startY: karten[0].y * reihe - y0};
  }

  async function alsPng(baum, kopf, titel) {
    const {grund, akzent, schrift} = baum.palette;
    const w = Math.max(560, baum.w);
    const svg = d3.create('svg').attr('xmlns', 'http://www.w3.org/2000/svg')
      .attr('font-family', 'Arial, sans-serif').attr('text-anchor', 'middle');
    svg.append('rect').attr('width', '100%').attr('height', '100%').attr('fill', grund);
    let y = 12;
    for (const [nr, wert] of kopf.entries()) {
      for (const teil of zeilen(wert, w - 48, 'bold 18px Arial')) {
        y += 26;
        svg.append('text').attr('x', w / 2).attr('y', y).attr('font-size', nr === 2 ? 16 : 18)
          .attr('font-weight', nr === 2 ? 'normal' : 'bold').attr('fill', nr === 2 ? akzent : schrift).text(teil);
      }
    }
    const h = baum.h + y + 16;
    const faktor = Math.min(3, 8192 / Math.max(w, h), Math.sqrt(15000000 / (w * h)));
    const canvas = document.createElement('canvas');
    canvas.width = Math.round(w * faktor);
    canvas.height = Math.round(h * faktor);
    svg.attr('width', canvas.width).attr('height', canvas.height).attr('viewBox', '0 0 ' + w + ' ' + h);
    const kopie = baum.inhalt.node().cloneNode(true);
    kopie.querySelectorAll('.baum-merken').forEach(feld => feld.remove());
    const logos = kopie.querySelectorAll('.baum-wikitree image');
    if (logos.length) {
      // Das exportierte SVG wird als Bild geladen und benötigt eingebettete Grafiken.
      const antwort = await fetch(logos[0].getAttribute('href'));
      if (!antwort.ok) throw new Error('Das WikiTree-Logo konnte nicht geladen werden.');
      const grafik = await antwort.blob();
      const eingebettet = await new Promise((resolve, reject) => {
        const leser = new FileReader();
        leser.onload = () => resolve(leser.result);
        leser.onerror = () => reject(leser.error);
        leser.readAsDataURL(grafik);
      });
      logos.forEach(logo => logo.setAttribute('href', eingebettet));
    }
    kopie.setAttribute('transform', 'translate(' + ((w - baum.w) / 2) + ',' + (y + 16) + ')');
    svg.node().append(kopie);
    const bild = new Image();
    bild.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(new XMLSerializer().serializeToString(svg.node()));
    await bild.decode();
    canvas.getContext('2d').drawImage(bild, 0, 0);
    const blob = await new Promise(resolve => canvas.toBlob(resolve, 'image/png'));
    if (!blob) throw new Error('PNG konnte nicht erstellt werden.');
    return new File([blob], titel + '.png', {type: 'image/png'});
  }

  window.beziehungsdiagramm = (ansicht, daten, weg, elternVon, abstammung, auswahl) => {
    const von = weg[0].von, bis = weg.at(-1).bis;
    const name = i => daten.knoten[i][1];
    const geschlecht = i => daten.geschlecht?.[daten.knoten[i][0]];
    const schritte = weg.map(s => ({...s, label: rolle(s.art, geschlecht(s.bis))}));
    const kopf = [name(von), name(bis), bezeichnung(abstammung, schritte, geschlecht(bis))];
    const baum = zeichneBaum(daten, anordnen(schritte, elternVon), new Set([von, bis]));
    const dialog = anzeigen(ansicht, baum, 'Beziehungsdiagramm', kopf, [name(von), ...schritte.map(s => s.label + ' ' + name(s.bis))]);
    personenAuswahl(baum, daten, auswahl);
    return dialog;
  };

  // Abstand jeder erreichbaren Person zur Ausgangsperson. Wer über verschieden
  // lange Linien verbunden ist (und alle dahinter), hat keine eindeutige Zeile.
  function generationen(start, weiter) {
    const tiefe = new Map([[start, 0]]);
    const mehrdeutig = new Set();
    for (const [id, t] of tiefe) {
      for (const ziel of weiter(id)) {
        if (!tiefe.has(ziel)) tiefe.set(ziel, t + 1);
        else if (tiefe.get(ziel) !== t + 1) mehrdeutig.add(ziel);
      }
    }
    for (const id of mehrdeutig) for (const ziel of weiter(id)) mehrdeutig.add(ziel);
    return {tiefe, mehrdeutig};
  }

  // Heiraten zwei Nachfahren derselben Generation, steht das Paar nur einmal im Baum:
  // Der Gast wird neben dem Gastgeber gezeichnet und zusätzlich mit seinen eigenen Eltern verbunden.
  // Ergebnis: Gast -> Gastgeber.
  function paareImBaum(start, beziehungen) {
    const kinderVon = id => beziehungen.kinderJeElternteil.get(id)?.keys() ?? [];
    const partnerVon = id => new Set((beziehungen.paare.get(id) ?? []).map(p => p.partner));
    const {tiefe, mehrdeutig} = generationen(start, kinderVon);
    const gastgeber = new Map();
    for (const [id, t] of tiefe) {
      if (mehrdeutig.has(id) || gastgeber.has(id)) continue;
      for (const partner of partnerVon(id)) {
        // Ein Gast mit weiteren Ehen könnte diese neben dem Gastgeber nicht zeigen.
        if (tiefe.get(partner) !== t || mehrdeutig.has(partner) || partnerVon(partner).size > 1) continue;
        gastgeber.set(partner, id);
      }
    }
    return gastgeber;
  }

  // Zwei zusätzlich verbundene Zweige nebeneinander stellen, damit die Linie kurz bleibt.
  // rechts: Der Zweig „bis“ steht rechts vom Zweig „von“.
  function zweigeZusammenruecken(verbindungen) {
    for (const {von, bis, rechts} of verbindungen) {
      const ahn = von.path(bis).reduce((a, b) => a.depth < b.depth ? a : b);
      const anRand = (kind, ende) => {
        const reihe = kind.parent.children;
        // Kinder verschiedener Ehen bleiben unter ihrem Elternpaar.
        const gleich = reihe.filter(k => k !== kind && k.data.platz === kind.data.platz);
        const andere = reihe.filter(k => k.data.platz !== kind.data.platz);
        const vorn = andere.filter(k => k.data.platz < kind.data.platz);
        const hinten = andere.filter(k => k.data.platz > kind.data.platz);
        kind.parent.children = [...vorn, ...(ende ? [...gleich, kind] : [kind, ...gleich]), ...hinten];
      };
      let a = von, b = bis;
      for (; a.parent !== ahn; a = a.parent) anRand(a, rechts);
      if (b === ahn) {
        anRand(a, rechts);
        continue;
      }
      for (; b.parent !== ahn; b = b.parent) anRand(b, !rechts);
      if (a.data.platz !== b.data.platz) continue;
      const reihe = ahn.children.filter(k => k !== b);
      reihe.splice(reihe.indexOf(a) + (rechts ? 1 : 0), 0, b);
      ahn.children = reihe;
    }
  }

  window.stammbaum = (ansicht, daten, start, beziehungen, aufwaerts, auswahl) => {
    // Ehepartner sind Orientierungskarten. Nur die direkte Linie wird weiterverfolgt.
    const gastgeber = aufwaerts ? new Map() : paareImBaum(start, beziehungen);
    // Gemeinsame Vorfahren beider Elternteile stehen einmal, mit Linien zu jedem ihrer Kinder.
    const ahnen = aufwaerts ? generationen(start, id => beziehungen.elternVon[id].keys()) : null;
    const gezeichnet = new Set();
    function zweig(id, pfad, familie) {
      if (ahnen && !ahnen.mehrdeutig.has(id)) gezeichnet.add(id);
      pfad.add(id);
      const children = [], gaeste = [];
      const direkte = aufwaerts ? beziehungen.elternVon[id] : beziehungen.kinderJeElternteil.get(id);
      const paare = aufwaerts ? [] : beziehungen.paare.get(id) ?? [];
      // Trauung und Kinder können bei identischen Eltern-IDs in separaten
      // Familiensätzen stehen. Dieselbe Partnerkarte nur einmal zeichnen.
      const partnergruppen = d3.groups(paare, p => p.partner);
      const gruppen = partnergruppen.map(([partner, eintraege], nr) => ({
        partner, familien: eintraege.map(p => p.familie), heirat: eintraege.find(p => p.heirat)?.heirat,
        gast: gastgeber.get(partner) === id,
        versatz: partnergruppen.length === 1 ? 1 : nr === 0 ? -1 : nr
      }));
      for (const [ziel, f] of direkte ?? []) {
        if (gastgeber.has(ziel) || gezeichnet.has(ziel)) gaeste.push({id: ziel, familie: f});
        else if (!pfad.has(ziel)) children.push(zweig(ziel, pfad, f));
      }
      const platz = kind => gruppen.find(p => p.familien.includes(kind.familie))?.versatz ?? 0;
      for (const kind of children) kind.platz = platz(kind);
      children.sort((a, b) => a.platz - b.platz);
      pfad.delete(id);
      return {id, children, gaeste, gruppen, familie};
    }
    const wurzel = d3.hierarchy(zweig(start, new Set()));
    const gaeste = wurzel.descendants().flatMap(eltern => eltern.data.gaeste.map(g => ({...g, eltern})));
    const verbindungen = gaeste.map(({id, eltern}) => {
      if (aufwaerts) return {von: wurzel.find(k => k.data.id === id).parent, bis: eltern, rechts: true};
      const von = wurzel.find(k => k.data.gruppen.some(g => g.partner === id && g.gast));
      return {von, bis: eltern, rechts: von.data.gruppen.find(g => g.partner === id).versatz > 0};
    });
    zweigeZusammenruecken(verbindungen);
    // Haben zwei Vorfahren dieselben Eltern, genügt eine gemeinsame Geschwisterlinie.
    // Halbgeschwister werden einzeln mit dem gemeinsamen Elternteil verbunden.
    const geschwister = new Map();
    if (aufwaerts) {
      for (const [bis, liste] of d3.group(verbindungen, v => v.bis)) {
        const {von} = liste[0];
        if (!bis.children && liste.every(v => v.von === von) && von.children.length === liste.length) geschwister.set(bis, von);
      }
    }
    const ausdehnung = k => breite + k.data.gruppen.length * paarAbstand;
    d3.tree().nodeSize([1, aufwaerts ? -1 : 1])
      .separation((a, b) => (ausdehnung(a) + ausdehnung(b)) / 2 + (a.parent === b.parent ? 22 : 70))(wurzel);
    const direkteLinie = wurzel.descendants();
    const karten = [...direkteLinie];
    const personen = new Set(direkteLinie.map(k => k.data.id));
    const mehrfach = personen.size < direkteLinie.length;
    const paare = [];
    const gastkarten = new Map();
    for (const k of direkteLinie) {
      k.id = k.data.id;
      const gruppe = k.data.gruppen;
      // Eine Ehe rechts, zwei Ehen beidseits der Person. Den gesamten Block zentrieren.
      const links = gruppe.length > 1 ? 1 : 0;
      k.x += (links - gruppe.length / 2) * paarAbstand;
      k.paare = gruppe.map(({familien, partner: id, heirat, versatz, gast}) => {
        const partner = {id, x: k.x + versatz * paarAbstand, y: k.y, partner: !gast};
        if (gast) gastkarten.set(id, partner);
        karten.push(partner);
        return {person: k, partner, familien, heirat, versatz};
      });
      paare.push(...k.paare);
    }
    for (const id of gastkarten.keys()) personen.add(id);
    const anzahl = personen.size - 1;
    const titel = aufwaerts ? 'Vorfahren' : 'Nachfahren';
    const name = daten.knoten[start][1];
    const einheit = aufwaerts ? (anzahl === 1 ? ' Person' : ' Personen') : (anzahl === 1 ? ' Nachkomme' : ' Nachkommen');
    const info = anzahl ? anzahl + einheit + ' · ' + wurzel.height +
      (wurzel.height === 1 ? ' Generation' : ' Generationen') +
      (mehrfach ? ' · Einzelne Personen erscheinen in mehreren Zweigen.' : '')
      : 'Keine ' + titel + ' im Ortsfamilienbuch belegt.';
    const layout = {karten, aeste: [...wurzel.links(), ...gaeste.filter(g => !geschwister.has(g.eltern)).map(({id, familie, eltern}) => {
      const {x, y} = gastkarten.get(id) ?? direkteLinie.find(k => k.id === id);
      return {source: eltern, target: {x, y, data: {familie}}};
    })], geschwister: [...geschwister]};
    if (!aufwaerts) {
      paarfarben(paare);
      layout.paare = paare;
    }
    const baum = zeichneBaum(daten, layout, new Set([start]), true);
    // Beim Öffnen auch auf dem Smartphone die Partner der Ausgangsperson zeigen.
    baum.startX -= wurzel.x;
    baum.startBreite = ausdehnung(wurzel) + 32;
    const namen = new Set(karten.map(k => k.id));
    const dialog = anzeigen(ansicht, baum, titel, [name, titel, info], [...namen].map(i => daten.knoten[i][1]));
    personenAuswahl(baum, daten, auswahl);
    return dialog;
  };

  function merkfelder(inhalt, daten) {
    // Eigene Schaltfläche neben der Karte, damit das Merken keine Personendaten öffnet.
    inhalt.selectAll('.baum-person').each(function(id) {
      const [pid, name] = daten.knoten[id];
      const feld = d3.select(this.parentNode).insert('g', () => this.nextSibling)
        .attr('class', 'baum-merken').attr('role', 'checkbox').attr('tabindex', 0)
        .attr('transform', this.getAttribute('transform') + ' translate(' + (20 - breite / 2) + ',20)');
      feld.append('title').text(name + ' · Auf der Merkliste im Familiennetz');
      feld.append('rect').attr('x', -18).attr('y', -18).attr('width', 36).attr('height', 36).attr('fill', 'transparent');
      feld.append('rect').attr('x', -10).attr('y', -10).attr('width', 20).attr('height', 20).attr('rx', 4);
      feld.append('path').attr('d', 'M-6 0 L-2 5 L6 -5');
      ofbMerkliste.verbinden(feld.node(), pid, name);
    });
  }

  function personenAuswahl(baum, daten, auswahl) {
    baum.inhalt.selectAll('.baum-person')
      .attr('tabindex', 0).attr('role', 'button')
      .attr('aria-label', function(id) {
        return daten.knoten[id][1] + ' · ' + this.querySelector('title').textContent + ' · Personendaten öffnen';
      })
      .on('click', (ev, id) => {
        if (!ev.defaultPrevented) auswahl(id);
      })
      .on('keydown', (ev, id) => {
        if (ev.key !== 'Enter' && ev.key !== ' ') return;
        ev.preventDefault();
        auswahl(id);
      });
  }

  function anzeigen(ansicht, baum, titel, kopf, namen) {
    const dialog = document.createElement('dialog');
    dialog.className = 'baum';
    dialog.setAttribute('aria-label', titel);
    dialog.innerHTML = `
      <header>
        <div class="baum-leiste">
          <button class="baum-symbol" aria-label="Diagramm schließen" autofocus>×</button>
          <strong></strong>
          <button aria-label="Speichern und teilen" aria-expanded="false">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true">
              <circle cx="5" cy="12" r="3"/><circle cx="18" cy="5" r="3"/><circle cx="18" cy="19" r="3"/>
              <path d="M8 11L15 6M8 13L15 18"/>
            </svg>
          </button>
        </div>
        <div class="baum-kopf"><b></b><b></b></div>
      </header>
      <div class="baum-export" hidden>
        <button>Als PNG speichern</button>
        <button hidden>Teilen</button>
        <span role="status"></span>
      </div>
      <svg class="baum-flaeche" role="group"></svg>
      <div class="baum-zoom">
        <output></output>
        <button class="baum-symbol" aria-label="Vergrößern">+</button>
        <button class="baum-symbol" aria-label="Verkleinern">−</button>
        <button aria-label="Alle zeigen und zentrieren">Alle zeigen</button>
      </div>`;
    const [schliessen, menu, speichern, teilen, plus, minus, zentrieren] = dialog.querySelectorAll('button');
    const [start, ziel] = dialog.querySelectorAll('b');
    dialog.querySelector('strong').textContent = titel;
    start.textContent = kopf[0];
    ziel.textContent = kopf[1];
    const beschreibung = document.createElement('span');
    beschreibung.textContent = kopf[2];
    if (titel === 'Beziehungsdiagramm') ziel.append(beschreibung);
    else {
      ziel.remove();
      start.append(beschreibung);
    }
    const flaeche = d3.select(dialog.querySelector('.baum-flaeche'));
    flaeche.attr('aria-label', namen.join(', '));
    flaeche.node().append(baum.inhalt.node());
    const prozent = dialog.querySelector('output');
    const zoom = d3.zoom().clickDistance(5).on('zoom', ev => {
      baum.inhalt.attr('transform', ev.transform);
      prozent.value = Math.round(ev.transform.k * 100) + ' %';
    });
    function einpassen(startansicht = false) {
      const {width, height} = flaeche.node().getBoundingClientRect();
      if (!width || !height) return;
      const k = Math.min(width / baum.w, height / baum.h, 1.4);
      zoom.scaleExtent([k / 2, 5]);
      if (startansicht && k < 0.44) {
        const faktor = Math.min(0.78, width / (baum.startBreite ?? breite));
        const position = (platz, laenge, start) => laenge * faktor < platz
          ? (platz - laenge * faktor) / 2
          : Math.min(0, Math.max(platz - laenge * faktor, platz / 2 - start * faktor));
        const x = position(width, baum.w, baum.startX);
        const y = position(height, baum.h, baum.startY);
        flaeche.call(zoom.transform, d3.zoomIdentity.translate(x, y).scale(faktor));
        return;
      }
      flaeche.call(zoom.transform, d3.zoomIdentity.translate((width - k * baum.w) / 2, (height - k * baum.h) / 2).scale(k));
    }
    flaeche.call(zoom);
    plus.onclick = () => flaeche.call(zoom.scaleBy, 1.35);
    minus.onclick = () => flaeche.call(zoom.scaleBy, 1 / 1.35);
    zentrieren.onclick = () => einpassen();
    schliessen.onclick = () => dialog.close();
    const exportMenue = dialog.querySelector('.baum-export');
    const status = exportMenue.querySelector('[role=status]');
    let datei;
    async function vorbereiten() {
      speichern.disabled = true;
      status.textContent = 'PNG wird erstellt …';
      try {
        datei = await alsPng(baum, kopf, titel);
        status.textContent = '';
        teilen.hidden = !(navigator.share && navigator.canShare?.({files: [datei]}));
      } catch {
        status.textContent = 'PNG konnte nicht erstellt werden. Bitte erneut versuchen.';
      } finally {
        speichern.disabled = false;
      }
    }
    function menueZeigen(offen) {
      exportMenue.hidden = !offen;
      menu.setAttribute('aria-expanded', String(offen));
      if (offen && !datei && !speichern.disabled) vorbereiten();
    }
    menu.onclick = () => menueZeigen(exportMenue.hidden);
    flaeche.node().addEventListener('pointerdown', () => menueZeigen(false));
    speichern.onclick = () => {
      if (!datei) return vorbereiten();
      const link = document.createElement('a');
      link.href = URL.createObjectURL(datei);
      link.download = datei.name;
      link.click();
      setTimeout(() => URL.revokeObjectURL(link.href), 30000);
      menueZeigen(false);
    };
    teilen.onclick = async () => {
      try {
        await navigator.share({files: [datei], title: titel});
        menueZeigen(false);
      } catch (fehler) {
        if (fehler.name !== 'AbortError') status.textContent = 'Teilen fehlgeschlagen. Du kannst das PNG speichern.';
      }
    };
    const groesse = new ResizeObserver(() => einpassen(true));
    dialog.onclose = () => {
      groesse.disconnect();
      dialog.remove();
    };
    ansicht.append(dialog);
    dialog.showModal();
    groesse.observe(flaeche.node());
    einpassen(true);
    return dialog;
  }
})();
