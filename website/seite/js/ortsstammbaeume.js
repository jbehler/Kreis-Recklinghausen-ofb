(() => {
  const suche = document.querySelector('#baum-suche');
  const art = document.querySelector('#baum-art');
  const neu = () => dash.draw('ortsstammbaeume');
  const norm = s => s.toLocaleLowerCase('de').trim();
  const anzahl = n => n.toLocaleString('de-DE');
  let grenze = 30;
  let vorher;
  function filtern() {
    grenze = 30;
    neu();
  }
  suche.addEventListener('input', filtern);
  art.addEventListener('change', filtern);

  function link(titel, href) {
    const a = document.createElement('a');
    a.textContent = titel;
    a.href = href;
    return a;
  }

  function eintrag(g, ort) {
    const li = document.createElement('li');
    const info = document.createElement('div');
    const kopf = document.createElement('strong');
    kopf.textContent = g.titel;
    const typ = g.hauptgruppe ? 'Teilgruppe' : 'Gruppe';
    const zeitraum = g.von && g.von !== g.bis ? g.von + '–' + g.bis : g.von;
    const details = document.createElement('span');
    const gruppe = g.id === 'g1' ? 'Größte Gruppe' :
      typ + ' ' + g.id.slice(1) + (g.hauptgruppe ? ' aus Gruppe ' + g.hauptgruppe.slice(1) : '');
    const personen = g.personen === 1 ? '1 Person' : anzahl(g.personen) + ' Personen';
    details.textContent = [gruppe, zeitraum,
      personen + (g.auswaertig ? ' und ' + anzahl(g.auswaertig) + ' Auswärtige' : ''),
      g.generationen === 1 ? '1 Generation' : g.generationen + ' Generationen'].filter(Boolean).join(' · ');
    info.append(kopf, details);
    const netz = link('Im Netz', '#' + ort + '/netz/' + g.id);
    const pdf = link('PDF öffnen ↗', window.ofbTafel(ort, g.id));
    pdf.className = 'baum-pdf';
    pdf.target = '_blank';
    pdf.rel = 'noopener';
    for (const a of [netz, pdf]) a.setAttribute('aria-label', a.textContent + ' · ' + details.textContent + ' · ' + g.titel);
    li.append(info, netz, pdf);
    return li;
  }

  dash.draw('ortsstammbaeume', el => {
    const daten = dash.data('ortsstammbaeume');
    const ort = window.ofbOrt();
    if (vorher && vorher !== ort) {
      suche.value = '';
      art.value = 'liste';
      grenze = 30;
    }
    vorher = ort;
    if (daten.status !== 'ok') {
      el.textContent = daten.status === 'loading' ? 'Verzeichnis wird geladen …' : 'Das Verzeichnis konnte nicht geladen werden.';
      return;
    }
    const begriff = norm(suche.value);
    const treffer = (daten.data[ort] || []).filter(g => {
      if (art.value === 'liste' && !begriff && g.klein) return false;
      if (art.value === 'klein' && !g.klein) return false;
      if (['g', 't'].includes(art.value) && !g.id.startsWith(art.value)) return false;
      return !begriff || g.id === begriff || g.id.slice(1) === begriff ||
        norm(g.titel).includes(begriff) || g.namen.some(n => norm(n).includes(begriff));
    });
    const status = document.createElement('p');
    status.setAttribute('role', 'status');
    status.textContent = treffer.length ? anzahl(treffer.length) + (treffer.length === 1 ? ' Stammbaum' : ' Stammbäume')
      : 'Keine Treffer. Prüfe den Namen oder ändere die Auswahl.';
    const liste = document.createElement('ul');
    for (const g of treffer.slice(0, grenze)) liste.append(eintrag(g, ort));
    el.replaceChildren(status, liste);
    if (treffer.length > grenze) {
      const mehr = document.createElement('button');
      mehr.type = 'button';
      mehr.textContent = 'Weitere Stammbäume anzeigen';
      mehr.onclick = () => {
        const index = grenze;
        grenze += 30;
        neu();
        el.querySelectorAll('li')[index]?.querySelector('a').focus();
      };
      el.append(mehr);
    }
  });
})();
