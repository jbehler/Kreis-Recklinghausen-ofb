#!/usr/bin/env python3
"""Setzt Entscheidung für einen WikiTree-Treffer: python entscheide.py <WikiTree_ID> J|N"""
import csv, os, sys
D = os.path.dirname(os.path.abspath(__file__)); f = os.path.join(D, "wikitree_treffer.csv")
r = list(csv.DictReader(open(f, encoding="utf-8-sig"), delimiter=";"))
wid, e = sys.argv[1], sys.argv[2].upper()
pid = next(z["PID"] for z in r if z["WikiTree_ID"] == wid)
for z in r:
    if z["WikiTree_ID"] == wid: z["Entscheidung"] = e
    elif e == "J" and z["PID"] == pid and not z["Entscheidung"]: z["Entscheidung"] = "N"
w = csv.DictWriter(open(f, "w", encoding="utf-8-sig", newline=""), fieldnames=list(r[0].keys()), delimiter=";"); w.writeheader(); w.writerows(r)
print(wid, e, pid)
