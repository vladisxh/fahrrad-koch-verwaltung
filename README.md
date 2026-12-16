# Fahrrad Koch GmbH – Kunden-, Artikel- und Bestellverwaltung

## Projektbeschreibung
Diese Desktop-Anwendung wurde zur digitalen Verwaltung von **Kunden**, **Artikeln** und **Bestellungen** für die **Fahrrad Koch GmbH** entwickelt. Alle Daten werden dauerhaft in einer lokalen **SQLite-Datenbank** (`fahrrad_koch.db`) mit Primär- und Fremdschlüsseln gespeichert. Beim ersten Start wird automatisch eine realistische Testdatenbasis (Kunden, Fahrräder, Zubehör und Beispielbestellungen) angelegt, sofern die Datenbank noch leer ist.

Der Quellcode ist vollständig in **Python** nach objektorientierten Prinzipien (Klassen, Objekte, Attribute, Methoden) sowie mit englischen Bezeichnern und Kommentaren strukturiert. Die grafische Benutzeroberfläche nutzt ein schlichtes, einheitliches **Dark-Design** und ist selbsterklärend auf **Deutsch** gestaltet. Alle Tabellen lassen sich per Klick auf die Spaltenüberschriften sortieren.

---

## Funktionsumfang

### 1. Übersicht (Dashboard)
- Live-Kennzahlen zu registrierten Kunden, Artikeln, Bestellungen und Gesamtumsatz (ohne stornierte Bestellungen)
- Automatische Warnliste für Artikel mit niedrigem Lagerbestand (`<= 5 Stück`)
- Anzeige der aktuellsten Bestellungen

### 2. Kundenverwaltung
- Kunden anlegen, anzeigen, suchen, bearbeiten und löschen
- Felder: Kundennummer, Vorname, Nachname, Anschrift, E-Mail-Adresse, Telefonnummer
- Eingabevalidierung (z. B. Pflichtfelder, E-Mail- und Telefonprüfung) sowie Schutz vor dem Löschen von Kunden mit bestehenden Bestellungen
- Sicherheitsabfrage vor dem Löschen

### 3. Artikelverwaltung
- Artikel anlegen, anzeigen, suchen, bearbeiten und löschen
- Felder: Artikelnummer, Artikelbezeichnung, Artikelbeschreibung, Einzelpreis, Lagerbestand
- Farbliche Hervorhebung von Artikeln mit niedrigem Lagerbestand
- Validierung von Preisen (akzeptiert `,` und `.`) und Beständen

### 4. Bestellverwaltung
- Bestellungen erstellen, anzeigen, suchen, bearbeiten und löschen
- Zuordnung eines Kunden sowie beliebig vieler Artikel mit unterschiedlichen Bestellmengen (inkl. direkter `+1` / `-1` Mengenanpassung im Bestelleditor)
- Automatische Berechnung der Zwischensummen und des Gesamtpreises (live im Editor und in der Datenbank)
- **Automatische Lagerbestandsprüfung und -aktualisierung**: Beim Anlegen, Ändern, Stornieren oder Löschen einer Bestellung wird der Artikelbestand automatisch geprüft und angepasst

---

## Projektstruktur

```text
SchulProjekt/
├── main.py              # Einstiegspunkt der Anwendung
├── models.py            # Datenklassen (Customer, Article, OrderItem, Order)
├── database.py          # SQLite-Datenbankmanager und parametrisierte SQL-Abfragen
├── validators.py        # Eingabevalidierung und Währungsformatierung
├── seed_data.py         # Fiktive Beispieldaten für Fahrrad Koch GmbH
├── test_app.py          # Automatisierte Unit-Tests für Logik und Datenbank
├── fahrrad_koch.db      # SQLite-Datenbank mit Beispieldaten
├── requirements.txt     # Benötigte Python-Bibliotheken
└── ui/
    ├── __init__.py
    ├── app.py           # Hauptfenster und Seitennavigation
    ├── components.py    # Wiederverwendbare UI-Komponenten (Tabelle, Suchleiste, Karten)
    ├── dashboard_view.py# Übersichtsseite mit Kennzahlen und Lagerwarnungen
    ├── customer_view.py # Kundenverwaltung
    ├── article_view.py  # Artikelverwaltung
    └── order_view.py    # Bestellverwaltung und Bestelleditor-Dialog
```

---

## Installationsanleitung

### Voraussetzungen
- **Python 3.10 oder neuer** (getestet mit Python 3.11) inkl. `tkinter`

### Schritt 1: Repository klonen oder herunterladen
```bash
git clone https://github.com/vladisxh/fahrrad-koch-verwaltung.git
cd fahrrad-koch-verwaltung
```

### Schritt 2: Virtuelle Umgebung erstellen (empfohlen)
**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows (PowerShell / CMD):**
```bash
python -m venv .venv
.venv\Scripts\activate
```

### Schritt 3: Abhängigkeiten installieren
```bash
pip install -r requirements.txt
```

---

## Anleitung zum Starten der Anwendung

Bei aktivierter virtueller Umgebung:
```bash
python main.py
```

### Tests ausführen (optional)
```bash
python -m unittest test_app.py -v
```

---

## Verwendete Technologien
- **Programmiersprache:** Python 3.11
- **GUI-Bibliothek:** CustomTkinter (`customtkinter`) & `tkinter` / `ttk.Treeview`
- **Datenbank:** SQLite (`sqlite3` aus der Python-Standardbibliothek)
- **Tests:** `unittest` (Python-Standardbibliothek)
- **Versionsverwaltung:** Git & GitHub

---

## Verwendete KI-Werkzeuge
Bei der Planung, Strukturierung, Implementierung, Fehlersuche und Dokumentation dieses Projekts wurde KI-Unterstützung eingesetzt:
- **Antigravity (Google Gemini)** – Unterstützung bei Architekturplanung, Quellcode-Erstellung, UI-Design, Testfällen und Dokumentation.

Der gesamte generierte Quellcode wurde überprüft, getestet und an die Projektanforderungen angepasst.
