// Personendaten und Quelldarstellung für Karten und eigenständige Seiten.
const ofbPersonen = (() => {
  const datumText = d => d.replace(/^(\d{4})-(\d{2})-(\d{2})/, '$3.$2.$1').replace(/^(\d{4})-(\d{2})/, '$2.$1');
  const netz = () => window.ofbNetzOrt?.(window.ofbOrt()) ||
    ({kreis: 'Kreis', horneburgplus: 'HorneburgPlus'}[new URLSearchParams(location.search).get('netz')]);
  const kreis = () => ['Kreis', 'HorneburgPlus'].includes(netz());
  const adresse = id => 'person.html?id=' + encodeURIComponent(id) + (kreis() ? '&netz=' + netz().toLowerCase() : '');
  const art = q => q.proklamation ? 'Aufgebot' : q.art;
  // Horneburg: I00123, A00001. Datteln: DAT00123. Ahsen: AHS00123. Oer: OER00123. Statt der ID geht auch die Taufe (AHS_KB009-031-03)
  // oder die Heirat mit Rolle (AHS_KB013-032-05:B).
  const eintrag = id => /^(?:AHS|OER|DAT)_(?:KB|ZR|LA)[\d_]+-\d+-\d+(?::[BF])?$/.test(id || '');
  const ort = id => /^AHS/.test(id || '') ? 'Ahsen' : /^OER/.test(id || '') ? 'Oer' : /^DAT/.test(id || '') ? 'Datteln' : 'Horneburg';
  const versioniert = pfad => pfad + '?v=' + encodeURIComponent(document.documentElement.dataset.version || '');
  let kreisdaten;
  function kreiskarten() {
    return kreisdaten ??= fetch(versioniert('daten/kreis_personen.json')).then(antwort => {
      if (!antwort.ok) throw new Error('Kreisdaten fehlen');
      return antwort.json();
    }).catch(fehler => { kreisdaten = null; throw fehler; });
  }
  async function festeId(id) {
    if (kreis() && gueltig(id)) return (await kreiskarten()).alias[id] || id;
    if (!eintrag(id)) return id;
    const antwort = await fetch(versioniert('daten/' + ort(id).toLowerCase() + '_eintraege.json'));
    if (!antwort.ok) throw new Error('Personenverzeichnis fehlt');
    return (await antwort.json())[id] || id;
  }
  function gueltig(id) {
    return /^(?:I|A|AHS|OER|DAT)\d{5,}$/.test(id || '');
  }
  async function laden(id, signal) {
    if (!gueltig(id)) return null;
    if (kreis()) {
      const kreisDaten = await kreiskarten();
      const p = kreisDaten.personen[kreisDaten.alias[id] || id];
      if (p) return p;
    }
    const antwort = await fetch(versioniert('daten/personen/' + id.slice(0, -2) + '.json'), {signal});
    if (antwort.status === 404) return null;
    if (!antwort.ok) throw new Error('Personendaten fehlen');
    const paket = await antwort.json();
    return paket[id] || null;
  }

  function element(tag, text) {
    const el = document.createElement(tag);
    el.textContent = text;
    return el;
  }
  function verweis(id, url, titel) {
    if (!/^https:\/\/(data\.matricula-online\.eu|dfg-viewer\.de|www\.archive\.nrw\.de|catalog\.archives\.gov|www\.wikitree\.com|www\.deutsche-digitale-bibliothek\.de)\//.test(url)) return element('span', id);
    const a = element('a', id + ' ↗');
    a.href = url;
    a.target = '_blank';
    a.rel = 'noopener noreferrer';
    a.title = titel;
    return a;
  }
  function link(id, q) {
    return verweis(id, q.link, q.art + ' · ' + q.ort + ' · Original öffnen');
  }
  function zuordnungstexte(texte, quellen) {
    return texte.map(text => {
      const p = element('p', '');
      for (const teil of text.split(/(\([^()]+\))/g)) {
        const id = teil.slice(1, -1);
        p.append(teil.startsWith('(') && Object.hasOwn(quellen, id) ? link(id, quellen[id]) : teil);
      }
      return p;
    });
  }
  function zeichnen(inhalt, {eigene, weitere, texte, quellen, orte, akten = [], wikitree = [], zeitungen = []}, kompakt = false) {
    const ueberschrift = kompakt ? "h4" : "h3";
    const nachDatum = (a, b) => quellen[a].datum.localeCompare(quellen[b].datum);
    function liste(ziel, ids) {
      for (const id of ids.sort(nachDatum)) {
        const q = quellen[id];
        const zeile = element('div', '');
        zeile.className = 'n-quelle';
        zeile.append(element('strong', [art(q), datumText(q.datum)].filter(Boolean).join(' · ')));
        if (weitere[id]) zeile.append(element('span', weitere[id]));
        zeile.append(element('span', q.ort + (q.band ? ' · LAV NRW OWL, P 9/13 Nr. ' + q.band : '')), link(id, q));
        ziel.append(zeile);
      }
    }
    const sterbedaten = new Set(eigene.map(id => quellen[id]).filter(q => q.art === 'Tod' && q.datum).map(q => datumText(q.datum)));
    if (kompakt && sterbedaten.size) inhalt.firstChild.append(' · † ' + [...sterbedaten].join(' / '));
    if (orte) {
      const zeile = element('p', 'Ortsnetze · ');
      for (const [pid, ortsname] of Object.entries(orte)) {
        const a = element('a', ortsname + ' (' + pid + ')');
        a.href = './' + (ortsname === 'Horneburg' ? '?netz=ort' : '') + '#' + ortsname + '/netz/' + pid;
        if (zeile.children.length) zeile.append(' · ');
        zeile.append(a);
      }
      inhalt.append(zeile);
    }
    for (const id of wikitree) {
      const zeile = element('div', '');
      zeile.append(verweis('WikiTree · ' + id, 'https://www.wikitree.com/wiki/' + encodeURIComponent(id), 'Profil auf WikiTree öffnen'));
      inhalt.append(zeile);
    }
    if (sterbedaten.size > 1) inhalt.append(element('small', 'Die Quellen nennen unterschiedliche Sterbedaten.'));
    if (akten.length) {
      inhalt.append(element(ueberschrift, 'NS-Zeit und Entnazifizierung'));
      for (const akte of akten) {
        const zeile = element('div', '');
        zeile.className = 'n-quelle';
        const bild = akte.bilder.includes(',') ? 'Bilder' : 'Bild';
        zeile.append(element('span', akte.text),
          verweis(akte.signatur + ' · ' + bild + ' ' + akte.bilder, akte.link, 'Quelle öffnen'));
        inhalt.append(zeile);
      }
      inhalt.append(element('small', 'NW-Bestände des Landesarchivs NRW, Abt. Rheinland · Digitalisate CC BY-SA 4.0'));
    }
    if (kompakt && texte.length) {
      const erklaerung = element('details', '');
      erklaerung.append(element('summary', 'Erläuterung zur Zuordnung'), ...zuordnungstexte(texte, quellen));
      inhalt.append(erklaerung);
    }
    if (eigene.length) {
      inhalt.append(element(ueberschrift, kompakt ? 'Quellen' : 'Eigene Einträge'));
      liste(inhalt, eigene);
    }
    if (zeitungen.length) {
      inhalt.append(element(ueberschrift, 'Zeitungsquellen'));
      for (const quelle of zeitungen) {
        const zeile = element('div', '');
        zeile.className = 'n-quelle';
        zeile.append(verweis([quelle.titel, datumText(quelle.datum), 'S. ' + quelle.seite].join(' · '),
          quelle.link, 'Digitalisat im Deutschen Zeitungsportal öffnen'));
        inhalt.append(zeile);
      }
      inhalt.append(element('small', 'Powered by Deutsche Digitale Bibliothek'));
    }
    const ids = Object.keys(weitere);
    const zuordnungsquellen = Object.keys(quellen).filter(id => !eigene.includes(id) && !weitere[id]);
    if (!kompakt && zuordnungsquellen.length) {
      inhalt.append(element(ueberschrift, 'Belege zur Zuordnung'));
      liste(inhalt, zuordnungsquellen);
    }
    if (ids.length) {
      const details = element('details', '');
      details.open = !eigene.length;
      details.append(element('summary', 'Weitere Familienbelege (' + ids.length + ')'));
      liste(details, ids);
      inhalt.append(details);
    }
    if (Object.values(quellen).some(q => q.band)) {
      inhalt.append(element('small', 'Digitalisate des Landesarchivs NRW, Abt. Ostwestfalen-Lippe · CC BY-SA 4.0'));
    }
    if (!eigene.length && !ids.length && !texte.length && !akten.length && !wikitree.length && !zeitungen.length) inhalt.append('Keine Belege hinterlegt.');
  }

  return {kreis, netz, adresse, art, datumText, element, festeId, gueltig, laden, link, ort, zeichnen, zuordnungstexte};
})();

// Die Belege werden erst bei der Personenauswahl geladen.
function personenbelege(feld) {
  const {element} = ofbPersonen;
  const karte = feld('belege'), inhalt = feld('belegliste'), mehr = feld('mehr');
  let anfrage;
  function groesse(gross) {
    karte.classList.toggle('gross', gross);
    mehr.setAttribute('aria-expanded', String(gross));
    mehr.setAttribute('aria-label', gross ? 'Quellenansicht verkleinern' : 'Quellenansicht vergrößern');
    mehr.textContent = gross ? '−' : '⤢';
  }
  function schliessen() {
    anfrage?.abort();
    karte.hidden = true;
    groesse(false);
  }
  mehr.onclick = () => groesse(!karte.classList.contains('gross'));
  feld('schliessen').onclick = schliessen;

  async function zeigen(id, name, geburt) {
    schliessen();
    karte.hidden = false;
    feld('personenmerkfeld').replaceChildren(ofbMerkliste.kaestchen(id, name));
    feld('personentitel').textContent = name;
    feld('personenseite').href = ofbPersonen.adresse(id);
    inhalt.replaceChildren(element('small', id + (geburt ? ' · Geboren am ' + ofbPersonen.datumText(geburt) : '')));
    inhalt.scrollTop = 0;
    const status = element('p', 'Quellen werden geladen …');
    inhalt.append(status);
    anfrage = new AbortController();
    const {signal} = anfrage;
    try {
      const person = await ofbPersonen.laden(id, signal);
      if (signal.aborted) return;
      ofbPersonen.zeichnen(inhalt, person, true);
      status.remove();
    } catch (fehler) {
      if (signal.aborted) return;
      status.textContent = 'Quellen konnten nicht geladen werden. ';
      const erneut = element('button', 'Erneut versuchen');
      erneut.type = 'button';
      erneut.onclick = () => zeigen(id, name, geburt);
      status.append(erneut);
    }
  }
  return {zeigen, schliessen};
}
