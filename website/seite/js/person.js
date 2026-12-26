(() => {
  const {adresse, art, datumText, element, festeId, laden, link, ort, zeichnen, zuordnungstexte} = ofbPersonen;
  const feld = id => document.getElementById('person-' + id);
  let id = new URLSearchParams(location.search).get('id');
  const kreis = ofbPersonen.kreis();
  const erweitert = ofbPersonen.netz() === 'HorneburgPlus';
  const netzOrt = erweitert ? 'Horneburg' : kreis ? 'Kreis' : ort(id);
  const basis = './' + (!kreis && netzOrt === 'Horneburg' ? '?netz=ort' : '') + '#' + netzOrt + '/netz';
  const netz = document.querySelector('.person-pfad a');
  netz.href = basis;
  netz.textContent = erweitert ? '← Horneburg mit Nachbarorten' : kreis ? '← Kreisnetz' : '← Familiennetz ' + ort(id);

  function lebensdaten([geburt, taufe, tod]) {
    return [geburt ? 'Geboren ' + datumText(geburt) : taufe ? 'Getauft ' + datumText(taufe) : '',
      tod ? 'Gestorben ' + datumText(tod) : ''].filter(Boolean).join(' · ');
  }

  function zeitstrahl(person, tod) {
    const [geburt] = person.daten;
    const ereignisse = [];
    if (geburt) {
      const belege = person.eigene.filter(id => person.quellen[id].geburt === geburt);
      ereignisse.push({titel: 'Geburt', datum: geburt, belege});
    }
    for (const id of person.eigene) {
      const q = person.quellen[id];
      ereignisse.push({titel: art(q), datum: q.datum, belege: [id], quelle: q});
      if (q.beisetzung && q.art === 'Tod') {
        ereignisse.push({titel: 'Begräbnis', datum: q.beisetzung, belege: [id]});
      }
    }
    // Ein Tod ohne Eintrags-ID kann im OFB hinterlegt sein.
    if (tod && !ereignisse.some(e => e.titel === 'Tod')) {
      ereignisse.push({titel: 'Tod', datum: tod, belege: []});
    }
    if (!ereignisse.length) {
      const leer = element('p', 'Keine eigenen Ereignisse erfasst.');
      feld('zeitstrahl').replaceWith(leer);
      return;
    }
    ereignisse.sort((a, b) => (a.datum || '\uffff').localeCompare(b.datum || '\uffff'));
    for (const eintrag of ereignisse) {
      const {titel, datum, belege, quelle} = eintrag;
      const zeile = element('li', '');
      const jahr = element('span', datum.match(/^\d{4}/)?.[0] || '–');
      jahr.className = 'person-jahr';
      jahr.setAttribute('aria-hidden', 'true');
      const inhalt = element('div', '');
      inhalt.append(element('strong', titel), element('p', [
        datumText(datum) || 'Datum nicht erfasst', quelle?.sterbeort || quelle?.ort
      ].filter(Boolean).join(' · ')));
      for (const [label, wert] of [
        ['Wohnort', quelle?.wohnsitz], ['Stand oder Beruf', quelle?.stand],
        ['Stand, Beruf oder Ort laut Eintrag', quelle?.stand_ort], ['Todesursache', quelle?.todesursache]
      ]) {
        if (wert) inhalt.append(element('p', label + ' · ' + wert));
      }
      if (belege.length) {
        const links = element('p', '');
        links.className = 'person-originale';
        links.append(...belege.map(id => link(id, person.quellen[id])));
        inhalt.append(links);
      }
      zeile.append(jahr, inhalt);
      feld('zeitstrahl').append(zeile);
    }
  }

  function familie(angehoerige) {
    if (!angehoerige.length) {
      feld('familienliste').append(element('p', 'Keine Familienmitglieder verknüpft.'));
      return;
    }
    for (const [titel, rollen] of [
      ['Eltern', ['Vater', 'Mutter']], ['Partnerschaften und Elternschaft', ['Ehepartner', 'Weiterer Elternteil', 'Partner im OFB']],
      ['Kinder', ['Kind']], ['Geschwister', ['Geschwister']]
    ]) {
      const gruppe = angehoerige.filter(person => rollen.includes(person.rolle));
      if (!gruppe.length) continue;
      const liste = element('ul', '');
      for (const person of gruppe) {
        const zeile = element('li', '');
        const a = element('a', person.name);
        a.href = adresse(person.id);
        zeile.append(a);
        const zusatz = [rollen.length > 1 ? person.rolle : '', lebensdaten(person.daten)].filter(Boolean);
        if (zusatz.length) zeile.append(element('small', zusatz.join(' · ')));
        liste.append(zeile);
      }
      feld('familienliste').append(element('h3', titel), liste);
    }
  }

  function anzeigen(person) {
    const [geburt = '', taufe = '', ofbTod = ''] = person.daten;
    const sterbedaten = [...new Set(person.eigene.map(id => person.quellen[id])
      .filter(q => q.art === 'Tod' && q.datum).map(q => q.datum))];
    const tod = sterbedaten.length > 1 ? '' : sterbedaten[0] || ofbTod;
    const daten = lebensdaten([geburt, taufe, tod]);
    document.title = person.name + (kreis ? ' · Kreis Recklinghausen' : ' · Ortsfamilienbuch ' + ort(id));
    feld('name').textContent = person.name;
    if (person.weitereNamen?.length) {
      feld('weitere-namen').textContent = 'Auch bekannt als ' + person.weitereNamen.join(', ');
      feld('weitere-namen').hidden = false;
    }
    feld('kennung').textContent = id + (person.auswaertig ? ' · Auswärtiger Eintrag' : '');
    feld('kennung').hidden = false;
    feld('lebensdaten').textContent = daten;
    feld('lebensdaten').hidden = !daten;
    const netzadresse = basis + '/' + id;
    feld('im-netz').href = netzadresse;
    for (const richtung of ['vorfahren', 'nachfahren']) {
      feld(richtung).href = netzadresse + '/' + richtung;
    }
    const zumOrt = kreis && !erweitert;
    const wechsel = element('a', zumOrt ? 'Ortsnetz ' + ort(id) : 'Kreisnetz');
    wechsel.href = './' + (zumOrt && ort(id) === 'Horneburg' ? '?netz=ort' : '') +
      '#' + (zumOrt ? ort(id) : 'Kreis') + '/netz/' + id;
    feld('netzlinks').append(wechsel);
    feld('netzlinks').hidden = false;
    if (kreis && person.orte) ofbMerkliste.ortsIds({[id]: person.orte});
    feld('merken').prepend(ofbMerkliste.kaestchen(id, person.name));
    feld('merken').hidden = false;
    zeitstrahl(person, tod);
    familie(person.familie);
    if (person.texte.length) {
      feld('zuordnungstexte').append(...zuordnungstexte(person.texte, person.quellen));
      feld('zuordnung').hidden = false;
      feld('zuordnungslink').hidden = false;
    }
    if (sterbedaten.length > 1) {
      feld('quellenliste').append(element('p', 'Die Quellen nennen unterschiedliche Sterbedaten.'));
    }
    zeichnen(feld('quellenliste'), person);
    feld('inhalt').hidden = false;
    const abschnitt = document.getElementById(location.hash.slice(1));
    if (abschnitt) abschnitt.scrollIntoView();
  }

  const status = feld('status');
  async function starten() {
    status.hidden = false;
    status.textContent = 'Personendaten werden geladen …';
    let person;
    try {
      const neu = await festeId(id);
      if (neu !== id) {
        id = neu;
        history.replaceState(null, '', adresse(id) + location.hash);
      }
      person = await laden(id);
    } catch {
      const erneut = element('button', 'Erneut versuchen');
      erneut.type = 'button';
      erneut.onclick = starten;
      status.textContent = 'Personendaten konnten nicht geladen werden. ';
      status.append(erneut);
      return;
    }
    if (!person) {
      feld('name').textContent = 'Person nicht gefunden';
      status.textContent = 'Diese Adresse verweist auf keine Person im Ortsfamilienbuch ' + ort(id) + '.';
      return;
    }
    anzeigen(person);
    status.hidden = true;
  }
  starten();
})();
