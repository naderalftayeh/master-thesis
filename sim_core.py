"""
airport_sim.sim_core

In diesem Modul liegt der Hauptteil der ereignisdiskreten Simulation.

Die Funktion log(env, msg) schreibt Ereignisse zusammen mit der
aktuellen SimPy-Zeit in ein Textlog (LOG_ROWS). Die Zeitdarstellung
erfolgt über to_day_hhmm(...), sodass die Minutenangaben als Uhrzeit
formatiert werden.

Die Prozessfunktion flugzeug(...) bildet eine einzelne Flugbewegung ab,
entweder einen Start oder eine Landung. Sie umfasst je nach Ereignistyp
(DEP/ARR) eine Runway-Phase und eine Gate- bzw. Taxi-Phase (ARR: Runway
→ Gate, DEP: Gate → Runway). In diesem Ablauf wird der Zugriff auf
Ressourcen wie Start- und Landebahnen (Runways) sowie Fluggastbrücken
(Gates) nachgebildet. Zusätzlich wird die Wartezeit jeder Flugbewegung
im kpi_log protokolliert.

Die Hilfsfunktion starter(...) stellt sicher, dass jede Flugbewegung
in der SimPy-Umgebung genau zu ihrer vorgesehenen Anforderungszeit
(REQ_TIME) gestartet wird.

Die Funktionen aus diesem Modul werden in den Szenarien und
in den Auswertungsbausteinen verwendet, um die ereignisdiskrete
Simulation auf Basis der realen BTS-Flugdaten auszuführen.
"""

from airport_sim.time_utils import to_day_hhmm


# KPI-Container 
kpi_log = []   # sammelt {"end": env.now, "wait": ..., "type": ...}
LOG_ROWS = []  # Textlog mit Zeitstempel und Nachricht


def log(env, msg):
    """
    Schreibt einen Logeintrag mit der aktuellen Simulationszeit.

    Nutzt env.now (SimPy-Zeit) und to_day_hhmm(...) zur Umrechnung in HH:MM.

    Parameter
    ---------
    env : simpy.Environment
        SimPy-Umgebung der laufenden Simulation.
    msg : str
        Textnachricht, die mit Zeitstempel protokolliert wird.
    """
    t = int(env.now)          # Simulationszeit seit Beginn [min]
    hhmm = to_day_hhmm(t)     # nutzt MIN_PER_DAY und min_to_hhmm intern

    print(f"[t={t:>6}] ({hhmm}) {msg}")
    LOG_ROWS.append({"t": t, "hhmm": hhmm, "msg": msg})
    

