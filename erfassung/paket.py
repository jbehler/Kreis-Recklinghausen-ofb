"""Kirchenbuchpaket vorbereiten, einzelne Lesung prüfen oder übernehmen."""
import argparse
import re
import sys
from pathlib import Path

from auftrag import auftrag
from bestand import bereich, fertig, letzter, sichern, tabelle
from bilder import ausschnitte, original
from kurz import folge, grenzen, lesen

ROOT = Path(__file__).resolve().parents[1]
ORTE = {"datteln": "DAT", "waltrop": "WAL", "ahsen": "AHS", "oer": "OER", "horneburg": "HOR"}
ARTEN = {"Taufen": "taufen", "Heiraten": "heiraten", "Sterbefälle": "sterbefaelle"}


def auswahl(index, getan, anzahl):
    paket = []
    for i in sorted(index):
        if i not in getan:
            paket.append(i)
            if len(paket) == anzahl:
                break
    return paket


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ort", choices=ORTE)
    parser.add_argument("signatur")
    parser.add_argument("--anzahl", type=int, choices=range(1, 6))
    parser.add_argument("--bild", type=int, help="Einzelbild, auch für den Blindtest")
    parser.add_argument("--blind", action="store_true", help="Ohne Bestandszugriff oder Übernahme")
    parser.add_argument("--layout", choices=["text", "tabelle"])
    parser.add_argument("--nativ", action="store_true",
                        help="Ausschnitte in Originalauflösung unter tiles/erfassung_nativ/ (nur Blindtest)")
    parser.add_argument("--kontrolle", action="store_true", help="Bei --pruefen nur markierte Zeilen als Detailbilder vorbereiten")
    parser.add_argument("--luecke", help="Belegte Lücke trotz Nummernprüfung übernehmen, mit Quellenhinweis")
    gruppe = parser.add_mutually_exclusive_group()
    gruppe.add_argument("--detail", nargs=4, type=float, metavar=("X", "Y", "X2", "Y2"))
    gruppe.add_argument("--pruefen", type=Path)
    gruppe.add_argument("--speichern", type=Path)
    gruppe.add_argument("--status", action="store_true")
    args = parser.parse_args()
    sig = args.signatur
    if not re.fullmatch(r"KB\d{3}(_\d+)?|ZR\d{3}|LA\d{3}_\d", sig) or (args.ort == "horneburg" and sig.split("_")[0] == "KB014"):
        parser.error("Unzulässige Signatur")
    if (args.blind or args.detail or args.pruefen or args.speichern) and not args.bild:
        parser.error("--bild erforderlich")
    if args.speichern and (args.blind or args.ort == "horneburg"):
        parser.error("Keine Übernahme bei Blindtests oder im direkt gepflegten Horneburger Bestand")
    if args.nativ and not args.blind:
        parser.error("--nativ nur mit --blind")
    if args.kontrolle and not args.pruefen:
        parser.error("--kontrolle benötigt --pruefen")
    if args.luecke is not None and (not args.speichern or not args.luecke.strip() or "|" in args.luecke or "\n" in args.luecke):
        parser.error("--luecke benötigt --speichern und einen einzeiligen Quellenhinweis ohne |")
    kacheln = ROOT / "tiles" / ("erfassung_nativ" if args.nativ else "erfassung")
    ort = ROOT / args.ort
    buch = ORTE[args.ort] + "_" + sig
    scans = ort / "scans" / sig
    index = {int(r["pg"]): r for r in tabelle(scans / "index.csv")}
    if args.bild is not None and args.bild not in index:
        parser.error("Bild fehlt im Index")
    if args.ort == "horneburg":
        if not args.blind:
            parser.error("Horneburg nur mit --blind und --bild")
        art = "taufen"
        if not index[args.bild]["Label"].startswith("T"):
            parser.error("Horneburg nur für den Taufbuchtest")
    else:
        eintrag = next((r for r in tabelle(ort / "buecher.csv") if r["Signatur"] == sig), None)
        if not eintrag or eintrag["Art"] not in ARTEN:
            parser.error("Keine unterstützte Buchart")
        art = ARTEN[eintrag["Art"]]
    ordner = ort / "agenten"
    if args.ort in {"ahsen", "oer", "datteln"} and art != "taufen":
        ordner /= art
    anzahl = args.anzahl or (5 if buch in {"DAT_KB013", "DAT_KB022", "WAL_KB028", "WAL_KB026", "WAL_KB022_1", "AHS_KB015"} else 3)
    davor = None
    if args.blind:
        paket = [args.bild]
    else:
        getan = fertig(ordner / "fortschritt.txt", sig)
        teil = bereich(ordner, sig)
        if teil:
            print(f"{buch} Teilerfassung Bilder {teil[0]}–{teil[1]}" + (f" ({teil[2]})" if teil[2] else ""))
        offen = auswahl({i: r for i, r in index.items() if not teil or teil[0] <= i <= teil[1]}, getan, anzahl)
        if args.speichern and (not offen or args.bild != offen[0]):
            parser.error("Nur das erste offene Bild darf übernommen werden")
        paket = [args.bild] if args.bild else offen
        if not paket:
            print(f"{buch} fertig")
            return
        davor, datum = letzter(ort, art, sig, paket[0])
        print(buch, art, "Bilder", *paket, "zuletzt", datum or "–",
              "Nr. %d/%d" % davor if davor else "ohne bekannte Registernummer")
    if args.status:
        return
    pfad = args.pruefen or args.speichern
    if pfad:
        gelesen = lesen(pfad.read_text(encoding="utf-8-sig"), buch, args.bild, art)
        luecken = list(folge(gelesen.nummern, davor))
        print(len(gelesen.eintraege), "Einträge,", len(gelesen.sonstiges), "sonstige")
        for h in gelesen.hinweise + luecken:
            print(h)
        if args.kontrolle:
            test = f"{buch}_{args.bild:03d}"
            quelle = original(scans, index[args.bild], ROOT / "modelltest" / "bilder" / (test+".jpg") if args.blind else None)
            for r in gelesen.eintraege + gelesen.sonstiges:
                if r["ID"] and r["Ausschnitt"] and any(h.startswith(r["ID"]+" ") for h in gelesen.hinweise):
                    ziel = kacheln / test / r["ID"]
                    ausschnitte(quelle, ziel, False, list(map(float, r["Ausschnitt"].split())), originalgroesse=True)
                    print(ziel / "detail.jpg")
        if args.speichern:
            if luecken or gelesen.nummer_fehlt:
                if not args.luecke:
                    raise ValueError("Registernummern vor Übernahme klären. Belegte Ausnahme mit --luecke dokumentieren.")
                gelesen.sonstiges.append(dict(ID="", KB_Seite="", Art="Nummernprüfung",
                    Datum_Quelle="", Datum_ISO="", Unsicher="", Bemerkung=args.luecke, Ausschnitt=""))
            elif args.luecke:
                raise ValueError("Keine Nummernlücke festgestellt, Hinweis stattdessen unter ! erfassen")
            if not (scans / index[args.bild]["Datei"]).is_file():
                raise ValueError("Originalscan vor Übernahme laden")
            sichern(ort, ordner, art, sig, args.bild, index[args.bild]["Matricula_Link"], gelesen)
            print("Gespeichert und fertig gemeldet.")
        return
    if args.detail:
        grenzen(*args.detail)
    text = args.layout == "text" if args.layout else (
        buch in {"HOR_KB001_1", "HOR_KB002_1", "DAT_KB006", "DAT_KB007", "DAT_KB013",
                 "AHS_KB001", "AHS_KB003", "AHS_KB004", "AHS_KB005_1",
                 "OER_KB003_1", "OER_KB003_2", "OER_KB003_3"}
        or buch.startswith("OER_ZR")
        or (buch == "HOR_KB003" and paket[0] < 49))
    for bild in paket:
        test = f"{buch}_{bild:03d}"
        quelle = original(scans, index[bild], ROOT / "modelltest" / "bilder" / (test+".jpg") if args.blind else None)
        ziel = kacheln / test
        ausschnitte(quelle, ziel, text, args.detail, nativ=args.nativ)
        print(ziel, index[bild]["Matricula_Link"])
    if not args.detail:
        auftrag(buch, paket[0], art, text, args.blind)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as e:
        sys.exit(f"Fehler: {e}")
