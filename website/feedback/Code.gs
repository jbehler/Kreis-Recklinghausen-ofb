// Empfänger für das Feedback-Formular der Website (seite/feedback.html).
// Gehört als Apps Script an eine private Google-Tabelle, Einrichtung: website/feedback/LIESMICH.md
// Gespeichert werden nur Zeitpunkt, Ort, Bereich, Person aus dem OFB und Text.

const BLATT = 'Feedback';
const HOECHSTENS_JE_TAG = 200;  // Schutz vor massenhaftem Spam
const MAILS_JE_TAG = 20;        // 0 = keine Benachrichtigung

function doPost(e) {
  const p = (e && e.parameter) || {};
  if (p.website) return antwort({ok: true}); // Köderfeld, nur Bots füllen es aus
  const text = sauber(p.text, 4000);
  const bereich = sauber(p.bereich, 100);
  if (!text || !bereich) return antwort({ok: false, fehler: 'unvollstaendig'});

  const sperre = LockService.getScriptLock();
  if (!sperre.tryLock(10000)) return antwort({ok: false, fehler: 'ausgelastet'});
  let nummer;
  try {
    nummer = tagesnummer();
    if (nummer > HOECHSTENS_JE_TAG) return antwort({ok: false, fehler: 'tageslimit'});
    const tabelle = SpreadsheetApp.getActiveSpreadsheet();
    let blatt = tabelle.getSheetByName(BLATT);
    if (!blatt) {
      blatt = tabelle.insertSheet(BLATT);
      blatt.appendRow(['Zeitpunkt', 'Ort', 'Bereich', 'Person', 'Feedback', 'Erledigt']);
      blatt.setFrozenRows(1);
    }
    blatt.appendRow([new Date(), zelle(sauber(p.ort, 40)), zelle(bereich), zelle(sauber(p.person, 200)), zelle(text), '']);
    SpreadsheetApp.flush();
  } finally {
    sperre.releaseLock();
  }

  // Das Feedback ist gespeichert. Eine fehlgeschlagene Mail ändert daran nichts.
  try {
    if (nummer <= MAILS_JE_TAG) {
      MailApp.sendEmail(Session.getEffectiveUser().getEmail(), 'Neues Feedback zur OFB-Website',
        [sauber(p.ort, 40), bereich, sauber(p.person, 200), '', text].join('\n'));
    }
  } catch (fehler) {
    console.error(fehler);
  }
  return antwort({ok: true});
}

// Einmal im Editor ausführen: fragt die Freigaben ab und legt eine Testzeile an.
function einrichten() {
  console.log(doPost({parameter: {ort: 'Horneburg', bereich: 'Test', text: 'Testeintrag aus dem Skripteditor'}}).getContent());
}

// Mailadressen werden vor dem Speichern entfernt, das Projekt sammelt keine Kontaktdaten.
function sauber(wert, laenge) {
  return String(wert || '').trim().slice(0, laenge)
    .replace(/[^\s@<>()]+@[^\s@<>()]+\.[^\s@<>()]+/g, '[Mailadresse entfernt]');
}

// Der Apostroph verhindert, dass Google Tabellen fremden Text als Formel ausführt.
function zelle(wert) {
  return wert ? "'" + wert : '';
}

function tagesnummer() {
  const speicher = PropertiesService.getScriptProperties();
  const heute = Utilities.formatDate(new Date(), 'Europe/Berlin', 'yyyy-MM-dd');
  const [tag, anzahl] = (speicher.getProperty('zaehler') || '').split('|');
  const nummer = tag === heute ? Number(anzahl) + 1 : 1;
  speicher.setProperty('zaehler', heute + '|' + nummer);
  return nummer;
}

function antwort(daten) {
  return ContentService.createTextOutput(JSON.stringify(daten)).setMimeType(ContentService.MimeType.JSON);
}
