// Orts- und Themenwahl mit direkt verlinkbaren Ansichten.
(() => {
  const ort = document.querySelector('#ofb');
  const themen = document.querySelector('#themen');
  const seiten = {
    namen: [
      ['wolke', 'Wortwolke'], ['wikitree', 'WikiTree-Links'], ['familien', 'Familiennamen'], ['vornamen', 'Vornamen']
    ],
    auswertungen: [
      ['monate', 'Jahreslauf'], ['heiratsalter', 'Heiratsalter'], ['erstes-kind', 'Erstes Kind'],
      ['berufe', 'Berufe'], ['kinder', 'Kindersterblichkeit'], ['lebenserwartung', 'Lebensalter'],
      ['todesursachen', 'Todesursachen']
    ]
  };
  const links = document.querySelectorAll('[data-seite]');
  const abschnitte = document.querySelectorAll('.ofb > section, #methode');
  for (const abschnitt of abschnitte) {
    if (['netz', 'jahre', 'quellzeit', 'stand', 'methode'].includes(abschnitt.id)) continue;
    const hinweise = abschnitt.querySelectorAll(':scope > p.ofb-note');
    if (!hinweise.length) continue;
    const details = document.createElement('details');
    details.className = 'hinweise';
    const titel = document.createElement('summary');
    titel.textContent = 'Hinweise zur Auswertung';
    details.append(titel, ...hinweise);
    abschnitt.append(details);
  }
  const adresse = seite => '#' + ort.value + (seite === 'uebersicht' ? '' : '/' + seite);
  function anzeigen() {
    const [ortsteil, pfad, thema] = location.hash.slice(1).split('/');
    const bereich = pfad === 'netz' && history.state?.seite === 'uebersicht' ? 'uebersicht' : pfad;
    ort.value = window.ofbOrte.includes(ortsteil) ? ortsteil : 'Horneburg';
    window.ofbZeige();
    const mitNetz = ort.value === 'Horneburg';
    const seite = [...links].some(a => a.dataset.seite === bereich) && (bereich !== 'netz' || mitNetz)
      ? bereich : 'uebersicht';
    document.body.dataset.bereich = seite;
    for (const a of links) {
      const ziel = a.dataset.seite;
      a.hidden = ziel === 'netz' && !mitNetz;
      a.href = adresse(ziel);
      if (ziel === seite) a.setAttribute('aria-current', 'page');
      else a.removeAttribute('aria-current');
    }
    const titel = document.querySelector('#bereiche [aria-current]').textContent;
    document.querySelector('h1').textContent = seite === 'uebersicht' ? ort.value : titel + ' · ' + ort.value;
    document.title = titel + ' · Ortsfamilienbuch ' + ort.value;
    const auswahl = (seiten[seite] || []).filter(([id]) => {
      const grafik = document.querySelector('#' + id + ' [data-draw]');
      return !grafik.hidden;
    });
    const aktiv = auswahl.find(([id]) => id === thema) || auswahl[0];
    themen.hidden = !aktiv;
    themen.replaceChildren();
    for (const [id, label] of auswahl) {
      const a = document.createElement('a');
      a.href = adresse(seite) + '/' + id;
      a.textContent = label;
      if (id === aktiv[0]) a.setAttribute('aria-current', 'page');
      themen.append(a);
    }
    document.querySelector('#feedback-link').href = 'feedback.html?' +
      new URLSearchParams({ort: ort.value, bereich: aktiv ? aktiv[0] : seite});
    const sichtbar = aktiv ? [aktiv[0]]
      : seite === 'quellen' ? ['stand', 'methode']
      : seite === 'netz' ? ['netz']
      : ['jahre', 'quellzeit', mitNetz ? 'netz' : 'monate'];
    for (const abschnitt of abschnitte) {
      abschnitt.hidden = !sichtbar.includes(abschnitt.id);
      if (!abschnitt.hidden) {
        for (const el of abschnitt.querySelectorAll('[data-draw]')) dash.draw(el.dataset.draw);
      }
    }
    if (seite !== 'uebersicht') dash.draw('lead');
  }
  ort.addEventListener('change', () => {
    const seite = document.body.dataset.bereich;
    const ziel = seite === 'netz' && ort.value !== 'Horneburg' ? 'uebersicht' : seite;
    history.pushState(null, '', adresse(ziel));
    anzeigen();
    window.scrollTo(0, 0);
  });
  window.addEventListener('hashchange', ev => {
    // „Namen“ öffnet standardmäßig die Wortwolke, auch ohne eigenes Thema im Link.
    const wolkenort = url => new URL(url).hash.match(/^#([^/]+)\/namen(?:\/wolke(?:\/.*)?)?$/)?.[1];
    const ort = wolkenort(ev.newURL);
    if (ort && ort === wolkenort(ev.oldURL)) {
      dash.draw('wolke');
      return;
    }
    anzeigen();
    if (!location.hash.includes('/netz/') || ev.oldURL.includes('/namen/')) window.scrollTo(0, 0);
  });
  anzeigen();
})();
