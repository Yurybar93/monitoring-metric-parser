# Metric Parser Challenge

## Übersicht

Dieses Projekt implementiert einen Parser für Monitoring-Daten im Kontext der aduno®-Plattform.

Der Parser liest Rohmetriken ein, validiert und normalisiert die Daten, ergänzt sie um interne Identifier (`aduno_id`), prüft Schwellwerte zur Alert-Generierung und erzeugt eine strukturierte JSON-Ausgabe.

---

## Anforderungen

* Python 3.12 oder höher
* pip

Abhängigkeiten installieren:

```bash
pip install -r requirements.txt
```

---

## Ausführung

Das Programm kann aus dem Projektverzeichnis gestartet werden:

```bash
python -m src.main
```

Die Ausgabe wird als `output.json` im Projektverzeichnis gespeichert.

---

## Tests

Tests werden mit pytest ausgeführt:

```bash
pytest -v
```

---

## Projektstruktur

```
metric-parser-challenge/
├── src/
│   ├── main.py
│   ├── metric_parser.py
│   ├── alerts.py
│   ├── models.py
│   └── utils.py
├── data/
│   ├── metrics_raw.json
│   └── host_mapping.json
├── tests/
│   └── test_parser.py
├── requirements.txt
└── README.md
```

---

## Funktionalität

Der Parser führt folgende Schritte aus:

1. Validierung der Eingabedaten

   * Hostname darf nicht leer sein
   * `metric_type` muss bekannt sein

2. Normalisierung der Werte

   * Numerische Strings werden in `int` oder `float` konvertiert
   * Ungültige Werte werden als Fehler protokolliert
   * Byte-Werte werden zusätzlich in ein menschenlesbares Format umgerechnet

3. Zuordnung der aduno_id

   * Mapping über `host_mapping.json`
   * Fallback-ID für unbekannte Hosts

4. Alert-Generierung

   * CPU, Memory, Temperatur, Disk und Netzwerk werden gegen definierte Schwellwerte geprüft

5. Strukturierte Ausgabe

   * Verarbeitete Metriken
   * Fehlerliste
   * Generierte Alerts
   * Zusammenfassung

---

## Designentscheidungen

* Klare Trennung der Verantwortlichkeiten:

  * `metric_parser.py` enthält die Kernlogik
  * `alerts.py` kapselt die Alert-Regeln
  * `main.py` dient als Einstiegspunkt

* Fehler werden feldbasiert behandelt:
  Ungültige Werte führen nicht zum Abbruch der gesamten Metrik, sondern werden isoliert protokolliert.

* Verwendung von Pydantic zur Validierung und Typisierung.

---

## Anmerkungen

Das Projekt fokussiert sich auf eine klare, testbare Struktur und robuste Verarbeitung fehlerhafter Eingabedaten.
Alle Kernanforderungen der Aufgabenstellung wurden umgesetzt, inklusive Unit-Tests für zentrale und Randfälle.
