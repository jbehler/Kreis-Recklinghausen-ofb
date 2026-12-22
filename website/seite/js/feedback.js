// Zentrales Feedback-Formular. Einrichtung des Empfängers: website/feedback/LIESMICH.md
(() => {
  // Adresse der Google-Web-App (endet auf /exec). Leer = Absenden gesperrt.
  const EMPFAENGER = '';

  const feld = id => document.getElementById('feedback-' + id);
  const formular = feld('formular');
  const knopf = formular.querySelector('button');
  const status = feld('status');
  const parameter = new URLSearchParams(location.search);

  function vorauswahl(auswahl, wert) {
    if ([...auswahl.options].some(o => o.value === wert)) auswahl.value = wert;
  }
  function personenfeld() {
    feld('personenfeld').hidden = feld('bereich').value !== 'person';
  }
  function melden(text) {
    status.textContent = text;
    status.focus();
  }

  vorauswahl(feld('bereich'), parameter.get('bereich'));
  vorauswahl(feld('ort'), parameter.get('ort'));
  const id = parameter.get('person');
  if (ofbPersonen.gueltig(id)) {
    feld('bereich').value = 'person';
    feld('ort').value = 'Horneburg';
    feld('person').value = id;
    feld('zurueck').href = ofbPersonen.adresse(id);
    feld('zurueck').textContent = '← Personenseite';
    // Der Name ist nur eine Lesehilfe, die ID genügt.
    ofbPersonen.laden(id).then(person => {
      if (person && feld('person').value === id) feld('person').value = person.name + ' (' + id + ')';
    }).catch(() => {});
  }
  personenfeld();
  feld('bereich').addEventListener('change', personenfeld);

  if (!EMPFAENGER) {
    knopf.disabled = true;
    status.textContent = 'Das Formular ist noch nicht freigeschaltet.';
  }

  formular.addEventListener('submit', async ev => {
    ev.preventDefault();
    if (!EMPFAENGER || knopf.disabled) return;
    const daten = new URLSearchParams(new FormData(formular));
    const option = feld('bereich').selectedOptions[0];
    const gruppe = option.closest('optgroup')?.label;
    daten.set('bereich', (gruppe ? gruppe + ' / ' : '') + option.textContent);
    if (feld('personenfeld').hidden) daten.delete('person');
    knopf.disabled = true;
    status.textContent = 'Wird gesendet …';
    try {
      // URLSearchParams löst keine CORS-Vorabfrage aus, die Apps Script nicht beantworten kann.
      const antwort = await fetch(EMPFAENGER, {
        method: 'POST', body: daten, credentials: 'omit', referrerPolicy: 'no-referrer'
      });
      const ergebnis = await antwort.json();
      if (ergebnis.ok) {
        feld('text').value = '';
        melden('Danke, dein Feedback ist angekommen.');
      } else {
        melden(ergebnis.fehler === 'tageslimit'
          ? 'Heute sind schon sehr viele Meldungen eingegangen. Bitte versuche es morgen noch einmal.'
          : 'Das Feedback konnte nicht gespeichert werden. Bitte versuche es noch einmal.');
      }
    } catch {
      melden('Es ist unklar, ob das Feedback angekommen ist. Dein Text steht noch im Formular, bitte versuche es später noch einmal.');
    }
    knopf.disabled = false;
  });
})();
