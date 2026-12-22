# Feedback-Formular einrichten

Das Formular `website/seite/feedback.html` sendet an ein Google Apps Script (`Code.gs`). Das Skript schreibt jede Meldung
in eine private Google-Tabelle und schickt dem Besitzer eine Mail (höchstens 20 je Tag). Es gibt bewusst kein Mail- oder
Namensfeld (Vorgabe Jörg 12/2026: keine personenbezogenen Daten sammeln). Mailadressen im Text entfernt das Skript vor dem Speichern.

## Einmalig einrichten
Die Beschriftungen im Google-Editor können leicht abweichen.

1. Neue Google-Tabelle anlegen, z. B. „OFB Feedback“, und **nicht** freigeben.
2. Dort Erweiterungen → Apps Script öffnen, den vorhandenen Inhalt durch `Code.gs` ersetzen und speichern.
3. Funktion `einrichten` ausführen und die Freigaben bestätigen (Tabelle, Mail senden, eigene Mailadresse).
   In der Tabelle muss danach das Blatt „Feedback“ mit einer Testzeile stehen, dazu kommt eine Mail.
4. Bereitstellen → Neue Bereitstellung → Web-App. Ausführen als: **Ich**. Zugriff: **Jeder** (auch ohne Anmeldung,
   nicht „Jeder mit Google-Konto“).
5. Die Adresse der Web-App (endet auf `/exec`) in `website/seite/js/feedback.js` bei `EMPFAENGER` eintragen.
   Sie ist öffentlich sichtbar und kein Geheimnis, die Tabelle bleibt trotzdem privat.
6. Seite lokal öffnen und eine Meldung absenden. Sie muss „Danke“ zeigen und in der Tabelle stehen.

Solange `EMPFAENGER` leer ist, bleibt der Absendeknopf gesperrt.

## Ändern
- Nach einer Änderung an `Code.gs` im Editor: Bereitstellungen verwalten → Bearbeiten → Neue Version. Eine **neue**
  Bereitstellung hätte eine andere Adresse.
- Neue Abschnitte der Website auch im Dropdown in `feedback.html` ergänzen. Der Wert (`value`) ist die ID des Abschnitts,
  damit der Link „Feedback“ den gerade geöffneten Bereich vorauswählt.

Doku: [Web-Apps](https://developers.google.com/apps-script/guides/web),
[Kontingente](https://developers.google.com/apps-script/guides/services/quotas),
[Release Notes](https://developers.google.com/apps-script/release-notes)
