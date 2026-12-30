/* Entdeckungs-Einstieg: globale Sofortsuche (Personen, Namen, Jahre, Berufe, Todesursachen,
   Orte, Themen) und datengetriebene Einstiegsgeschichten auf der Übersicht. */
(() => {
  const NETZ_ORTE = ['Horneburg', 'Datteln', 'Ahsen', 'Oer'];
  const el = (tag, text, klasse) => {
    const n = document.createElement(tag);
    if (text !== undefined && text !== null && text !== '') n.textContent = String(text);
    if (klasse) n.className = klasse;
    return n;
  };
  const zahlFmt = new Intl.NumberFormat('de-DE');
  const fmt = n => zahlFmt.format(Number(n) || 0);
  const norm = s => (s || '').toLowerCase()
    .replace(/ß/g, 'ss')
    .replace(/ä/g, 'a').replace(/ö/g, 'o').replace(/ü/g, 'u')
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .replace(/\s+/g, ' ').trim();
  const versionParam = () => {
    const v = document.documentElement.dataset.version;
    return v ? '?v=' + encodeURIComponent(v) : '';
  };

  // Themen-Verzeichnis für direkte Navigation über die Suche
  const THEMEN = [
    {titel: 'Zeitmaschine', bereich: 'zeitmaschine', orte: ['Horneburg'],
      stichworte: 'zeitreise jahr jahreschronik dorf menschen altersgruppen zeitgleich',
      beschreibung: 'Ein Jahr in Horneburg mit Personen, Familienereignissen und Originalquellen erkunden.'},
    {titel: 'Familiennetz', bereich: 'netz', orte: ['Horneburg', 'Datteln', 'Ahsen', 'Oer', 'Kreis'],
      stichworte: 'familiennetz netzwerk verwandtschaft verbindung stammbaum vorfahren nachfahren graph',
      beschreibung: 'Interaktives Verwandtschaftsnetz mit Vorfahren-, Nachfahren- und Verbindungssuche.'},
    {titel: 'Ortsstammbäume zum Drucken (PDF)', bereich: 'ortsstammbaeume', orte: ['Horneburg', 'Datteln', 'Ahsen', 'Oer', 'Kreis'],
      stichworte: 'ortsstammbaum stammbaum pdf drucken tafel a0 verwandtschaft',
      beschreibung: 'A0-Drucktafeln der größten zusammenhängenden Familiengruppen.'},
    {titel: 'Wortwolke der Familiennamen', bereich: 'namen/wolke', orte: null,
      stichworte: 'wortwolke nachnamen familiennamen quellenliste nennungen',
      beschreibung: 'Alle Familiennamen nach Häufigkeit mit Klick zur vollständigen Quellenliste.'},
    {titel: 'Familiennamen über die Zeit', bereich: 'namen/familien', orte: null,
      stichworte: 'familiennamen entwicklung jahrzehnte verlauf nachnamen',
      beschreibung: 'Zeitlicher Verlauf der häufigsten Familiennamen je Jahrzehnt.'},
    {titel: 'Vornamen-Moden', bereich: 'namen/vornamen', orte: null,
      stichworte: 'vornamen taufnamen moden jahrzehnte beliebt',
      beschreibung: 'Die 15 häufigsten Jungen- und Mädchennamen je Jahrzehnt.'},
    {titel: 'WikiTree-Links', bereich: 'namen/wikitree', orte: ['Horneburg', 'Ahsen', 'Kreis'],
      stichworte: 'wikitree profile verknuepfungen links extern',
      beschreibung: 'Alle mit WikiTree verknüpften Personen des Projekts.'},
    {titel: 'Im Jahreslauf (Monate)', bereich: 'auswertungen/monate', orte: null,
      stichworte: 'jahreslauf monate saison fastenzeit ernte hochzeiten taufen sterbefaelle',
      beschreibung: 'Wie sich Taufen, Heiraten und Sterbefälle über die zwölf Monate verteilen.'},
    {titel: 'Heiratsalter', bereich: 'auswertungen/heiratsalter', orte: ['Horneburg', 'Datteln', 'Ahsen', 'Kreis'],
      stichworte: 'heiratsalter hochzeit braut braeutigam alter ehe',
      beschreibung: 'In welchem Alter Frauen und Männer erstmals heirateten.'},
    {titel: 'Abstand bis zum ersten Kind', bereich: 'auswertungen/erstes-kind', orte: ['Horneburg', 'Ahsen', 'Kreis'],
      stichworte: 'erstes kind hochzeit taufe vorehelich abstand monate',
      beschreibung: 'Zeitspanne zwischen Trauung und erster Kindstaufe.'},
    {titel: 'Berufe nach Jahrzehnt', bereich: 'auswertungen/berufe', orte: ['Horneburg', 'Kreis'],
      stichworte: 'berufe arbeit bergbau landwirtschaft handwerk berufsfelder sozialstruktur',
      beschreibung: 'Wandel der Berufe und Berufsfelder vom 17. bis 20. Jahrhundert.'},
    {titel: 'Kindersterblichkeit', bereich: 'auswertungen/kinder', orte: ['Horneburg', 'Kreis'],
      stichworte: 'kindersterblichkeit saeuglingssterblichkeit kinder sterblichkeit taufe',
      beschreibung: 'Anteil der getauften Kinder, die im ersten Lebensjahr oder vor dem 15. Lebensjahr starben.'},
    {titel: 'Lebenserwartung & Lebensalter', bereich: 'auswertungen/lebenserwartung', orte: ['Horneburg', 'Kreis'],
      stichworte: 'lebenserwartung lebensalter sterbealter alter median',
      beschreibung: 'Erreichtes Lebensalter nach Geburtsjahrzehnt.'},
    {titel: 'Todesursachen', bereich: 'auswertungen/todesursachen', orte: ['Horneburg', 'Kreis'],
      stichworte: 'todesursachen krankheiten seuchen kindbett schwindsucht auszehrung pocken ruhr',
      beschreibung: 'Todesursachen aus den Sterbebüchern nach Jahrzehnt und Alter.'},
    {titel: 'Quellen & Bearbeitungsstand', bereich: 'quellen', orte: null,
      stichworte: 'quellen kirchenbuecher matricula standesamt buecher fortschritt bearbeitungsstand',
      beschreibung: 'Alle Kirchenbücher, Standesamtsregister und der aktuelle Erfassungsstand.'},
    {titel: 'Horneburger Weihnachtsbote 2026', extern: 'weihnachtsbote-2026/', orte: null,
      stichworte: 'weihnachtsbote zeitung zeitungsfunde geschichten ausgabe 2026',
      beschreibung: 'Historische Zeitungsfunde und Geschichten rund um Horneburg.'},
  ];

  // Lazy-Cache für Personen-Suchindizes je Ort
  const personenCache = new Map();
  const personenLaufend = new Map();
  let personenListener = [];

  function ladePersonenOrt(ort) {
    if (!NETZ_ORTE.includes(ort)) return Promise.resolve([]);
    if (personenCache.has(ort)) return Promise.resolve(personenCache.get(ort));
    if (personenLaufend.has(ort)) return personenLaufend.get(ort);
    const url = 'daten/suche_personen_' + ort.toLowerCase() + '.json' + versionParam();
    const p = fetch(url)
      .then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
      .then(liste => {
        const aufbereitet = liste.map(r => {
          const pid = r[0], name = r[1], von = r[2], bis = r[3], wt = !!r[4], alt = r[5] || '';
          const suchtext = norm(pid + ' ' + name + (alt ? ' ' + alt : ''));
          return {pid, name, von, bis, wt, alt, ort, suchtext, nameNorm: norm(name)};
        });
        personenCache.set(ort, aufbereitet);
        personenLaufend.delete(ort);
        for (const fn of personenListener) fn();
        return aufbereitet;
      })
      .catch(() => {
        personenCache.set(ort, []);
        personenLaufend.delete(ort);
        for (const fn of personenListener) fn();
        return [];
      });
    personenLaufend.set(ort, p);
    return p;
  }

  function orteFuerPersonensuche(aktuellerOrt) {
    return NETZ_ORTE.includes(aktuellerOrt) ? [aktuellerOrt] : NETZ_ORTE;
  }

  function stellePersonenBereit(aktuellerOrt) {
    const orte = orteFuerPersonensuche(aktuellerOrt);
    const fehlt = orte.filter(o => !personenCache.has(o));
    if (fehlt.length) fehlt.forEach(ladePersonenOrt);
    return {
      bereit: fehlt.length === 0,
      liste: orte.flatMap(o => personenCache.get(o) || []),
    };
  }

  function lebensspanne(p) {
    if (p.von && p.bis) return p.von === p.bis ? String(p.von) : p.von + '–' + p.bis;
    if (p.von) return String(p.von);
    if (p.bis) return String(p.bis);
    return '';
  }

  function personUrl(pid, zielOrt) {
    const kreis = window.ofbOrt() === 'Kreis' || (window.ofbOrt() === 'Horneburg' && zielOrt !== 'Horneburg');
    return 'person.html?id=' + encodeURIComponent(pid) + (kreis ? '&netz=kreis' : '');
  }

  function sucheAusfuehren(rohtext, aktuellerOrt) {
    const q = (rohtext || '').trim();
    const qn = norm(q);
    if (!qn) return null;
    const teile = qn.split(' ').filter(Boolean);
    const passtAlle = text => teile.every(t => text.includes(t));

    const entdecken = dash.data('entdecken');
    const ent = entdecken.status === 'ok' ? entdecken.data : null;
    const jahreDs = dash.data('jahre');
    const quellenZeitDs = dash.data('quellen_zeit');
    const nachnamenDs = dash.data('nachnamen');
    const stammDs = dash.data('ortsstammbaeume');

    const ergebnis = {
      q, qn, aktuellerOrt,
      jahrInfo: null,
      personen: [],
      personenGesamt: 0,
      personenLaedt: false,
      namen: [],
      berufe: [],
      todesursachen: [],
      orte: [],
      themen: [],
      stammbaeume: [],
    };

    // 1. Jahres- oder Jahrzehnt-Erkennung (z. B. "1870" oder "1870er")
    const jahrMatch = q.match(/^(1[6-9]\d{2}|20[0-2]\d)(er)?$/i);
    if (jahrMatch && jahreDs.status === 'ok') {
      const basis = Number(jahrMatch[1]);
      const istJahrzehnt = Boolean(jahrMatch[2]);
      const von = istJahrzehnt ? Math.floor(basis / 10) * 10 : basis;
      const bis = istJahrzehnt ? von + 9 : basis;
      const summiere = ortName => {
        let taufen = 0, heiraten = 0, sterbefaelle = 0, totgeburten = 0, treffer = 0;
        for (const r of jahreDs.data) {
          if (r.Ort !== ortName) continue;
          const j = Number(r.Jahr);
          if (j < von || j > bis) continue;
          treffer++;
          taufen += Number(r.Taufen || 0);
          heiraten += Number(r.Heiraten || 0);
          sterbefaelle += Number(r.Sterbefaelle || 0);
          totgeburten += Number(r.Totgeburten || 0);
        }
        return {taufen, heiraten, sterbefaelle, totgeburten, gesamt: taufen + heiraten + sterbefaelle, treffer};
      };
      const lokal = summiere(aktuellerOrt);
      const kreis = aktuellerOrt === 'Kreis' ? lokal : summiere('Kreis');
      const aktiveQuellen = [];
      if (quellenZeitDs.status === 'ok') {
        const gesehen = new Set();
        const passtSpanne = (spannen, v, b) => {
          if (!spannen) return true;
          for (const teil of spannen.split(',')) {
            const m = teil.trim().match(/^(\d{4})(?:-(\d{4}))?$/);
            if (!m) continue;
            const sv = Number(m[1]), sb = Number(m[2] || m[1]);
            if (sv <= b && sb >= v) return true;
          }
          return false;
        };
        for (const r of quellenZeitDs.data) {
          if (r.Ort !== aktuellerOrt) continue;
          const qVon = Number(r.Von || 0);
          const qBis = Number(r.Bis || 0);
          if (!qVon || !qBis || qVon > bis || qBis < von) continue;
          if (r.Spannen && !passtSpanne(r.Spannen, von, bis)) continue;
          const label = (r.Signatur && r.Signatur !== r.Band ? r.Signatur : (r.Band || r.Signatur || r.Kategorie));
          const name = r.Art ? `${label} (${r.Art})` : label;
          const schluessel = name + '|' + (r.Link || '');
          if (!gesehen.has(schluessel)) {
            gesehen.add(schluessel);
            aktiveQuellen.push({name, kategorie: r.Kategorie || '', link: r.Link || '', stand: r.Stand || ''});
          }
        }
      }
      const zeitmaschine = aktuellerOrt === 'Horneburg' && !istJahrzehnt && lokal.treffer > 0;
      if (zeitmaschine || lokal.gesamt > 0 || kreis.gesamt > 0 || aktiveQuellen.length > 0) {
        ergebnis.jahrInfo = {
          zeitmaschine,
          titel: istJahrzehnt ? von + 'er Jahre (' + von + '–' + bis + ')' : 'Jahr ' + basis,
          von, bis, istJahrzehnt, lokal, kreis, aktiveQuellen: aktiveQuellen.slice(0, 10),
        };
      }
    }

    // 2. Personen-Suche (Name, PID, oder bei Jahres-Suche Personen mit Ereignis in diesem Jahr)
    if (qn.length >= 2) {
      const pStatus = stellePersonenBereit(aktuellerOrt);
      ergebnis.personenLaedt = !pStatus.bereit;
      const treffer = [];
      const pidExakt = /^(?:i|a|ahs|oer|dat)\d{3,}$/i.test(q);
      for (const p of pStatus.liste) {
        if (jahrMatch && ergebnis.jahrInfo) {
          const {von, bis} = ergebnis.jahrInfo;
          if ((p.von && p.von >= von && p.von <= bis) || (p.bis && p.bis >= von && p.bis <= bis)) {
            treffer.push({p, rang: p.von >= von && p.von <= bis ? 1 : 2});
          }
          continue;
        }
        if (!passtAlle(p.suchtext)) continue;
        let rang = 3;
        if (pidExakt && p.pid.toLowerCase() === q.toLowerCase()) rang = 0;
        else if (p.nameNorm === qn) rang = 1;
        else if (p.nameNorm.startsWith(qn) || p.nameNorm.split(' ').some(w => w === qn)) rang = 2;
        treffer.push({p, rang});
      }
      treffer.sort((a, b) => a.rang - b.rang || (a.p.von || 9999) - (b.p.von || 9999) || a.p.name.localeCompare(b.p.name, 'de'));
      ergebnis.personenGesamt = treffer.length;
      ergebnis.personen = treffer.slice(0, 40).map(t => t.p);
    }

    // 3. Familiennamen (aus nachnamen.csv – inkl. Schreibvarianten)
    if (!jahrMatch && nachnamenDs.status === 'ok' && qn.length >= 2) {
      const liste = [];
      for (const r of nachnamenDs.data) {
        if ((r.Ort || 'Horneburg') !== aktuellerOrt) continue;
        const nNorm = norm(r.Familienname);
        const sNorm = norm(r.Schreibweisen || '');
        if (!passtAlle(nNorm + ' ' + sNorm)) continue;
        const rang = nNorm === qn ? 0 : nNorm.startsWith(qn) ? 1 : nNorm.includes(qn) ? 2 : 3;
        liste.push({
          name: r.Familienname,
          anzahl: Number(r.Personen || r.Anzahl || 0),
          schreibweisen: (r.Schreibweisen || '').trim(),
          rang,
        });
      }
      liste.sort((a, b) => a.rang - b.rang || b.anzahl - a.anzahl);
      ergebnis.namen = liste.slice(0, 12);
    }

    // 4. Berufe & Berufsfelder (aus entdecken.json)
    if (!jahrMatch && ent && qn.length >= 2) {
      const bTreffer = [];
      for (const b of ent.berufe || []) {
        const text = norm(b.name + ' ' + b.feld + ' ' + (b.schreibweisen || []).join(' '));
        if (!passtAlle(text)) continue;
        const nameNorm = norm(b.name);
        const rang = nameNorm === qn ? 0 : nameNorm.startsWith(qn) ? 1 : b.typ === 'feld' ? 2 : 3;
        bTreffer.push({b, rang});
      }
      bTreffer.sort((a, b) => a.rang - b.rang || b.b.personen - a.b.personen);
      ergebnis.berufe = bTreffer.slice(0, 8).map(x => x.b);

      // 5. Todesursachen
      const tTreffer = [];
      for (const t of ent.todesursachen || []) {
        const text = norm(t.gruppe + ' ' + (t.schreibweisen || []).join(' '));
        if (!passtAlle(text)) continue;
        const gNorm = norm(t.gruppe);
        const rang = gNorm === qn ? 0 : gNorm.startsWith(qn) ? 1 : 2;
        tTreffer.push({t, rang});
      }
      tTreffer.sort((a, b) => a.rang - b.rang || b.t.anzahl - a.t.anzahl);
      ergebnis.todesursachen = tTreffer.slice(0, 8).map(x => x.t);

      // 6. Orte & Querverweise
      const oTreffer = [];
      for (const o of ent.orte || []) {
        const oNorm = norm(o.ort);
        if (!passtAlle(oNorm)) continue;
        const rang = oNorm === qn ? 0 : oNorm.startsWith(qn) ? 1 : 2;
        oTreffer.push({o, rang});
      }
      oTreffer.sort((a, b) => a.rang - b.rang || b.o.anzahl - a.o.anzahl);
      ergebnis.orte = oTreffer.slice(0, 8).map(x => x.o);
    }

    // 7. Druckbare Ortsstammbäume
    if (!jahrMatch && stammDs.status === 'ok' && qn.length >= 2) {
      const schluessel = window.ofbNetzOrt ? window.ofbNetzOrt(aktuellerOrt) : aktuellerOrt;
      const gruppen = (stammDs.data && stammDs.data[schluessel]) || [];
      for (const g of gruppen) {
        const text = norm((g.titel || '') + ' ' + (g.namen || []).join(' ') + ' ' + (g.id || ''));
        if (passtAlle(text)) ergebnis.stammbaeume.push(g);
      }
      ergebnis.stammbaeume = ergebnis.stammbaeume.slice(0, 6);
    }

    // 8. Themen & Ansichten
    if (!jahrMatch && qn.length >= 2) {
      for (const t of THEMEN) {
        if (t.orte && !t.orte.includes(aktuellerOrt)) continue;
        if (passtAlle(norm(t.titel + ' ' + t.stichworte + ' ' + t.beschreibung))) {
          ergebnis.themen.push(t);
        }
      }
      ergebnis.themen = ergebnis.themen.slice(0, 6);
    }

    return ergebnis;
  }

  function renderErgebnisse(container, ergebnis, optionen) {
    const {aufAuswahl, neueSuche, aktivFilter, setFilter, zeigeAllePersonen, setZeigeAllePersonen} = optionen;
    container.replaceChildren();
    if (!ergebnis) {
      container.hidden = true;
      return;
    }
    container.hidden = false;

    const kategorien = [];
    if (ergebnis.jahrInfo) kategorien.push({id: 'jahr', label: ergebnis.jahrInfo.titel, anzahl: 1});
    if (ergebnis.namen.length) kategorien.push({id: 'namen', label: 'Familiennamen', anzahl: ergebnis.namen.length});
    if (ergebnis.personenGesamt > 0 || ergebnis.personenLaedt) {
      kategorien.push({id: 'personen', label: 'Personen', anzahl: ergebnis.personenGesamt});
    }
    if (ergebnis.berufe.length) kategorien.push({id: 'berufe', label: 'Berufe', anzahl: ergebnis.berufe.length});
    if (ergebnis.todesursachen.length) kategorien.push({id: 'ursachen', label: 'Todesursachen', anzahl: ergebnis.todesursachen.length});
    if (ergebnis.orte.length) kategorien.push({id: 'orte', label: 'Orte & Querverweise', anzahl: ergebnis.orte.length});
    if (ergebnis.stammbaeume.length) kategorien.push({id: 'stammbaeume', label: 'Stammbäume (PDF)', anzahl: ergebnis.stammbaeume.length});
    if (ergebnis.themen.length) kategorien.push({id: 'themen', label: 'Ansichten', anzahl: ergebnis.themen.length});

    const gesamtTreffer = (ergebnis.jahrInfo ? 1 : 0) + ergebnis.namen.length + ergebnis.personenGesamt +
      ergebnis.berufe.length + ergebnis.todesursachen.length + ergebnis.orte.length +
      ergebnis.stammbaeume.length + ergebnis.themen.length;

    const status = el('div', '', 'ent-statuszeile');
    const info = el('span');
    const ortLabel = ergebnis.aktuellerOrt === 'Kreis' ? 'Kreis Recklinghausen' : ergebnis.aktuellerOrt;
    if (ergebnis.personenLaedt && gesamtTreffer === 0) {
      info.textContent = 'Personenverzeichnis wird geladen …';
    } else if (gesamtTreffer === 0) {
      info.append('Keine Treffer für „', el('strong', ergebnis.q), '“ in ' + ortLabel + '.');
    } else {
      info.append(el('strong', fmt(gesamtTreffer)), (gesamtTreffer === 1 ? ' Treffer' : ' Treffer') + ' für „' + ergebnis.q + '“ · ' + ortLabel);
      if (ergebnis.personenLaedt) info.append(' (Personen werden geladen …)');
    }
    status.append(info);

    const aktuellerFilter = kategorien.some(k => k.id === aktivFilter) ? aktivFilter : 'alle';
    if (kategorien.length > 1) {
      const filterBar = el('div', '', 'ent-filter');
      filterBar.setAttribute('role', 'group');
      filterBar.setAttribute('aria-label', 'Treffer filtern');
      const alleBtn = el('button', 'Alle');
      alleBtn.type = 'button';
      alleBtn.setAttribute('aria-pressed', String(aktuellerFilter === 'alle'));
      alleBtn.onclick = () => setFilter('alle');
      filterBar.append(alleBtn);
      for (const k of kategorien) {
        const b = el('button', k.id === 'jahr' ? 'Jahr' : `${k.label} (${fmt(k.anzahl)})`);
        b.type = 'button';
        b.setAttribute('aria-pressed', String(aktuellerFilter === k.id));
        b.onclick = () => setFilter(k.id);
        filterBar.append(b);
      }
      status.append(filterBar);
    }
    container.append(status);

    if (gesamtTreffer === 0 && !ergebnis.personenLaedt) {
      const leer = el('div', 'Tipp: Suche nach einem Familiennamen (z. B. Schulte), einer Jahreszahl (z. B. 1870), einem Beruf (z. B. Bergbau), einer Todesursache (z. B. Schwindsucht) oder einer Personen-ID (z. B. I00001).', 'ent-leer');
      container.append(leer);
      return;
    }

    const zeigeKat = id => aktuellerFilter === 'alle' || aktuellerFilter === id;
    const linkMitSchliessen = (text, href, klasse, extern = false) => {
      const a = el('a', text, klasse);
      a.href = href;
      if (extern) { a.target = '_blank'; a.rel = 'noopener noreferrer'; }
      a.addEventListener('click', () => { if (aufAuswahl) aufAuswahl(); });
      return a;
    };

    // 1. Jahres-Antwortkarte
    if (ergebnis.jahrInfo && zeigeKat('jahr')) {
      const ji = ergebnis.jahrInfo;
      const gruppe = el('div', '', 'ent-gruppe');
      gruppe.append(el('h3', 'Ereignisse & Quellen im Zeitraum'));
      const karte = el('div', '', 'ent-jahrkarte');
      const kopf = el('div', '', 'ent-jahrkarte-kopf');
      kopf.append(el('strong', ji.titel + ' · ' + ortLabel));
      if (ergebnis.aktuellerOrt !== 'Kreis' && ji.kreis.gesamt > ji.lokal.gesamt) {
        kopf.append(el('span', `Kreisweit: ${fmt(ji.kreis.gesamt)} Ereignisse`, 'ent-badge'));
      }
      karte.append(kopf);

      const kennzahlen = el('div', '', 'ent-kennzahlen');
      const lokal = ji.zeitmaschine || ji.lokal.gesamt > 0;
      const kDaten = lokal ? ji.lokal : ji.kreis;
      const kOrtHinweis = lokal ? '' : ' (Kreis)';
      for (const [label, wert] of [
        ['Taufen' + kOrtHinweis, kDaten.taufen],
        ['Heiraten' + kOrtHinweis, kDaten.heiraten],
        ['Sterbefälle' + kOrtHinweis, kDaten.sterbefaelle],
      ]) {
        const box = el('div', '', 'ent-kennzahl');
        box.append(el('b', fmt(wert)), document.createTextNode(label));
        kennzahlen.append(box);
      }
      karte.append(kennzahlen);

      if (ji.aktiveQuellen.length) {
        const qMeta = el('div', '', 'ent-meta');
        qMeta.append(el('strong', 'Überlieferte Quellen: '));
        ji.aktiveQuellen.forEach((q, idx) => {
          if (idx > 0) qMeta.append(', ');
          if (q.link && /^https:\/\//.test(q.link)) {
            qMeta.append(linkMitSchliessen(q.name + ' ↗', q.link, '', true));
          } else {
            qMeta.append(document.createTextNode(q.name));
          }
        });
        karte.append(qMeta);
      }

      const akt = el('div', '', 'ent-aktionen');
      if (ji.zeitmaschine) {
        akt.append(linkMitSchliessen('Jahr in der Zeitmaschine öffnen', '#Horneburg/zeitmaschine/' + ji.von, 'ent-primaer'));
      }
      akt.append(linkMitSchliessen('Zeitverlauf öffnen', '#' + ergebnis.aktuellerOrt, ji.zeitmaschine ? '' : 'ent-primaer'));
      akt.append(linkMitSchliessen('Quellen & Bücher', '#' + ergebnis.aktuellerOrt + '/quellen'));
      if (ergebnis.aktuellerOrt !== 'Kreis') {
        const krBtn = el('button', 'Im Kreis Recklinghausen ansehen');
        krBtn.type = 'button';
        krBtn.onclick = () => {
          const sel = document.querySelector('#ofb');
          if (sel) { sel.value = 'Kreis'; sel.dispatchEvent(new Event('change')); }
        };
        akt.append(krBtn);
      }
      karte.append(akt);
      gruppe.append(karte);
      container.append(gruppe);
    }

    // 2. Familiennamen
    if (ergebnis.namen.length && zeigeKat('namen')) {
      const gruppe = el('div', '', 'ent-gruppe');
      gruppe.append(el('h3', 'Familiennamen (' + fmt(ergebnis.namen.length) + ')'));
      const liste = el('div', '', 'ent-trefferliste');
      const einheit = ergebnis.aktuellerOrt === 'Horneburg' ? 'Personen' : 'Nennungen';
      for (const n of ergebnis.namen) {
        const k = el('div', '', 'ent-treffer');
        const kopf = el('div', '', 'ent-treffer-kopf');
        kopf.append(el('strong', n.name), el('span', `${fmt(n.anzahl)} ${einheit}`, 'ent-badge'));
        k.append(kopf);
        if (n.schreibweisen) {
          k.append(el('div', 'Schreibweisen: ' + n.schreibweisen, 'ent-meta'));
        }
        const akt = el('div', '', 'ent-aktionen');
        akt.append(linkMitSchliessen('Wortwolke & Quellen', '#' + ergebnis.aktuellerOrt + '/namen/wolke/' + encodeURIComponent(n.name), 'ent-primaer'));
        akt.append(linkMitSchliessen('Zeitverlauf', '#' + ergebnis.aktuellerOrt + '/namen/familien'));
        k.append(akt);
        liste.append(k);
      }
      gruppe.append(liste);
      container.append(gruppe);
    }

    // 3. Personen
    if (ergebnis.personen.length && zeigeKat('personen')) {
      const gruppe = el('div', '', 'ent-gruppe');
      const titelZusatz = ergebnis.jahrInfo
        ? ` mit Belegen in ${ergebnis.jahrInfo.titel}`
        : '';
      gruppe.append(el('h3', `Personen${titelZusatz} (${fmt(ergebnis.personenGesamt)})`));
      const liste = el('div', '', 'ent-trefferliste');
      const limit = zeigeAllePersonen ? ergebnis.personen.length : Math.min(8, ergebnis.personen.length);
      for (const p of ergebnis.personen.slice(0, limit)) {
        const k = el('div', '', 'ent-treffer');
        const kopf = el('div', '', 'ent-treffer-kopf');
        kopf.append(el('strong', p.name));
        kopf.append(el('span', p.pid, 'ent-badge'));
        k.append(kopf);
        const spanne = lebensspanne(p);
        const metaTeile = [p.ort, spanne, p.wt ? 'WikiTree' : ''].filter(Boolean);
        k.append(el('div', metaTeile.join(' · '), 'ent-meta'));
        if (p.alt) {
          k.append(el('div', 'Auch genannt: ' + p.alt, 'ent-meta'));
        }
        const netzOrt = ergebnis.aktuellerOrt === 'Kreis' ? 'Kreis' : p.ort;
        const netzBasis = '#' + netzOrt + '/netz/' + encodeURIComponent(p.pid);
        const akt = el('div', '', 'ent-aktionen');
        akt.append(linkMitSchliessen('Personenseite', personUrl(p.pid, p.ort), 'ent-primaer'));
        akt.append(linkMitSchliessen('Familiennetz', netzBasis));
        akt.append(linkMitSchliessen('Vorfahren', netzBasis + '/vorfahren'));
        akt.append(linkMitSchliessen('Nachfahren', netzBasis + '/nachfahren'));
        k.append(akt);
        liste.append(k);
      }
      gruppe.append(liste);
      if (!zeigeAllePersonen && ergebnis.personen.length > 8) {
        const mehr = el('button', `Weitere Personen zeigen (${fmt(ergebnis.personen.length - 8)} von ${fmt(ergebnis.personenGesamt)})`, 'ent-mehr-btn');
        mehr.type = 'button';
        mehr.onclick = () => setZeigeAllePersonen(true);
        gruppe.append(mehr);
      }
      container.append(gruppe);
    }

    // 4. Berufe & Berufsfelder
    if (ergebnis.berufe.length && zeigeKat('berufe')) {
      const gruppe = el('div', '', 'ent-gruppe');
      gruppe.append(el('h3', 'Berufe & Berufsfelder · Horneburg (' + fmt(ergebnis.berufe.length) + ')'));
      const liste = el('div', '', 'ent-trefferliste');
      for (const b of ergebnis.berufe) {
        const k = el('div', '', 'ent-treffer');
        const kopf = el('div', '', 'ent-treffer-kopf');
        kopf.append(el('strong', b.name), el('span', b.typ === 'feld' ? 'Berufsfeld' : 'Beruf', 'ent-badge'));
        k.append(kopf);
        const zeit = b.von && b.bis ? `${b.von}–${b.bis}` : '';
        const spitze = b.spitze ? `Spitze ${b.spitze}er` : '';
        k.append(el('div', [`${fmt(b.personen)} Personen (${fmt(b.nennungen)} Nennungen)`, zeit, spitze].filter(Boolean).join(' · '), 'ent-meta'));
        if (b.beispiele && b.beispiele.length) {
          const ul = el('ul', '', 'ent-beispielliste');
          for (const [pid, pname, j] of b.beispiele.slice(0, 3)) {
            const li = el('li');
            li.append(linkMitSchliessen(pname, personUrl(pid, 'Horneburg')), document.createTextNode(j ? ` (${j})` : ''));
            ul.append(li);
          }
          k.append(ul);
        }
        const akt = el('div', '', 'ent-aktionen');
        const zielOrt = ergebnis.aktuellerOrt === 'Kreis' ? 'Kreis' : 'Horneburg';
        akt.append(linkMitSchliessen('Berufsauswertung öffnen', '#' + zielOrt + '/auswertungen/berufe', 'ent-primaer'));
        k.append(akt);
        liste.append(k);
      }
      gruppe.append(liste);
      container.append(gruppe);
    }

    // 5. Todesursachen
    if (ergebnis.todesursachen.length && zeigeKat('ursachen')) {
      const gruppe = el('div', '', 'ent-gruppe');
      gruppe.append(el('h3', 'Todesursachen · Horneburg (' + fmt(ergebnis.todesursachen.length) + ')'));
      const liste = el('div', '', 'ent-trefferliste');
      for (const t of ergebnis.todesursachen) {
        const k = el('div', '', 'ent-treffer');
        const kopf = el('div', '', 'ent-treffer-kopf');
        kopf.append(el('strong', t.gruppe), el('span', fmt(t.anzahl) + ' Fälle', 'ent-badge'));
        k.append(kopf);
        k.append(el('div', `${t.von}–${t.bis} · Spitze ${t.spitze}er (Höchstjahr ${t.spitze_jahr}: ${t.spitze_jahr_n}×)`, 'ent-meta'));
        if (t.schreibweisen && t.schreibweisen.length) {
          k.append(el('div', 'In den Quellen: ' + t.schreibweisen.slice(0, 5).join(', '), 'ent-meta'));
        }
        const akt = el('div', '', 'ent-aktionen');
        const zielOrt = ergebnis.aktuellerOrt === 'Kreis' ? 'Kreis' : 'Horneburg';
        akt.append(linkMitSchliessen('Todesursachen-Diagramm', '#' + zielOrt + '/auswertungen/todesursachen', 'ent-primaer'));
        const jahrBtn = el('button', `Jahr ${t.spitze_jahr} prüfen`);
        jahrBtn.type = 'button';
        jahrBtn.onclick = () => neueSuche(String(t.spitze_jahr));
        akt.append(jahrBtn);
        k.append(akt);
        liste.append(k);
      }
      gruppe.append(liste);
      container.append(gruppe);
    }

    // 6. Orte & Querverweise
    if (ergebnis.orte.length && zeigeKat('orte')) {
      const gruppe = el('div', '', 'ent-gruppe');
      gruppe.append(el('h3', 'Orte & Querverweise (' + fmt(ergebnis.orte.length) + ')'));
      const liste = el('div', '', 'ent-trefferliste');
      for (const o of ergebnis.orte) {
        const k = el('div', '', 'ent-treffer');
        const kopf = el('div', '', 'ent-treffer-kopf');
        kopf.append(el('strong', o.ort), el('span', fmt(o.anzahl) + ' Querverweise', 'ent-badge'));
        k.append(kopf);
        const zeit = o.von && o.bis ? `${o.von}–${o.bis}` : '';
        const arten = Object.entries(o.arten || {}).map(([a, n]) => `${a}: ${fmt(n)}`).join(', ');
        k.append(el('div', [zeit, arten].filter(Boolean).join(' · '), 'ent-meta'));
        if (o.beispiele && o.beispiele.length) {
          const ul = el('ul', '', 'ent-beispielliste');
          for (const [qid, person, datum, hinweis] of o.beispiele.slice(0, 2)) {
            const li = el('li', [person || qid, datum, hinweis].filter(Boolean).join(' — '));
            ul.append(li);
          }
          k.append(ul);
        }
        const akt = el('div', '', 'ent-aktionen');
        if (o.ofb) {
          akt.append(linkMitSchliessen('OFB ' + o.ort + ' öffnen', '#' + o.ort, 'ent-primaer'));
        }
        akt.append(linkMitSchliessen('Kreisnetz öffnen', '#Kreis/netz'));
        k.append(akt);
        liste.append(k);
      }
      gruppe.append(liste);
      container.append(gruppe);
    }

    // 7. Druckbare Ortsstammbäume
    if (ergebnis.stammbaeume.length && zeigeKat('stammbaeume')) {
      const gruppe = el('div', '', 'ent-gruppe');
      gruppe.append(el('h3', 'Stammbäume zum Drucken (' + fmt(ergebnis.stammbaeume.length) + ')'));
      const liste = el('div', '', 'ent-trefferliste');
      for (const g of ergebnis.stammbaeume) {
        const k = el('div', '', 'ent-treffer');
        const kopf = el('div', '', 'ent-treffer-kopf');
        kopf.append(el('strong', g.titel || g.id), el('span', fmt(g.personen || 0) + ' Personen', 'ent-badge'));
        k.append(kopf);
        if (g.namen && g.namen.length) {
          k.append(el('div', 'Familiennamen: ' + g.namen.slice(0, 5).join(', '), 'ent-meta'));
        }
        const akt = el('div', '', 'ent-aktionen');
        if (window.ofbTafel && g.id) {
          akt.append(linkMitSchliessen('A0-PDF öffnen', window.ofbTafel(ergebnis.aktuellerOrt, g.id), 'ent-primaer', true));
        }
        akt.append(linkMitSchliessen('Alle Stammbäume', '#' + ergebnis.aktuellerOrt + '/ortsstammbaeume'));
        k.append(akt);
        liste.append(k);
      }
      gruppe.append(liste);
      container.append(gruppe);
    }

    // 8. Themen & Ansichten
    if (ergebnis.themen.length && zeigeKat('themen')) {
      const gruppe = el('div', '', 'ent-gruppe');
      gruppe.append(el('h3', 'Passende Ansichten & Auswertungen'));
      const liste = el('div', '', 'ent-trefferliste');
      for (const t of ergebnis.themen) {
        const k = el('div', '', 'ent-treffer');
        const kopf = el('div', '', 'ent-treffer-kopf');
        kopf.append(el('strong', t.titel));
        k.append(kopf);
        k.append(el('div', t.beschreibung, 'ent-meta'));
        const akt = el('div', '', 'ent-aktionen');
        const href = t.extern || ('#' + ergebnis.aktuellerOrt + '/' + t.bereich);
        akt.append(linkMitSchliessen('Öffnen →', href, 'ent-primaer'));
        k.append(akt);
        liste.append(k);
      }
      gruppe.append(liste);
      container.append(gruppe);
    }
  }

  // Suchinstanz-Helfer (sowohl für Kopfsuchfeld als auch für den Entdeckungs-Einstieg)
  function suchsteuerung(eingabe, clearBtn, ergebnisEl, {overlay = false, onQueryChange} = {}) {
    let aktivFilter = 'alle';
    let zeigeAllePersonen = false;
    let letzterText = '';

    const aktualisieren = () => {
      const text = eingabe.value;
      clearBtn.hidden = !text;
      if (text !== letzterText) {
        aktivFilter = 'alle';
        zeigeAllePersonen = false;
        letzterText = text;
      }
      if (onQueryChange) onQueryChange(text);
      if (!text.trim()) {
        ergebnisEl.hidden = true;
        ergebnisEl.replaceChildren();
        return;
      }
      // Datenquellen für die Suche anstoßen
      dash.data('entdecken');
      dash.data('jahre');
      dash.data('quellen_zeit');
      dash.data('nachnamen');
      dash.data('ortsstammbaeume');
      const erg = sucheAusfuehren(text, window.ofbOrt());
      renderErgebnisse(ergebnisEl, erg, {
        aufAuswahl: overlay ? () => { ergebnisEl.hidden = true; } : null,
        neueSuche: q => {
          eingabe.value = q;
          eingabe.focus();
          aktualisieren();
        },
        aktivFilter,
        setFilter: f => { aktivFilter = f; aktualisieren(); },
        zeigeAllePersonen,
        setZeigeAllePersonen: v => { zeigeAllePersonen = v; aktualisieren(); },
      });
    };

    eingabe.addEventListener('focus', () => {
      stellePersonenBereit(window.ofbOrt());
      dash.data('entdecken');
      dash.data('jahre');
      dash.data('nachnamen');
      if (eingabe.value.trim()) aktualisieren();
    });
    eingabe.addEventListener('input', aktualisieren);
    eingabe.addEventListener('keydown', ev => {
      if (ev.key === 'Escape') {
        if (overlay && !ergebnisEl.hidden) {
          ergebnisEl.hidden = true;
          eingabe.blur();
        } else if (eingabe.value) {
          eingabe.value = '';
          aktualisieren();
        }
      }
    });
    clearBtn.addEventListener('click', () => {
      eingabe.value = '';
      eingabe.focus();
      aktualisieren();
    });
    personenListener.push(() => {
      if (eingabe.value.trim() && (!overlay || !ergebnisEl.hidden)) aktualisieren();
    });

    return {aktualisieren, setzen: q => { eingabe.value = q; aktualisieren(); }};
  }

  // 1. Globales Kopfsuchfeld initialisieren
  const kopfEingabe = document.getElementById('kopf-suche');
  const kopfClear = document.getElementById('kopf-suche-clear');
  const kopfPanel = document.getElementById('kopf-suche-panel');
  let kopfSteuerung = null;
  if (kopfEingabe && kopfClear && kopfPanel) {
    kopfSteuerung = suchsteuerung(kopfEingabe, kopfClear, kopfPanel, {overlay: true});
    dash.draw('kopfsuche', () => {
      if (!kopfPanel.hidden && kopfEingabe.value.trim()) kopfSteuerung.aktualisieren();
    });
    document.addEventListener('click', ev => {
      if (!ev.target.closest('.kopf-suche-wrap')) kopfPanel.hidden = true;
    });
    window.addEventListener('hashchange', () => { kopfPanel.hidden = true; });
  }

  // Tastaturkürzel "/" fokussiert die jeweils sichtbarste Suche
  document.addEventListener('keydown', ev => {
    if (ev.key !== '/' || ev.ctrlKey || ev.metaKey || ev.altKey) return;
    const tag = (document.activeElement?.tagName || '').toLowerCase();
    if (tag === 'input' || tag === 'textarea' || tag === 'select' || document.activeElement?.isContentEditable) return;
    const entInput = document.querySelector('#entdecken .ent-suche-feld input');
    const ziel = entInput && !entInput.closest('[hidden]') ? entInput : kopfEingabe;
    if (!ziel) return;
    ev.preventDefault();
    ziel.focus();
    ziel.select();
  });

  // 2. Entdeckungs-Einstieg auf der Übersicht (dash.draw)
  dash.draw('entdecken', {
    mount(root) {
      root.replaceChildren();
      const sucheBox = el('div', '', 'ent-suche-box');
      const feld = el('div', '', 'ent-suche-feld');
      const lupe = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
      lupe.setAttribute('viewBox', '0 0 24 24');
      lupe.setAttribute('aria-hidden', 'true');
      const kreis = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
      kreis.setAttribute('cx', '11'); kreis.setAttribute('cy', '11'); kreis.setAttribute('r', '7');
      const griff = document.createElementNS('http://www.w3.org/2000/svg', 'path');
      griff.setAttribute('d', 'M20 20l-3.8-3.8');
      lupe.append(kreis, griff);

      const eingabe = el('input');
      eingabe.type = 'search';
      eingabe.placeholder = 'Name, Jahr (z. B. 1870), Beruf, Todesursache, Ort oder Personen-ID …';
      eingabe.setAttribute('aria-label', 'In Personen, Namen, Jahren, Berufen, Todesursachen und Orten suchen');
      eingabe.autocomplete = 'off';

      const clearBtn = el('button', '×', 'ent-clear');
      clearBtn.type = 'button';
      clearBtn.hidden = true;
      clearBtn.setAttribute('aria-label', 'Suche leeren');

      feld.append(lupe, eingabe, clearBtn);
      const chips = el('div', '', 'ent-chips');
      const ergebnisse = el('div', '', 'ent-ergebnisse');
      ergebnisse.hidden = true;
      ergebnisse.setAttribute('aria-live', 'polite');

      sucheBox.append(feld, chips, ergebnisse);

      const geschichtenKopf = el('div', '', 'ent-geschichten-kopf');
      const geschichtenTitel = el('h3', 'Einstiegsgeschichten aus den aktuellen Daten');
      geschichtenKopf.append(geschichtenTitel);
      const geschichten = el('div', '', 'ent-geschichten');

      root.append(sucheBox, geschichtenKopf, geschichten);

      const steuerung = suchsteuerung(eingabe, clearBtn, ergebnisse, {
        overlay: false,
      });

      return {eingabe, chips, geschichten, geschichtenTitel, steuerung, ort: ''};
    },
    update(root, state) {
      const d = dash.data('entdecken');
      // Für schnelle Jahres-, Namens- und Personen-Treffer die benötigten Indizes vorladen
      dash.data('jahre');
      dash.data('nachnamen');
      dash.data('quellen_zeit');
      dash.data('ortsstammbaeume');
      const ort = window.ofbOrt();
      if (NETZ_ORTE.includes(ort)) ladePersonenOrt(ort);
      if (kopfSteuerung && kopfEingabe?.value.trim()) kopfSteuerung.aktualisieren();
      if (d.status === 'loading') return;
      if (d.status === 'error') {
        state.geschichten.replaceChildren(el('p', 'Entdeckungsdaten konnten nicht geladen werden.', 'ofb-err'));
        return;
      }

      if (state.ort !== ort) {
        state.ort = ort;
        const ortName = ort === 'Kreis' ? 'Kreis Recklinghausen' : ort;
        state.geschichtenTitel.textContent = 'Einstiegsgeschichten · ' + ortName;

        // Beispiel-Chips für den gewählten Ort
        state.chips.replaceChildren(el('span', 'Zum Ausprobieren:'));
        for (const b of (d.data.beispiele?.[ort] || [])) {
          const btn = el('button', '', 'ent-chip');
          btn.type = 'button';
          btn.append(document.createTextNode(b.label), el('small', b.art));
          btn.onclick = () => {
            state.steuerung.setzen(b.q);
            state.eingabe.focus();
          };
          state.chips.append(btn);
        }

        // 4 datengetriebene Einstiegsgeschichten
        state.geschichten.replaceChildren();
        for (const g of (d.data.geschichten?.[ort] || [])) {
          const karte = el('article', '', 'ent-geschichte');
          karte.append(el('span', g.kategorie, 'ent-geschichte-kat'));
          const z = el('div', '', 'ent-geschichte-zahl');
          z.append(el('b', g.zahl), el('span', g.einheit));
          karte.append(z, el('h4', g.titel), el('p', g.text));
          const akt = el('div', '', 'ent-aktionen');
          if (g.aktion) {
            const a = el('a', g.aktion.label + ' →', 'ent-primaer');
            a.href = g.aktion.href;
            akt.append(a);
          }
          if (g.suche) {
            const sBtn = el('button', 'Direkt suchen: ' + g.suche);
            sBtn.type = 'button';
            sBtn.onclick = () => {
              state.steuerung.setzen(g.suche);
              state.eingabe.scrollIntoView({behavior: 'smooth', block: 'center'});
              state.eingabe.focus();
            };
            akt.append(sBtn);
          }
          karte.append(akt);
          state.geschichten.append(karte);
        }
      }

      if (state.eingabe.value.trim()) state.steuerung.aktualisieren();
    },
  });
})();
