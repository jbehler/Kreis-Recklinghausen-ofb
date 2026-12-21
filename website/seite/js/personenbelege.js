// Die Belege werden erst bei der Personenauswahl geladen.
function personenbelege(feld, datumText) {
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
  function zeichnen({eigene, weitere, texte, quellen, akten = [], wikitree = [], zeitungen = []}) {
    const nachDatum = (a, b) => quellen[a].datum.localeCompare(quellen[b].datum);
    function liste(ziel, ids) {
      for (const id of ids.sort(nachDatum)) {
        const q = quellen[id];
        const zeile = element('div', '');
        zeile.className = 'n-quelle';
        zeile.append(element('strong', [q.art, datumText(q.datum)].filter(Boolean).join(' · ')));
        if (weitere[id]) zeile.append(element('span', weitere[id]));
        zeile.append(element('span', q.ort + (q.band ? ' · LAV NRW OWL, P 9/13 Nr. ' + q.band : '')), link(id, q));
        ziel.append(zeile);
      }
    }
    const sterbedaten = new Set(eigene.map(id => quellen[id]).filter(q => q.art === 'Tod' && q.datum).map(q => datumText(q.datum)));
    if (sterbedaten.size) inhalt.firstChild.append(' · † ' + [...sterbedaten].join(' / '));
    for (const id of wikitree) {
      const zeile = element('div', '');
      zeile.append(verweis('WikiTree · ' + id, 'https://www.wikitree.com/wiki/' + encodeURIComponent(id), 'Profil auf WikiTree öffnen'));
      inhalt.append(zeile);
    }
    if (sterbedaten.size > 1) inhalt.append(element('small', 'Die Quellen nennen unterschiedliche Sterbedaten.'));
    if (akten.length) {
      inhalt.append(element('h4', 'NS-Zeit und Entnazifizierung'));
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
    if (texte.length) {
      const erklaerung = element('details', '');
      erklaerung.append(element('summary', 'Erläuterung zur Zuordnung'));
      inhalt.append(erklaerung);
      for (const text of texte) {
        const p = element('p', '');
        for (const teil of text.split(/(\([^()]+\))/g)) {
          const id = teil.slice(1, -1);
          p.append(teil.startsWith('(') && Object.hasOwn(quellen, id) ? link(id, quellen[id]) : teil);
        }
        erklaerung.append(p);
      }
    }
    if (eigene.length) {
      inhalt.append(element('h4', 'Quellen'));
      liste(inhalt, eigene);
    }
    if (zeitungen.length) {
      inhalt.append(element('h4', 'Zeitungsquellen'));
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
  async function zeigen(id, name, geburt) {
    schliessen();
    karte.hidden = false;
    feld('personenmerkfeld').replaceChildren(ofbMerkliste.kaestchen(id, name));
    feld('personentitel').textContent = name;
    inhalt.replaceChildren(element('small', id + (geburt ? ' · Geboren am ' + datumText(geburt) : '')));
    inhalt.scrollTop = 0;
    const status = element('p', 'Quellen werden geladen …');
    inhalt.append(status);
    anfrage = new AbortController();
    const {signal} = anfrage;
    try {
      const version = encodeURIComponent(document.documentElement.dataset.version || '');
      const antwort = await fetch('daten/personen/' + id.slice(0, -2) + '.json?v=' + version, {signal});
      if (!antwort.ok) throw new Error('Quellen fehlen');
      const paket = await antwort.json();
      if (signal.aborted) return;
      zeichnen(paket[id]);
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
