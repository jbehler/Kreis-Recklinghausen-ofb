"""Kurzer Leseauftrag ohne Beispielzeilen aus dem Bestand."""
from kurz import schema

REGELN = {
    "taufen": "Taufdatum. Geburt, Stand, Ehelichkeit, Taufender und alle Randvermerke in Bemerkung. Namenlose Not- und Totgeburten unter !. Paten mit Zusätzen, weitere in Bemerkung.",
    "heiraten": "Traudatum. Herkunft, Eltern und Zeugen getrennt halten. Aufgebote, Dispens, weitere Zeugen und Vermerke in Bemerkung.",
    "sterbefaelle": "Tod und Begräbnis trennen. Ursache, Angehörige, Sakramente quellengetreu. Geburtsangaben, ärztliche Hilfe und Randvermerke in Bemerkung. Namenlose Totgeburten als Sterbefall: VN Wortlaut des Buches, NN vom Vater, Alter Todtgeboren, Bemerkung totgeboren. Andere namenlose Kinder ebenso, aber mit dem Alter des Buches und ohne den Vermerk totgeboren.",
}
BESONDERHEITEN = {
    "DAT_KB006": "Unnummeriert. Seitenwechsel und Fortsetzungen vermerken. Alle Taufen erfassen. Suchauftrag Peler/Behler und Nebenfunde laut ANLEITUNG_KB006.md beachten.",
    "DAT_KB013": "Latein, unnummeriert, je Bild zwei schmale Seiten. ANLEITUNG_KB013.md beachten, vor allem den Suchauftrag Johann Adolph Henrich Sindern (geb. um 1798) und alle Sindern-Nennungen.",
    "DAT_KB022": "Nummerierte namenlose Not-/Totgeburten mitzählen. Weber? und Höfner? laut Buchanleitung markieren.",
    "DAT_KB025": "datteln/agenten/heiraten/ANLEITUNG_KB025.md beachten. Aufgebote ohne Nummer sind eigene Zeilen, ID nach Position im Bild.",
    "WAL_KB028": "Auch namenlose Totgeburten zählen für Bildposition und Jahrgang. Begräbnisort festhalten. Kleine Daten beim Alter übernehmen.",
    "WAL_KB026": "1874 schließt an KB022_1 an. Wohnort-Abkürzungen beibehalten.",
    "AHS_KB015": "Zweizeilige Einträge, angeschnittene Paten und eingeschobene Blätter beachten. Dito bei Zwillingen vermerken.",
}


def auftrag(buch, bild, art, text, blind):
    print(f"#{buch}|{bild}|KB-Seite|0.00|1.00")
    print("|".join(schema(art)))
    print("!" + "|".join(schema("sonstiges")))
    print("Kopf bei Seitenwechsel wiederholen. Nr = Position im Bild, für unnummerierte Notiz leer. "
          "Datum_Quelle wörtlich, volle Daten JJJJMMTT, sonst JJJJ-MM, JJJJ oder ?. "
          "Ausschnitt = y-Anfang und Ende in Tausendsteln des Gesamtbilds, z. B. 150 250. "
          "Jede Zeile quellengetreu. Unsichere Wörter mit ?, Feldnamen in Unsicher. Kein | im Feldtext. "
          "Nr. x/Jahr aus dem Register in Bemerkung. Jahresabschlüsse, Leerbilder, Zettel unter !.")
    print(REGELN[art])
    if text:
        print("Fließtext L1–3, R1–3, y 0–370/330–700/660–1000. Im Kopf x 0.00|0.52 bzw. 0.48|1.00. "
              "Eodem = gleicher Tag. 7bris/8bris/9bris/Xbris = September bis Dezember.")
    else:
        print("Tabelle L1/R1 und L2/R2 paarweise, y 0–550/500–1000. "
              "Jahr, Monat, Wiederholungszeichen, Ränder und Fuß prüfen. Wiederholungen nur bei eindeutigem Bezug auflösen.")
    if not blind:
        print(BESONDERHEITEN.get(buch, "Spalten beim ersten Bild prüfen."))
        print("Buchanleitung und Querverweise beachten. Nach jedem Bild prüfen und sichern.")
