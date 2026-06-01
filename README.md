# Umsetzung eines Simulators für Flughafenbewegungen zur Evaluierung der Performance verschiedener Scheduling-Algorithmen

Dieses Repository enthält das Projekt zu meiner Masterabschlussarbeit, die ich an der HAWK Hochschule für angewandte Wissenschaft und Kunst erstellt habe.
Ziel ist die Umsetzung eines ereignisdiskreten Simulators für Bewegungen auf der Flughafenoberfläche (Runways und Gates), um verschiedene Scheduling-Strategien (FCFS, SPT, LPT) auf Basis realer, aus BTS geladener Flugdaten zu vergleichen und zu analysieren.

Der Simulator wurde in Python unter Verwendung von SimPy implementiert und arbeitet deterministisch auf den realen BTS-Daten.

---

### Hinweis zum Projektumfang
Dieses Repository dient als Portfolio-Auszug meiner Masterarbeit. Fokussiert auf die wesentliche Logik, werden hier die Kernkomponenten der Simulation (`sim_core.py`) und der Scheduling-Algorithmen (`policies.py`) präsentiert.

---

## Verzeichnisstruktur des Gesamtprojekts

- `src/`
  - `airport_sim/`
    - `__init__.py` – Paketbeschreibung
    - `time_utils.py` – Umrechnung von Zeitstempeln (HHMM/„HH:MM“ ↔ Minuten)
    - `data_loading.py` – Einlesen und Vereinheitlichen der BTS-CSV-Dateien
    - `events_builder.py` – Aufbau der deterministischen Ereignisliste `events_df`
    - `sim_core.py` – Kern der SimPy-Simulation (Runway- und Gate-Prozesse)
    - `run_experiments.py` – Szenarien (Tages-/Monatsläufe) und Dispatcher-Logik
    - `policies.py` – Prioritätsschlüssel für FCFS, SPT und LPT
    - `kpi_utils.py` – Auswertung und Aggregation der Kennzahlen (KPIs)
    - `plots.py` – Plotfunktionen für Wartezeiten und Policy-Vergleiche (inkl. Speichern)
    - `results_io.py` – Speichern von Ergebnis-Tabellen als CSV (strukturierte Ablage)
    - `main.py` – Skript zum Starten einer vordefinierten Simulation
- `tests/`
  - Unit- und Pytest-Suiten (Einlesen der Daten, Projektion, Mini-Simulation usw.)
- `out/`
  - Ausgabeordner für CSV-Tabellen, Kennzahlen und Plots
- `README.md` (dieses Dokument)
