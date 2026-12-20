// Die Wortwolke kann vor dem Netz geöffnet werden. Nur die PID ist in allen Ansichten gleich.
window.ofbMerkliste = (() => {
  const personen = new Set();
  const ereignisse = new EventTarget();

  function anzeigen(feld, aktiv) {
    if (feld instanceof HTMLInputElement) feld.checked = aktiv;
    else feld.setAttribute('aria-checked', String(aktiv));
  }

  function setzen(pid, aktiv) {
    if (personen.has(pid) === aktiv) return false;
    if (aktiv) personen.add(pid);
    else personen.delete(pid);
    for (const feld of document.querySelectorAll('[data-merkpid="' + CSS.escape(pid) + '"]')) {
      anzeigen(feld, aktiv);
    }
    ereignisse.dispatchEvent(new CustomEvent('wechsel', {detail: {pid, aktiv}}));
    return true;
  }

  function verbinden(feld, pid, name) {
    feld.dataset.merkpid = pid;
    feld.setAttribute('aria-label', name + ' · ' + pid + ' merken');
    anzeigen(feld, personen.has(pid));
    if (feld instanceof HTMLInputElement) {
      feld.addEventListener('change', () => setzen(pid, feld.checked));
    } else {
      const umschalten = () => setzen(pid, !personen.has(pid));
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

  function beobachten(aktualisieren) {
    for (const pid of personen) aktualisieren(pid, true);
    const wechsel = ev => aktualisieren(ev.detail.pid, ev.detail.aktiv);
    ereignisse.addEventListener('wechsel', wechsel);
    return () => ereignisse.removeEventListener('wechsel', wechsel);
  }
  return {setzen, verbinden, beobachten};
})();
