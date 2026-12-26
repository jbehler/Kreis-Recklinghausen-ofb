// Die Namen stammen aus dem OFB. Die Profile werden nur verlinkt.
(() => {
  const auswahl = document.querySelector('#wikitree-ansicht');
  const sortierung = new Intl.Collator('de', {numeric: true});
  let letzterDatensatz, letzteAnsicht, letzterOrt;

  function name({nachname, vorname}) {
    return [nachname, vorname].filter(Boolean).join(', ') || 'Name unbekannt';
  }

  function profilLink(id) {
    const link = document.createElement('a');
    link.href = 'https://www.wikitree.com/wiki/' + encodeURIComponent(id);
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    link.textContent = id + ' ↗';
    return link;
  }

  function liste() {
    const ul = document.createElement('ul');
    ul.setAttribute('role', 'list');
    return ul;
  }

  function zeile(ul, links, ...rechts) {
    const li = document.createElement('li');
    const ersteSpalte = document.createElement('span');
    const zweiteSpalte = document.createElement('span');
    ersteSpalte.append(links);
    zweiteSpalte.append(...rechts);
    li.append(ersteSpalte, zweiteSpalte);
    ul.append(li);
  }

  auswahl.addEventListener('change', () => dash.draw('wikitree'));
  dash.draw('wikitree', el => {
    const datensatz = dash.data('wikitree');
    const ansicht = auswahl.value;
    const ort = window.ofbOrt();
    if (datensatz === letzterDatensatz && ansicht === letzteAnsicht && ort === letzterOrt) return;
    letzterDatensatz = datensatz;
    letzteAnsicht = ansicht;
    letzterOrt = ort;
    if (datensatz.status !== 'ok') {
      el.textContent = datensatz.status === 'loading' ? 'WikiTree-Links werden geladen …' : 'WikiTree-Links konnten nicht geladen werden.';
      return;
    }
    const daten = window.ofbEinzel(datensatz.data);
    if (!daten.length) {
      el.textContent = 'Keine WikiTree-Links hinterlegt.';
      return;
    }

    const personen = [...daten].sort((a, b) =>
      sortierung.compare(a.nachname, b.nachname) || sortierung.compare(a.vorname, b.vorname));
    const inhalt = document.createDocumentFragment();
    if (ansicht === 'id') {
      const profile = new Map();
      for (const person of personen) {
        for (const id of person.profile) {
          if (!profile.has(id)) profile.set(id, new Set());
          profile.get(id).add(name(person));
        }
      }
      const ul = liste();
      for (const id of [...profile.keys()].sort(sortierung.compare)) {
        zeile(ul, profilLink(id), [...profile.get(id)].join(' / '));
      }
      inhalt.append(ul);
    } else if (ansicht === 'familien') {
      for (const [familie, gruppe] of d3.group(personen, p => p.nachname)) {
        const titel = document.createElement('h3');
        titel.className = 'ofb-h3';
        titel.textContent = familie || 'Ohne Familiennamen';
        const ul = liste();
        for (const person of gruppe) zeile(ul, name(person), ...person.profile.map(profilLink));
        inhalt.append(titel, ul);
      }
    } else {
      const ul = liste();
      for (const person of personen) zeile(ul, name(person), ...person.profile.map(profilLink));
      inhalt.append(ul);
    }
    el.replaceChildren(inhalt);
  });
})();
