// Die Wortwolke kann vor dem Netz geöffnet werden. Nur die PID ist in allen Ansichten gleich.
// Die Liste gilt für alle Orte, jedes Netz zeigt daraus seine eigenen Personen.
window.ofbMerkliste = (() => {
  const schluessel = 'ofb.horneburg.merkliste.v1';
  let dauerhaft = true;
  function lesen() {
    try {
      const ids = JSON.parse(localStorage.getItem(schluessel) || '[]');
      if (Array.isArray(ids)) return new Set(ids.filter(id => typeof id === 'string' && /^(?:(?:I|A|AHS|OER|DAT)\d+|AHS_KB[\d_]+-\d+-\d+(?::[BF])?)$/.test(id)));
    } catch (fehler) {
      if (!(fehler instanceof SyntaxError)) dauerhaft = false;
    }
    return new Set();
  }
  const personen = lesen();
  const ereignisse = new EventTarget();

  function anzeigen(feld, aktiv) {
    if (feld instanceof HTMLInputElement) feld.checked = aktiv;
    else feld.setAttribute('aria-checked', String(aktiv));
  }

  // Im Kreisnetz genügt eine gemerkte Orts-ID. Beim Wechsel die gespeicherten
  // Orts-IDs unangetastet lassen, damit sie im ursprünglichen Netz erhalten bleiben.
  const gemeinsam = new Map();
  function ortsIds(gruppen = {}) {
    gemeinsam.clear();
    for (const [haupt, orte] of Object.entries(gruppen)) {
      for (const id of Object.keys(orte)) gemeinsam.set(id, haupt);
    }
  }
  const ziel = pid => gemeinsam.get(pid) || pid;
  const auswahl = () => new Set(Array.from(personen, ziel));
  function setzen(pid, aktiv, speichern = true) {
    const id = ziel(pid);
    const vorher = auswahl().has(id);
    if (aktiv) personen.add(pid);
    else if (!speichern) personen.delete(pid);
    else for (const p of personen) if (ziel(p) === id) personen.delete(p);
    aktiv = auswahl().has(id);
    if (vorher === aktiv) return false;
    pid = id;
    if (speichern) {
      try {
        if (personen.size) localStorage.setItem(schluessel, JSON.stringify([...personen]));
        else localStorage.removeItem(schluessel);
        dauerhaft = true;
      } catch {
        dauerhaft = false;
      }
    }
    for (const feld of document.querySelectorAll('[data-merkpid="' + CSS.escape(pid) + '"]')) {
      anzeigen(feld, aktiv);
    }
    ereignisse.dispatchEvent(new CustomEvent('wechsel', {detail: {pid, aktiv}}));
    return true;
  }

  // Änderungen aus anderen Tabs übernehmen, ohne sie zurückzuschreiben.
  window.addEventListener('storage', ev => {
    if (ev.key !== schluessel && ev.key !== null) return;
    const neu = lesen();
    if (!dauerhaft) return;
    for (const pid of personen) if (!neu.has(pid)) setzen(pid, false, false);
    for (const pid of neu) setzen(pid, true, false);
  });

  function kaestchen(pid, name) {
    const feld = document.createElement('input');
    feld.type = 'checkbox';
    feld.autocomplete = 'off';
    feld.title = 'Auf der Merkliste im Familiennetz';
    verbinden(feld, pid, name);
    return feld;
  }

  function verbinden(feld, pid, name) {
    feld.dataset.merkpid = pid;
    feld.setAttribute('aria-label', name + ' · ' + pid + ' merken');
    anzeigen(feld, auswahl().has(pid));
    if (feld instanceof HTMLInputElement) {
      feld.addEventListener('change', () => setzen(pid, feld.checked));
    } else {
      const umschalten = () => setzen(pid, !auswahl().has(pid));
      feld.addEventListener('click', ev => {
        if (!ev.defaultPrevented) umschalten();
      });
      feld.addEventListener('keydown', ev => {
        if (ev.key !== ' ' && ev.key !== 'Enter') return;
        ev.preventDefault();
        if (!ev.repeat) umschalten();
      });
    }
  }

  // Früher gemerkte Ahsener Personen (Taufe oder Heirat) auf die feste ID umstellen.
  function umstellen(eintraege) {
    for (const alt of [...personen]) {
      if (!Object.hasOwn(eintraege, alt)) continue;
      setzen(alt, false);
      setzen(eintraege[alt], true);
    }
  }

  function beobachten(aktualisieren) {
    for (const pid of auswahl()) aktualisieren(pid, true);
    const wechsel = ev => aktualisieren(ev.detail.pid, ev.detail.aktiv);
    ereignisse.addEventListener('wechsel', wechsel);
    return () => ereignisse.removeEventListener('wechsel', wechsel);
  }
  return {ortsIds, setzen, verbinden, beobachten, umstellen, kaestchen, get dauerhaft() { return dauerhaft; }};
})();