def flugzeug(env, name, srv_min, gate_srv_min, typ):
    """
    Simuliert eine reale Flugbewegung (Abflug oder Ankunft) mit einer Runway-Phase
    und einer nachgelagerten Gate-/Taxi-Phase.

    Parameter
    ---------
    env : simpy.Environment
        SimPy-Environment mit den benötigten Ressourcen.
    name : str
        Bezeichner im Log (z. B. 'Flugzeug_1').
    srv_min : int
        Bearbeitungsdauer der Runway-Phase [min].
    gate_srv_min : int
        Bearbeitungsdauer der Gate-/Taxi- bzw. Gate-Phase [min].
    typ : str
        Bewegungsart, 'DEP' (Abflug) oder 'ARR' (Ankunft).
    """
    wait_rwy = 0
    wait_gate = 0
    
    if str(typ).upper() == "ARR":
        ##############################################################
        # 1) Runway phase (ARR: Zuerst Landung)
        ##############################################################
        
        log(env, f"{name}: fordert Runway an")
        t_req_rwy = env.now     # Zeitpunkt des Wartestarts (Runway)
        
        # EINEN Runway-Token aus dem Store anfordern
        ev_rwy_id = env.free_runways.get()  # Event; dessen value ist die gewählte Bahn-ID
        rwy_id = yield ev_rwy_id

        # konkrete Runway passend zur ID aus env holen
        rwy = env.runways[rwy_id]

        # formaler Request auf die Runway-Ressource
        req_rwy = rwy.request()
        yield req_rwy

        # reale Runway-Wartezeit berechnen (bis Runway-Zuteilung)
        wait_rwy = env.now - t_req_rwy

        log(env, f"{name}: hat Runway{rwy_id} erhalten")

        # Runway-Phase
        yield env.timeout(int(srv_min))
        log(env, f"{name}: Runway-Phase fertig → Runway{rwy_id} frei")

        # Runway freigeben: Resource + Token zurück in den Pool
        rwy.release(req_rwy)
        env.free_runways.put(rwy_id)
        
        #############################################################
        # 2) Gate Phase (ARR: Danach Parken)
        #############################################################
        
        log(env, f"{name}: fordert Gate an")
        t_req_gate = env.now  # Zeitpunkt des Wartestarts (Gate)

        # EINEN Gate-Token aus dem Store anfordern
        ev_gate_id = env.free_gates.get()  # Event; dessen value ist die gewählte Gate-ID
        gate_id = yield ev_gate_id

        # konkrete Gate-Ressource passend zur ID aus env holen
        gres = env.gates[gate_id]

        # formaler Request auf die Gate-Ressource
        req_gate = gres.request()
        yield req_gate

        # reale Gate-Wartezeit berechnen (bis Gate-Zuteilung)
        wait_gate = env.now - t_req_gate

        log(env, f"{name}: hat Gate{gate_id} erhalten")

        # Gate-/Taxi-Phase
        if int(gate_srv_min) > 0:
            yield env.timeout(int(gate_srv_min))

        log(env, f"{name}: Gate-Phase fertig → Gate{gate_id} frei")

        # Gate freigeben: Resource + Token zurück in den Pool
        gres.release(req_gate)
        env.free_gates.put(gate_id)
    
    else: 
        # Abflug (DEP): umgekehrt
        #############################################################
        # 1) Gate Phase (DEP: Zuerst Boarding am Gate)
        #############################################################
        
        log(env, f"{name}: fordert Gate an")
        t_req_gate = env.now  # Zeitpunkt des Wartestarts (Gate)

        # EINEN Gate-Token aus dem Store anfordern
        ev_gate_id = env.free_gates.get()  # Event; dessen value ist die gewählte Gate-ID
        gate_id = yield ev_gate_id

        # konkrete Gate-Ressource passend zur ID aus env holen
        gres = env.gates[gate_id]

        # formaler Request auf die Gate-Ressource
        req_gate = gres.request()
        yield req_gate

        # reale Gate-Wartezeit berechnen (bis Gate-Zuteilung)
        wait_gate = env.now - t_req_gate

        log(env, f"{name}: hat Gate{gate_id} erhalten")

        # Gate-/Taxi-Phase
        if int(gate_srv_min) > 0:
            yield env.timeout(int(gate_srv_min))

        log(env, f"{name}: Gate-Phase fertig → Gate{gate_id} frei")

        # Gate freigeben: Resource + Token zurück in den Pool
        gres.release(req_gate)
        env.free_gates.put(gate_id)

        ##############################################################
        # 2) Runway phase (DEP: Danach Start)
        ##############################################################
        
        log(env, f"{name}: fordert Runway an")
        t_req_rwy = env.now     # Zeitpunkt des Wartestarts (Runway)
        
        # EINEN Runway-Token aus dem Store anfordern
        ev_rwy_id = env.free_runways.get()  # Event; dessen value ist die gewählte Bahn-ID
        rwy_id = yield ev_rwy_id

        # konkrete Runway passend zur ID aus env holen
        rwy = env.runways[rwy_id]

        # formaler Request auf die Runway-Ressource
        req_rwy = rwy.request()
        yield req_rwy

        # reale Runway-Wartezeit berechnen (bis Runway-Zuteilung)
        wait_rwy = env.now - t_req_rwy

        log(env, f"{name}: hat Runway{rwy_id} erhalten")

        # Runway-Phase
        yield env.timeout(int(srv_min))
        log(env, f"{name}: Runway-Phase fertig → Runway{rwy_id} frei")

        # Runway freigeben: Resource + Token zurück in den Pool
        rwy.release(req_rwy)
        env.free_runways.put(rwy_id)

    # 3) KPI ins Log 
    kpi_log.append({
        "end":  int(env.now),
        "wait": int(wait_rwy + wait_gate),
        "type": typ,
    })
    

def starter(env, name, req_time, srv_rwy_min, srv_gate_min, typ):
    """
    Startprozess: wartet bis zur vorgegebenen Anfragezeit (REQ_TIME)
    und stößt anschließend die eigentliche Flugbewegung an.

    Parameter
    ---------
    env : simpy.Environment
        SimPy-Environment mit den benötigten Ressourcen.
    name : str
        Bezeichner im Log (z. B. 'Flugzeug_1').
    req_time : int
        Zeitpunkt der Runway-Anforderung [min].
    srv_rwy_min : int
        Bearbeitungsdauer der Runway-Phase [min].
    srv_gate_min : int
        Bearbeitungsdauer der Gate-/Taxi-Phase [min].
    typ : str
        Bewegungsart, 'DEP' (Abflug) oder 'ARR' (Ankunft).
    """
    # bis zur realen Anfragezeit warten
    yield env.timeout(int(req_time))

    # Flugprozess mit getrennten Dauern für Runway und Gate starten
    yield env.process(
        flugzeug(
            env,
            name,
            srv_min=int(srv_rwy_min),        # Runway-Phase
            gate_srv_min=int(srv_gate_min),  # Gate-/Taxi-Phase
            typ=typ,
        )
    )
