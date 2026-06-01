"""
policies.py

Scheduling-Policies für die Priorisierung von Ereignissen (Jobs) in der Simulation.

Dieses Modul kapselt die Priorisierungslogik für drei Strategien:

- FCFS (First-Come-First-Served)
- SPT  (Shortest Processing Time)
- LPT  (Longest Processing Time)

Die Funktionen erzeugen Priority-Tupel, die beispielsweise als
Sortierschlüssel in einem SimPy-PriorityStore oder bei
pandas.sort_values(...) verwendet werden.

Alle Schlüssel arbeiten mit:
- req : Anfragezeit REQ_TIME [min seit Tagesbeginn],
- srv : Bearbeitungsdauer SRV_MIN [min],
- seq : laufender Index/Tie-Breaker (stabile Ordnung innerhalb einer Policy).
"""

from typing import Callable, Tuple


def key_fcfs(req: int, srv: int, seq: int) -> tuple:
    """
    FCFS-Strategie (First-Come-First-Served).

    Flüge werden in der Reihenfolge ihrer Anfragezeit REQ_TIME bedient.
    Bei identischer Anfragezeit sorgt der Index seq für eine stabile
    Reihenfolge.

    Parameter
    ---------
    req : int
        Anfragezeit REQ_TIME in Minuten seit Tagesbeginn.
    srv : int
        Bearbeitungsdauer SRV_MIN in Minuten (wird bei FCFS nicht
        zur Priorisierung verwendet, bleibt aber Teil der Signatur).
    seq : int
        Laufender Index bzw. Tie-Breaker für eine stabile Sortierung.

    Rückgabe
    --------
    tuple
        Priority-Tupel (req, seq), das für Sortierungen bzw. in
        Priority-Strukturen verwendet werden kann.
    """
    return (int(req), int(seq))


def key_spt(req: int, srv: int, seq: int) -> tuple:
    """
    SPT-Strategie (Shortest Processing Time).

    Flüge mit kürzerer Bearbeitungsdauer SRV_MIN erhalten Vorrang.
    Bei gleicher Dauer entscheidet die Anfragezeit REQ_TIME und
    anschließend der Index seq.

    Parameter
    ---------
    req : int
        Anfragezeit REQ_TIME in Minuten seit Tagesbeginn.
    srv : int
        Bearbeitungsdauer SRV_MIN in Minuten; bestimmt die Priorität
        primär (kürzer = früher).
    seq : int
        Laufender Index bzw. Tie-Breaker innerhalb gleicher Dauer
        und Anfragezeit.

    Rückgabe
    --------
    tuple
        Priority-Tupel (srv, req, seq); kleinere Werte werden bei
        Sortierungen bevorzugt.
    """
    return (int(srv), int(req), int(seq))


def key_lpt(req: int, srv: int, seq: int) -> tuple:
    """
    LPT-Strategie (Longest Processing Time).

    Flüge mit längerer Bearbeitungsdauer SRV_MIN erhalten Vorrang.
    Der negative srv-Anteil sorgt für eine absteigende Sortierung
    nach der Dauer. Bei gleicher Dauer entscheidet REQ_TIME und
    anschließend der Index seq.

    Parameter
    ---------
    req : int
        Anfragezeit REQ_TIME in Minuten seit Tagesbeginn.
    srv : int
        Bearbeitungsdauer SRV_MIN in Minuten; bestimmt die Priorität
        primär (länger = früher).
    seq : int
        Laufender Index bzw. Tie-Breaker innerhalb gleicher Dauer
        und Anfragezeit.

    Rückgabe
    --------
    tuple
        Priority-Tupel (-srv, req, seq); durch das Minuszeichen werden
        größere Servicezeiten zuerst bedient.
    """
    return (-int(srv), int(req), int(seq))


def get_priority_key(policy: str) -> Callable[[int, int, int], Tuple[int, int, int]]:
    """
    Liefert die Priority-Funktion zur angegebenen Scheduling-Policy.

    Der Rückgabewert ist eine Funktionsreferenz, die aus (req, srv, seq)
    ein Priority-Tupel erzeugt. Damit kann der gleiche Dispatcher-Code
    für unterschiedliche Strategien (FCFS, SPT, LPT) verwendet werden.

    Parameter
    ---------
    policy : str
        Name der gewünschten Policy (Groß-/Kleinschreibung wird)
        intern vereinheitlicht):
        - "FCFS"
        - "SPT"
        - "LPT"

    Rückgabe
    --------
    Callable[[int, int, int], tuple]
        Priority-Funktion (key_fcfs, key_spt oder key_lpt) mit der
        Signatur f(req, srv, seq) -> tuple.

    Raises
    ------
    ValueError
        Falls ein unbekannter Policy-Name übergeben wird.
    """
    p = policy.upper()

    if p == "FCFS":
        return key_fcfs
    if p == "SPT":
        return key_spt
    if p == "LPT":
        return key_lpt

    raise ValueError(f"Unbekannte Policy: {policy}")
