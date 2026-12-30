(() => {
  const standardjahr = 1842;
  const belegarten = {
    direkt: 'Eigener Eintrag im Jahr',
    spanne: 'Zwischen eigenen Belegen',
    erwaehnt: 'Als weitere Person erwähnt'
  };
  const altersgruppen = ['0–5', '6–17', '18–39', '40–59', '60 und älter', 'Unbekannt'];
  const belegeFarben = {direkt: 155, spanne: 222, erwaehnt: 33};
  const sortierung = new Intl.Collator('de', {numeric: true});
  const normalisieren = text => text.toLocaleLowerCase('de');
  const datum = ofbPersonen.datumText;
  const element = ofbPersonen.element;
  const finde = (el, feld) => el.querySelector('[data-z="' + feld + '"]');

  function link(text, url) {
    const a = element('a', text);
    if (/^https:\/\//.test(url || '')) {
      a.href = url;
      a.target = '_blank';
      a.rel = 'noopener noreferrer';
      return a;
    }
    return element('span', text);
  }

  function farbwert(person, farbwahl) {
    return farbwahl === 'beruf' ? person.berufe[0] : person.nachname;
  }

  function punktfarbe(person, farbwahl, farbwerte) {
    if (farbwahl === 'beleg') return belegeFarben[person.art];
    return farbwerte.get(farbwert(person, farbwahl)) ?? null;
  }

  function altersgruppe(person, jahr) {
    const geburtsjahr = Number(person.geburt.slice(0, 4));
    const alter = jahr - geburtsjahr;
    if (!geburtsjahr || alter < 0) return 5;
    return [5, 17, 39, 59, Infinity].findIndex(grenze => alter <= grenze);
  }

  function zeigt(liste, text) {
    liste.replaceChildren(element('li', text));
  }

  dash.draw('zeitmaschine', {
    mount(el) {
      el.innerHTML = `
        <header class="zm-kopf">
          <div class="zm-jahreskopf">
            <h2>Ein Jahr in Horneburg</h2>
            <output class="zm-jahr" for="zm-regler zm-eingabe" data-z="jahr"></output>
          </div>
          <div class="zm-zeitwahl">
            <div class="zm-transport">
              <button type="button" data-z="zurueck" aria-label="Ein Jahr zurück">−1</button>
              <button type="button" data-z="abspielen">Abspielen</button>
              <button type="button" data-z="weiter" aria-label="Ein Jahr weiter">+1</button>
              <label>Jahr <input id="zm-eingabe" data-z="eingabe" type="number" step="1"></label>
            </div>
            <input id="zm-regler" data-z="regler" type="range" aria-label="Jahr auswählen">
            <div class="zm-grenzen"><span data-z="von"></span><span data-z="bis"></span></div>
          </div>
        </header>
        <p data-z="status" class="zm-status" role="status"></p>
        <div class="zm-spalten" data-z="spalten" hidden>
          <section aria-labelledby="zm-personentitel">
            <h3 id="zm-personentitel">Menschen nach Alter</h3>
            <button type="button" class="zm-sprung" data-z="zur-liste">Zur Namensliste</button>
            <button type="button" class="zm-sprung" data-z="zur-chronik">Zur Jahreschronik</button>
            <p class="zm-leise">Jeder Punkt öffnet eine Personenkarte. Die Quellen belegen keinen durchgehenden Wohnsitz in Horneburg.</p>
            <div class="zm-filter">
              <fieldset><legend>Sichtbare Belegarten</legend><div data-z="filter"></div></fieldset>
              <label>Punktfarbe <select data-z="farbe">
                <option value="beleg">Belegart</option><option value="beruf">Berufsfeld</option><option value="name">Familienname</option>
              </select></label>
            </div>
            <ul class="zm-farblegende" data-z="farblegende" aria-label="Punktfarben" hidden></ul>
            <p class="zm-leise" data-z="anzahl" aria-live="polite"></p>
            <div class="zm-gruppen" data-z="punkte" role="group" aria-label="Personen nach Altersgruppen"></div>
            <p class="zm-leise">Alter im Kalenderjahr nach Geburtsjahr. Ist nur die Taufe bekannt, bleibt das Alter offen.</p>
            <aside class="zm-personenkarte" data-z="belege" aria-label="Person und Quellen" hidden>
              <div class="zm-kartenkopf">
                <span data-z="personenmerkfeld"></span><strong data-z="personentitel"></strong>
                <button type="button" data-z="mehr" aria-expanded="false" aria-label="Quellenansicht vergrößern">⤢</button>
                <button type="button" data-z="schliessen" aria-label="Personendaten schließen">×</button>
              </div>
              <a data-z="personenseite">Personenseite öffnen</a>
              <div class="zm-belegliste n-inhalt" data-z="belegliste" aria-live="polite" tabindex="0"></div>
            </aside>
            <label class="zm-suche">Personen filtern <input type="search" data-z="suche" placeholder="Name oder OFB-ID"></label>
            <ul class="zm-kurzliste" data-z="personen" aria-label="Personenliste"></ul>
          </section>
          <section aria-labelledby="zm-chroniktitel">
            <h3 id="zm-chroniktitel" tabindex="-1">Jahreschronik</h3>
            <p class="zm-leise" data-z="summen"></p>
            <ol class="zm-chronik" data-z="ereignisse"></ol>
            <details class="zm-details" open><summary>Zeitungen</summary><ul data-z="zeitungen"></ul></details>
            <details class="zm-details"><summary>Kirchenbücher und Register des Jahres</summary><ul data-z="buecher"></ul></details>
          </section>
        </div>
        <details class="zm-details zm-forschung" data-z="forschung" hidden>
          <summary>Forschungshinweise</summary>
          <div data-z="forschungsliste"></div>
        </details>`;
      const feld = name => finde(el, name);
      const zustand = {
        feld, karte: personenbelege(feld), cache: new Map(), personenelemente: new Map(),
        ausgewaehlt: new Set(), belegfilter: new Set(['direkt', 'spanne']), jahr: null
      };
      for (const [art, text] of Object.entries(belegarten)) {
        const label = element('label', '');
        const eingabe = element('input', '');
        eingabe.type = 'checkbox';
        eingabe.checked = zustand.belegfilter.has(art);
        eingabe.onchange = () => {
          if (eingabe.checked) zustand.belegfilter.add(art);
          else zustand.belegfilter.delete(art);
          zeichnePersonen(zustand);
        };
        const punkt = element('span', '');
        punkt.className = 'zm-punkt zm-legende';
        punkt.dataset.art = art;
        punkt.style.setProperty('--zm-ton', belegeFarben[art]);
        label.append(eingabe, punkt, text);
        feld('filter').append(label);
      }
      feld('farbe').onchange = () => zeichnePersonen(zustand);
      feld('zur-liste').onclick = () => feld('suche').focus();
      feld('zur-chronik').onclick = () => {
        const titel = el.querySelector('#zm-chroniktitel');
        titel.focus({preventScroll: true});
        titel.scrollIntoView({block: 'start'});
      };
      feld('suche').oninput = () => zeichnePersonenliste(zustand);
      feld('zurueck').onclick = () => { pause(zustand); wechsle(zustand, zustand.jahr - 1); };
      feld('weiter').onclick = () => { pause(zustand); wechsle(zustand, zustand.jahr + 1); };
      feld('eingabe').onfocus = () => pause(zustand);
      feld('eingabe').onkeydown = event => {
        if (event.key === 'Enter') feld('eingabe').blur();
      };
      feld('regler').oninput = () => { pause(zustand); wechsle(zustand, Number(feld('regler').value)); };
      feld('eingabe').onchange = () => {
        pause(zustand);
        wechsle(zustand, feld('eingabe').valueAsNumber);
      };
      feld('abspielen').onclick = () => {
        if (zustand.takt) { pause(zustand); return; }
        if (zustand.jahr === zustand.bis) wechsle(zustand, zustand.von);
        feld('abspielen').textContent = 'Pause';
        zustand.takt = window.setInterval(() => {
          if (zustand.daten?.jahr !== zustand.jahr) return;
          wechsle(zustand, zustand.jahr + 1);
          if (zustand.jahr === zustand.bis) pause(zustand);
        }, 1700);
      };
      feld('schliessen').addEventListener('click', () => {
        zustand.ausgewaehlt.clear();
        zustand.ereignis = null;
        markiere(zustand);
        zustand.ausloeser?.focus();
      });
      window.addEventListener('zeitmaschine:verlassen', () => {
        pause(zustand);
        zustand.anfrage?.abort();
        zustand.karte.schliessen();
        zustand.jahr = null;
      });
      return zustand;
    },
    update(_el, zustand) {
      const index = dash.data('zeitmaschine');
      if (index.status !== 'ok') {
        zustand.feld('status').textContent = index.status === 'error'
          ? 'Die Jahresübersicht konnte nicht geladen werden.' : 'Jahresübersicht wird geladen …';
        for (const name of ['regler', 'eingabe', 'zurueck', 'weiter', 'abspielen']) zustand.feld(name).disabled = true;
        return;
      }
      zustand.von = index.data.von;
      zustand.bis = index.data.bis;
      for (const name of ['regler', 'eingabe']) {
        Object.assign(zustand.feld(name), {min: zustand.von, max: zustand.bis, disabled: false});
      }
      zustand.feld('von').textContent = zustand.von;
      zustand.feld('bis').textContent = zustand.bis;
      const jahr = location.hash.match(/^#Horneburg\/zeitmaschine\/(\d{4})$/)?.[1];
      const ziel = Number(jahr || standardjahr);
      if (zustand.jahr !== ziel) {
        pause(zustand);
        wechsle(zustand, ziel);
      }
      zeichneBuecher(zustand);
    }
  });

  function pause(zustand) {
    window.clearInterval(zustand.takt);
    zustand.takt = null;
    zustand.feld('abspielen').textContent = 'Abspielen';
  }

  function wechsle(zustand, wert) {
    const {feld, von, bis} = zustand;
    const jahr = Number.isFinite(wert) ? Math.min(bis, Math.max(von, Math.trunc(wert))) : zustand.jahr;
    feld('eingabe').value = jahr;
    feld('regler').value = jahr;
    feld('jahr').value = jahr;
    feld('zurueck').disabled = jahr === von;
    feld('weiter').disabled = jahr === bis;
    feld('abspielen').disabled = von === bis;
    const hash = '#Horneburg/zeitmaschine/' + jahr;
    if (location.hash !== hash) history.replaceState(history.state, '', hash);
    if (jahr === zustand.jahr) return;
    zustand.jahr = jahr;
    ladeJahr(zustand);
  }

  async function ladeJahr(zustand) {
    const {feld, jahr, cache} = zustand;
    zustand.anfrage?.abort();
    zustand.anfrage = new AbortController();
    const {signal} = zustand.anfrage;
    feld('spalten').setAttribute('aria-busy', 'true');
    feld('forschung').hidden = true;
    feld('status').textContent = 'Daten für ' + jahr + ' werden geladen …';
    feld('status').hidden = false;
    try {
      let daten = cache.get(jahr);
      if (!daten) {
        const version = encodeURIComponent(document.documentElement.dataset.version || '');
        const antwort = await fetch('daten/zeitmaschine/' + jahr + '.json?v=' + version, {signal});
        if (!antwort.ok) throw new Error('Jahr fehlt');
        daten = await antwort.json();
        if (daten.jahr !== jahr) throw new Error('Falsches Jahr');
        cache.set(jahr, daten);
      }
      if (signal.aborted) return;
      zustand.daten = daten;
      zustand.personen = new Map(daten.personen.map(person => [person.id, person]));
      zustand.ausgewaehlt.clear();
      zustand.ereignis = null;
      zustand.karte.schliessen();
      feld('spalten').hidden = false;
      feld('spalten').removeAttribute('aria-busy');
      feld('forschung').hidden = false;
      zeichnePersonen(zustand);
      zeichneChronik(zustand);
      zeichneBuecher(zustand);
      zeichneForschung(zustand);
      feld('status').hidden = true;
    } catch (fehler) {
      if (signal.aborted) return;
      pause(zustand);
      feld('spalten').hidden = true;
      feld('forschung').hidden = true;
      feld('status').textContent = 'Die Daten für ' + jahr + ' konnten nicht geladen werden. ';
      const erneut = element('button', 'Erneut versuchen');
      erneut.type = 'button';
      erneut.onclick = () => ladeJahr(zustand);
      feld('status').append(erneut);
    }
  }

  function personenbeschreibung(person) {
    const spanne = person.art === 'spanne' && person.von && person.bis
      ? ' (' + person.von + '–' + person.bis + ')' : '';
    return belegarten[person.art] + spanne;
  }

  function zeichnePersonen(zustand) {
    if (!zustand.daten) return;
    const {feld, daten, belegfilter} = zustand;
    const sichtbar = daten.personen.filter(person => belegfilter.has(person.art));
    const farbwahl = feld('farbe').value;
    const farbwerte = new Map();
    const legende = feld('farblegende');
    legende.hidden = farbwahl === 'beleg';
    if (!legende.hidden) {
      const anzahl = d3.rollups(sichtbar, treffer => treffer.length, person => farbwert(person, farbwahl))
        .filter(([wert]) => wert)
        .sort(([a, x], [b, y]) => y - x || sortierung.compare(a, b));
      const toene = [156, 222, 28, 295, 350, 190];
      anzahl.slice(0, toene.length).forEach(([wert], index) => farbwerte.set(wert, toene[index]));
      legende.replaceChildren(...[...farbwerte, ['Übrige oder unbekannt', null]].map(([wert, ton]) => {
        const zeile = element('li', '');
        const zeichen = element('span', '');
        zeichen.className = 'zm-punkt zm-legende';
        zeichen.dataset.art = 'direkt';
        if (ton !== null) zeichen.style.setProperty('--zm-ton', ton);
        else zeichen.classList.add('zm-rest');
        zeile.append(zeichen, wert);
        return zeile;
      }));
    }
    const reduziert = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const vorher = new Map();
    if (!reduziert) {
      for (const [id, punkt] of zustand.personenelemente) vorher.set(id, punkt.getBoundingClientRect());
    }
    const gruppen = altersgruppen.map(() => []);
    sichtbar.sort((a, b) => sortierung.compare(a.id, b.id));
    for (const person of sichtbar) gruppen[altersgruppe(person, daten.jahr)].push(person);
    const alt = zustand.personenelemente;
    const neu = new Map();
    const blocks = d3.select(feld('punkte')).selectAll('.zm-altersgruppe').data(gruppen)
      .join(enter => {
        const block = enter.append('div').attr('class', 'zm-altersgruppe');
        block.append('div').attr('class', 'zm-alter');
        block.append('div').attr('class', 'zm-punktraster');
        return block;
      });
    blocks.each(function (personen, i) {
      const titel = this.querySelector('.zm-alter');
      titel.textContent = altersgruppen[i] + ' · ' + personen.length;
      const raster = this.querySelector('.zm-punktraster');
      const punkte = personen.map(person => {
        const punkt = alt.get(person.id) || element('button', '');
        punkt.type = 'button';
        punkt.className = 'zm-punkt';
        punkt.dataset.art = person.art;
        punkt.dataset.pid = person.id;
        const farbtext = farbwahl === 'beruf' ? (person.berufe.join(', ') || 'Berufsfeld unbekannt')
          : farbwahl === 'name' ? (person.nachname || 'Familienname unbekannt') : '';
        punkt.title = [person.name, personenbeschreibung(person), farbtext].filter(Boolean).join(' · ');
        punkt.setAttribute('aria-label', punkt.title);
        const ton = punktfarbe(person, farbwahl, farbwerte);
        punkt.classList.toggle('zm-rest', ton === null);
        punkt.style.setProperty('--zm-ton', ton ?? '');
        punkt.onclick = () => personWaehlen(zustand, person.id, punkt);
        neu.set(person.id, punkt);
        return punkt;
      });
      for (const punkt of [...raster.children]) {
        if (!punkte.includes(punkt)) punkt.remove();
      }
      punkte.forEach((punkt, index) => {
        if (raster.children[index] !== punkt) raster.insertBefore(punkt, raster.children[index] || null);
      });
    });
    zustand.personenelemente = neu;
    if (!reduziert) {
      // Ausscheidende Punkte kurz ausblenden, ohne das Raster zu verschieben.
      const rahmen = feld('punkte').getBoundingClientRect();
      for (const [id, punkt] of alt) {
        if (neu.has(id)) continue;
        const start = vorher.get(id);
        const kopie = element('span', '');
        kopie.className = punkt.className;
        kopie.dataset.art = punkt.dataset.art;
        kopie.style.cssText = punkt.style.cssText;
        Object.assign(kopie.style, {position: 'absolute', pointerEvents: 'none',
          left: (start.left - rahmen.left) + 'px', top: (start.top - rahmen.top) + 'px'});
        feld('punkte').append(kopie);
        kopie.animate([{opacity: 1}, {opacity: 0}], {duration: 160}).onfinish = () => kopie.remove();
      }
      for (const [id, punkt] of neu) {
        const start = vorher.get(id);
        const ziel = punkt.getBoundingClientRect();
        if (!start) punkt.animate([{opacity: 0.25}, {opacity: 1}], {duration: 210});
        else if (start.x !== ziel.x || start.y !== ziel.y) {
          punkt.animate([{transform: 'translate(' + (start.x - ziel.x) + 'px, ' + (start.y - ziel.y) + 'px)'}, {transform: 'none'}],
            {duration: 240, easing: 'ease-out'});
        }
      }
    }
    feld('anzahl').textContent = daten.personen.length
      ? sichtbar.length.toLocaleString('de') + ' von ' + daten.personen.length.toLocaleString('de') + ' Personen sichtbar'
      : 'Für dieses Jahr liegen keine Personenbelege vor.';
    zustand.sichtbar = sichtbar;
    zeichnePersonenliste(zustand);
    markiere(zustand);
  }

  function zeichnePersonenliste(zustand) {
    const {feld} = zustand;
    const suche = normalisieren(feld('suche').value.trim());
    const liste = feld('personen');
    const personen = (zustand.sichtbar || []).filter(person =>
      normalisieren(person.name + ' ' + person.nachname + ' ' + person.id).includes(suche));
    personen.sort((a, b) => sortierung.compare(a.nachname, b.nachname) || sortierung.compare(a.name, b.name));
    if (!personen.length) { zeigt(liste, 'Keine passenden Personen.'); return; }
    liste.replaceChildren(...personen.map(person => {
      const zeile = element('li', '');
      const knopf = element('button', person.name);
      knopf.type = 'button';
      knopf.dataset.pid = person.id;
      knopf.setAttribute('aria-pressed', String(zustand.ausgewaehlt.has(person.id)));
      knopf.onclick = () => personWaehlen(zustand, person.id, knopf);
      const zusatz = [person.geburt.slice(0, 4), personenbeschreibung(person)].filter(Boolean).join(' · ');
      zeile.append(knopf, element('small', zusatz));
      return zeile;
    }));
  }

  function personWaehlen(zustand, id, ausloeser) {
    const person = zustand.personen.get(id);
    if (!person) return;
    pause(zustand);
    zustand.ausloeser = ausloeser;
    zustand.ausgewaehlt = new Set([id]);
    if (!ausloeser.closest('.zm-beteiligte')) zustand.ereignis = null;
    zustand.karte.zeigen(id, person.name, person.geburt);
    markiere(zustand);
    const chronik = zustand.feld('ereignisse');
    const eintrag = chronik.querySelector('.zm-markiert');
    if (eintrag && !chronik.contains(ausloeser)) {
      chronik.scrollTop += eintrag.getBoundingClientRect().top - chronik.getBoundingClientRect().top;
    }
    zustand.feld('belege').scrollIntoView({block: 'nearest'});
  }

  function markiere(zustand) {
    const {feld, ausgewaehlt} = zustand;
    for (const knopf of [...zustand.personenelemente.values(), ...feld('personen').querySelectorAll('[data-pid]')]) {
      knopf.setAttribute('aria-pressed', String(ausgewaehlt.has(knopf.dataset.pid)));
    }
    for (const zeile of feld('ereignisse').querySelectorAll('[data-ereignis]')) {
      const relevant = zeile.dataset.ereignis === zustand.ereignis ||
        zeile.dataset.personen.split(' ').some(id => ausgewaehlt.has(id));
      zeile.classList.toggle('zm-markiert', relevant);
      const istEreignis = zeile.dataset.ereignis === zustand.ereignis;
      zeile.querySelector('button').setAttribute('aria-pressed', String(istEreignis));
      const beteiligte = zeile.querySelector('.zm-beteiligte');
      if (beteiligte) beteiligte.hidden = !istEreignis && !relevant;
    }
  }

  function zeichneChronik(zustand) {
    const {daten, feld} = zustand;
    const liste = feld('ereignisse');
    const ereignisse = [...daten.ereignisse].sort((a, b) => sortierung.compare(a.datum, b.datum) || sortierung.compare(a.id, b.id));
    const gruppen = [['Taufen', ['Taufe']], ['Heiraten', ['Heirat', 'Aufgebot']],
      ['Sterbefälle', ['Tod', 'Begräbnis']]];
    feld('summen').replaceChildren();
    for (const [titel, arten] of gruppen) {
      const zahl = ereignisse.filter(e => arten.includes(e.art)).length;
      const feldwert = element('span', '');
      const zusatz = arten[1] && ereignisse.some(e => e.art === arten[1])
        ? (arten[1] === 'Aufgebot' ? ' inkl. Aufgebote' : ' inkl. Begräbnisse') : '';
      feldwert.append(element('b', zahl || '–'), ' ' + titel + zusatz);
      if (!zahl) feldwert.append(element('small', ' · nichts erfasst'));
      feld('summen').append(feldwert);
    }
    const zeilen = ereignisse.map(ereignis => {
      const zeile = element('li', '');
      zeile.dataset.ereignis = ereignis.id;
      zeile.dataset.personen = ereignis.personen.map(person => person.id).join(' ');
      const zeit = element('time', datum(ereignis.datum));
      zeit.dateTime = ereignis.datum;
      const knopf = element('button', [ereignis.art, ereignis.name].filter(Boolean).join(' · '));
      knopf.type = 'button';
      knopf.setAttribute('aria-pressed', 'false');
      knopf.onclick = () => {
        pause(zustand);
        const abwahl = zustand.ereignis === ereignis.id;
        zustand.ereignis = abwahl ? null : ereignis.id;
        zustand.ausgewaehlt = new Set(abwahl ? [] : ereignis.personen.map(person => person.id));
        zustand.karte.schliessen();
        markiere(zustand);
      };
      zeile.append(zeit, knopf);
      const band = ereignis.band && 'LAV NRW OWL, P 9/13 Nr. ' + ereignis.band;
      const quelle = [ereignis.ort, band, ereignis.id].filter(Boolean).join(' · ');
      zeile.append(link(quelle, ereignis.link));
      const beteiligte = element('div', '');
      beteiligte.className = 'zm-beteiligte';
      for (const beteiligter of ereignis.personen) {
        const person = zustand.personen.get(beteiligter.id);
        const name = person?.name || beteiligter.id;
        const rolle = beteiligter.rolle;
        const label = [name, rolle].filter(Boolean).join(' · ');
        const auswahl = element(person ? 'button' : 'a', label);
        if (person) {
          auswahl.type = 'button';
          auswahl.onclick = () => personWaehlen(zustand, person.id, auswahl);
        } else {
          auswahl.href = ofbPersonen.adresse(beteiligter.id);
        }
        beteiligte.append(auswahl);
      }
      beteiligte.hidden = true;
      zeile.append(beteiligte);
      if (ereignis.ursache) zeile.append(element('small', 'Todesursache · ' + ereignis.ursache));
      if (ereignis.paten.length) {
        const rolle = ereignis.art === 'Taufe' ? 'Paten' : 'Zeugen';
        zeile.append(element('small', rolle + ' · ' + ereignis.paten.join(', ')));
      }
      for (const beruf of ereignis.berufe) {
        zeile.append(element('small', [beruf.rolle, beruf.text, beruf.feld].filter(Boolean).join(' · ')));
      }
      return zeile;
    });
    if (zeilen.length) liste.replaceChildren(...zeilen);
    else zeigt(liste, 'Für dieses Jahr sind keine Ereignisse erfasst.');
    liste.scrollTop = 0;
    if (ereignisse.some(ereignis => ereignis.band || /https:\/\/(dfg-viewer\.de|www\.archive\.nrw\.de)\//.test(ereignis.link))) {
      const lizenz = element('li', 'Digitalisate des Landesarchivs NRW, Abt. Ostwestfalen-Lippe · CC BY-SA 4.0');
      lizenz.className = 'zm-leise';
      liste.append(lizenz);
    }
    const zeitungen = feld('zeitungen');
    if (!daten.zeitungen.length) { zeigt(zeitungen, 'Keine Zeitungsfunde für dieses Jahr erfasst.'); return; }
    zeitungen.replaceChildren(...[...daten.zeitungen].sort((a, b) => sortierung.compare(a.datum, b.datum)).map(fund => {
      const zeile = element('li', '');
      zeile.append(link(fund.titel, fund.link), element('small', [datum(fund.datum), fund.seite && 'Seite ' + fund.seite].filter(Boolean).join(' · ')));
      return zeile;
    }));
    zeitungen.append(element('li', 'Powered by Deutsche Digitale Bibliothek · Rechtehinweise bei der jeweiligen Ausgabe.'));
  }

  function zeichneBuecher(zustand) {
    const {feld, daten} = zustand;
    if (!daten || daten.jahr !== zustand.jahr) return;
    const quelle = dash.data('quellen_zeit');
    const liste = feld('buecher');
    if (quelle.status !== 'ok') {
      zeigt(liste, quelle.status === 'error' ? 'Quellenübersicht konnte nicht geladen werden.' : 'Quellenübersicht wird geladen …');
      return;
    }
    const imJahr = eintrag => {
      const spannen = (eintrag.Spannen || '').split(',').filter(Boolean).map(spanne => spanne.split('-').map(Number));
      return spannen.length
        ? spannen.some(([von, bis = von]) => von <= daten.jahr && daten.jahr <= bis)
        : eintrag.Von && Number(eintrag.Von) <= daten.jahr && daten.jahr <= Number(eintrag.Bis || eintrag.Von);
    };
    const signaturen = new Set(daten.ereignisse.map(e => e.id.match(/^[A-Z]+_(.+)-\d+-\d+$/)?.[1]).filter(Boolean));
    const buecher = quelle.data.filter(eintrag => eintrag.Ort === 'Horneburg' &&
      ['Kirchenbücher', 'Standesamt'].includes(eintrag.Kategorie) &&
      (imJahr(eintrag) || signaturen.has(eintrag.Signatur)));
    if (!buecher.length) { zeigt(liste, 'Keine erfasste Quellenabdeckung für dieses Jahr.'); return; }
    liste.replaceChildren(...buecher.map(buch => {
      const zeile = element('li', '');
      zeile.append(link([buch.Signatur, buch.Art, buch.Stand].filter(Boolean).join(' · '), buch.Link));
      if (!imJahr(buch)) zeile.append(element('small', 'Eintrag im Jahr außerhalb der angegebenen Laufzeit'));
      return zeile;
    }));
  }

  function zeichneForschung({feld, daten, personen}) {
    const liste = feld('forschungsliste');
    const beschriftungen = {
      kinder: 'Täuflinge ohne zugeordnete Heirat und ohne Sterbeeintrag',
      tote: 'Verstorbene ohne zugeordnete Taufe',
      brautleute: 'Brautleute ohne zugeordnete Elternfamilie'
    };
    liste.replaceChildren(element('p', 'Die Hinweise beziehen sich auf die bisher erfassten und zugeordneten Quellen.'));
    for (const [gruppe, beschriftung] of Object.entries(beschriftungen)) {
      const ids = daten.forschung[gruppe];
      const details = element('details', '');
      details.append(element('summary', beschriftung + ' · ' + ids.length.toLocaleString('de')));
      const treffer = element('ul', '');
      for (const id of ids) {
        const zeile = element('li', '');
        const a = element('a', personen.get(id)?.name || id);
        a.href = ofbPersonen.adresse(id);
        zeile.append(a);
        treffer.append(zeile);
      }
      if (!ids.length) zeigt(treffer, 'Keine Treffer.');
      details.append(treffer);
      liste.append(details);
    }
    liste.append(element('p', 'Offene Verknüpfungsvorschläge · ' + daten.forschung.offen.toLocaleString('de')));
  }
})();
