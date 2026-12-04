"""Wie fühlt sich ein Sudoku für Menschen an? Messwerte für creator_heft.ipynb und book_data.py.

Alle Werte beziehen sich auf die Techniken, die bis zur Stufe `stufe` gelehrt wurden (LADDER[:stufe+1]):
Ein Leser in Lektion 3 kennt nur die letzte Lücke und den versteckten Einer im Block – was er sonst
noch füllen *könnte*, sieht er nicht. Grundidee nach Pelánek (arXiv 1403.7373): Wie viele Züge gerade
sichtbar sind, bestimmt die gefühlte Schwierigkeit stark.

    bewerte(puzzle, stufe)  -> dict mit allen Messwerten (oder None, falls mit dieser Stufe nicht lösbar)
    wohlfuehl(b, stufe)     -> eine Zahl: größer = fühlt sich leichter an
"""

import copy

import sudoku_engine as E
from heft_logik import _EINER, _fuellbare_felder

# Gewichte des Wohlfühlwerts (siehe wohlfuehl)
GEWICHT_DURSTSTRECKE = 1.5
GEWICHT_ENGPASS = 2.0
GEWICHT_STREICHKETTE = 1.5  # ab der zweiten Streichung in Folge
GEWICHT_FUNDSTELLEN = 1.0  # ab Stufe 5, höchstens MAX_FUNDSTELLEN_WERT zählen
GEWICHT_FREISCHALTUNG = 0.5  # ab Stufe 5, höchstens MAX_FREISCHALTUNG_WERT zählen
MAX_FUNDSTELLEN_WERT = 4
MAX_FREISCHALTUNG_WERT = 6

ANFANG = 25  # Schnitt über die ersten 25 Schritte (wie EARLY_STEPS in sudoku_engine)
SCHLUSSSPURT = 5  # die letzten Schritte zählen nicht als Engpass
DURST_GRENZE = 2  # ≤ 2 sichtbare Züge = man sucht lange
MAX_FUNDSTELLEN = 10


def _fundstellen(st, technik):
    """An wie vielen Stellen ist `technik` gerade anwendbar? Wendet sie auf einer Kopie an, bis sie nichts
    mehr findet (Näherung: eine Anwendung kann eine weitere erst möglich machen)."""
    kopie = copy.deepcopy(st)
    n = 0
    while n < MAX_FUNDSTELLEN and technik(kopie):
        n += 1
    return n


def bewerte(puzzle, stufe):
    """Löst Schritt für Schritt mit den Stufen 0..stufe und misst, wie es sich anfühlt.

    zuege          sofort füllbare Felder (gelehrte Einer) vor jedem Schritt
    schnitt25      Schnitt der ersten 25 Werte von zuege
    minimum        kleinster Wert vor dem Schlussspurt (Stufe ≥ 5: 0, sobald die Technik nötig ist)
    engpaesse      Schritte mit genau einem sichtbaren Zug (vor dem Schlussspurt)
    durststrecke   längste Folge von Schritten mit 1–2 sichtbaren Einern (vor dem Schlussspurt;
                   Streich-Schritte dazwischen unterbrechen sie nicht)
    streichkette   längste Folge von Streich-Schritten ohne sichtbaren Einer (nur ab Stufe 5 > 0):
                   so oft muss man hintereinander streichen, bevor wieder ein Einer kommt
    nutzungen      wie oft die Zieltechnik (Stufe `stufe`) gebraucht wird
    erste_nutzung  Anteil des Lösungswegs (0–1), an dem sie zum ersten Mal nötig ist
    fundstellen    ab Stufe 5: Stellen, an denen sie gerade anwendbar ist (Schnitt über alle Nutzungen)
    freischaltung  ab Stufe 5: Einer, die nach der Streichphase sichtbar werden (Schnitt über alle Nutzungen)
    luecken        leere Felder
    wohlfuehl      Gesamtwert, siehe wohlfuehl()
    """
    leiter = E.LADDER[: stufe + 1]
    keys = {k for k, *_ in leiter} & set(_EINER)
    ziel_key, ziel_fn = leiter[stufe][0], leiter[stufe][1]

    st = E.State(puzzle)
    zuege, nutzung_bei, fund = [], [], []
    while not st.solved():
        grid, cand = st.snapshot()
        zuege.append(len(_fuellbare_felder(grid, cand, keys)))
        for key, technik, *_ in leiter:
            if key == ziel_key and stufe >= 5:
                fund_jetzt = _fundstellen(st, technik)
            if technik(st):
                break
        else:
            return None
        if key == ziel_key:
            nutzung_bei.append(len(zuege) - 1)
            if stufe >= 5:
                fund.append(fund_jetzt)

    if not nutzung_bei:
        return None  # die Zieltechnik wird gar nicht gebraucht
    vor_schluss = zuege[:-SCHLUSSSPURT] or zuege[:1]
    anfang = zuege[:ANFANG]

    # Lohn der Technik: wie viele Einer sichtbar sind, sobald die Streichphase vorbei ist
    frei = []
    if stufe >= 5:
        for i in nutzung_bei:
            frei.append(next((z for z in zuege[i + 1 :] if z > 0), 0))

    # Durststrecke: nur Schritte, in denen Einer zu sehen sind. Schritte ohne sichtbaren Einer sind
    # Streich-Schritte (ab Stufe 5) und zählen extra als Streichkette.
    durst, lauf, kette, k_lauf = 0, 0, 0, 0
    for z in vor_schluss:
        if z == 0:
            k_lauf += 1
            kette = max(kette, k_lauf)
            continue
        k_lauf = 0
        lauf = lauf + 1 if z <= DURST_GRENZE else 0
        durst = max(durst, lauf)

    b = {
        "schnitt25": round(sum(anfang) / len(anfang), 2),
        "minimum": min(vor_schluss),
        "engpaesse": sum(z == 1 for z in vor_schluss),
        "durststrecke": durst,
        "streichkette": kette,
        "nutzungen": len(nutzung_bei),
        "erste_nutzung": round(nutzung_bei[0] / len(zuege), 2),
        "fundstellen": round(sum(fund) / len(fund), 1) if fund else None,
        "freischaltung": round(sum(frei) / len(frei), 1) if frei else None,
        "luecken": puzzle.count("0"),
        "zuege": zuege,
    }
    b["wohlfuehl"] = wohlfuehl(b, stufe)
    return b


def wohlfuehl(b, stufe):
    """Eine Zahl, größer = leichter zu finden:
    schnitt25 − 1,5·durststrecke − 2·engpaesse
    (+ ab Stufe 5: − 1,5·(Streichkette − 1) + 1·Fundstellen + 0,5·Freischaltung, die letzten zwei gedeckelt)."""
    w = b["schnitt25"] - GEWICHT_DURSTSTRECKE * b["durststrecke"] - GEWICHT_ENGPASS * b["engpaesse"]
    if stufe >= 5:
        w -= GEWICHT_STREICHKETTE * max(0, b["streichkette"] - 1)
        w += GEWICHT_FUNDSTELLEN * min(b["fundstellen"], MAX_FUNDSTELLEN_WERT)
        w += GEWICHT_FREISCHALTUNG * min(b["freischaltung"], MAX_FREISCHALTUNG_WERT)
    return round(w, 2)


def ohne_profil(b):
    """Die Messwerte ohne die lange Liste `zuege` (zum Speichern)."""
    return {k: v for k, v in b.items() if k != "zuege"}
