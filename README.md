# Konjunkturdashboard – Startpaket

Dieses Paket ruft drei Konjunkturdaten automatisch ab, speichert sie als CSV-Dateien und macht sie für Datawrapper-Grafiken nutzbar, die sich jeden Tag von selbst aktualisieren.

| Reihe | Quelle | Weg |
| --- | --- | --- |
| Rendite 10-jähriger Bundesanleihen | Deutsche Bundesbank | Schnittstelle, täglich |
| Inflation Deutschland (HVPI) | Deutsche Bundesbank / Eurostat | Schnittstelle, monatlich |
| ifo Geschäftserwartungen | ifo Institut | Excel-Datei, monatlich |

**Was im Paket steckt:**

- `abruf.py` – das Skript, das die Daten holt
- `requirements.txt` – die Python-Pakete, die das Skript braucht
- `zeitplan-fuer-github.yml` – der Zeitplan für GitHub (jeden Morgen um 6:17 Uhr); dieselbe Datei liegt auch im versteckten Ordner `.github/workflows/`
- `daten/` – hier landen die Ergebnisse

**Das Ziel nach diesen Schritten:** ein Link zu einer Grafik, die sich jeden Tag selbst aktualisiert, ohne dass du etwas tun musst.

Plane für Schritt 1 bis 3 etwa eine Stunde ein, für Schritt 4 bis 6 noch einmal eine bis zwei Stunden.

---

## Schritt 1: Python einrichten (einmalig)

1. Lade Python 3.12 oder neuer von **python.org/downloads** herunter und installiere es.
   - **Windows:** Setze im ersten Fenster des Installers unbedingt den Haken bei **„Add python.exe to PATH“**.
   - **Mac:** Einfach installieren.
2. Entpacke dieses Paket an einen Ort, den du wiederfindest, z. B. `Dokumente/konjunkturdashboard-startpaket`.
3. Öffne ein Terminal in diesem Ordner:
   - **Windows:** Ordner im Explorer öffnen, oben in die Adresszeile `cmd` tippen, Enter.
   - **Mac:** Programm „Terminal“ öffnen, `cd ` eintippen (mit Leerzeichen), den Ordner ins Fenster ziehen, Enter.
4. Richte eine eigene Python-Umgebung ein und installiere die Pakete. Gib die Zeilen nacheinander ein:

   **Windows:**
   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

   **Mac:**
   ```
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

   Vorne in der Zeile steht jetzt `(.venv)`. Das heißt: Die Umgebung ist aktiv. Wenn du das Terminal später neu öffnest, musst du nur die zweite Zeile (`activate`) wiederholen.

## Schritt 2: Erster Testlauf auf deinem Rechner

```
python abruf.py
```

So sieht es aus, wenn alles klappt:

```
OK   Rendite 10-jährige Bundesanleihen: 2700 Werte, zuletzt 2.80 (Stand 22.12.2026)
OK   Inflation Deutschland (HVPI): 130 Werte, zuletzt 2.40 (Stand 11/2026)
     ifo-Datei: https://www.ifo.de/..., Blatt '...', Spalte '...'
OK   ifo Geschäftserwartungen: 260 Werte, zuletzt 89.50 (Stand 12/2026)

Fertig: 3 von 3 Reihen aktualisiert.
```

(Die Zahlen hier sind nur ein Beispiel.)

**Wenn irgendwo FEHLER steht:** Kopiere die komplette Ausgabe aus dem Terminal in den Chat mit Claude. Das Skript ist so gebaut, dass es bei Problemen genau sagt, was es bekommen hat. Damit lässt sich der Fehler meist in einem Schritt beheben. Besonders bei der ifo-Datei ist das gut möglich, weil ihr Aufbau vorab nicht bekannt war.

## Schritt 3: Ergebnis ansehen

Im Ordner `daten` liegen jetzt:

- `bund_10j.csv`, `inflation.csv`, `ifo_erwartungen.csv` – die kompletten Zeitreihen, je eine Datei pro Indikator (für Liniendiagramme)
- `uebersicht.csv` – eine Zeile pro Indikator mit aktuellem Wert, Vormonat, Veränderung, Stand, Quelle und den Werten der letzten 12 Monate (für eine Tabelle mit kleinen Verlaufslinien)
- `stand.txt` – wann zuletzt abgerufen wurde

Die Dateien kannst du mit Excel öffnen. Dezimalzahlen stehen mit Punkt drin, das ist für Datawrapper richtig so.

## Schritt 4: Auf GitHub hochladen

GitHub speichert das Projekt im Netz und führt das Skript jeden Morgen automatisch aus. Das ist kostenlos.

1. Lege ein Konto auf **github.com** an.
2. Klicke oben rechts auf **+** → **New repository**.
   - Name: `konjunkturdashboard-test`
   - Sichtbarkeit: **Public**. Das ist nötig, damit Datawrapper die Dateien lesen kann. Unkritisch, weil alle Daten ohnehin öffentlich sind.
   - **Create repository** klicken.
3. Auf der leeren Projektseite: **uploading an existing file** anklicken und diese Dateien hineinziehen:
   `abruf.py`, `requirements.txt`, `README.md` und den Ordner `daten` mit den Dateien aus deinem Testlauf.
   Den Ordner `.venv` **nicht** hochladen. Dann **Commit changes** klicken.
4. Die Zeitplan-Datei legst du direkt auf GitHub an, weil Ordner mit Punkt am Anfang beim Hochladen oft übersprungen werden:
   - **Add file** → **Create new file**
   - Als Dateiname genau eintippen: `.github/workflows/datenabruf.yml`
     (Bei jedem `/` legt GitHub automatisch einen Ordner an.)
   - Den Inhalt der Datei `zeitplan-fuer-github.yml` aus diesem Paket hineinkopieren (mit einem Texteditor öffnen, alles markieren, kopieren).
   - **Commit changes** klicken.

## Schritt 5: Automatischen Abruf testen

1. Im Projekt oben auf **Actions** klicken. Falls GitHub fragt, ob Workflows aktiviert werden sollen: bestätigen.
2. Links **Daten abrufen** wählen, rechts **Run workflow** → **Run workflow**.
3. Nach etwa einer Minute erscheint ein grüner Haken. Im Ordner `daten` steht dann ein neuer Eintrag „Daten aktualisiert“ (falls sich Werte geändert haben).

Ab jetzt läuft das jeden Morgen von allein.

**Wenn es rot wird:** Auf den Lauf klicken, dann auf den roten Schritt. Die Ausgabe dort in den Chat mit Claude kopieren.

- Scheitert der Schritt **„Neue Daten speichern“** mit einer Meldung zu „permission“: Unter **Settings** → **Actions** → **General** → **Workflow permissions** die Option **Read and write permissions** wählen und speichern.
- Schlägt ein Abruf fehl, schickt GitHub dir automatisch eine E-Mail. So merkst du, wenn eine Quelle sich ändert.

## Schritt 6: Grafik in Datawrapper

1. Lege ein kostenloses Konto auf **datawrapper.de** an.
2. Hol dir den Link zur Datei: Auf GitHub `daten/ifo_erwartungen.csv` öffnen, oben rechts auf **Raw** klicken und die Adresse aus der Browserzeile kopieren. Sie beginnt mit `https://raw.githubusercontent.com/...`.
3. In Datawrapper: **Neu** → **Diagramm** → im ersten Schritt **Externen Datensatz verknüpfen** (Link external dataset) wählen.
4. Den Raw-Link einfügen und die Option **Datawrapper-Server verwenden** (Use Datawrapper server) wählen.
5. Als Diagrammtyp **Linien** wählen. Unter **Beschriften** (Annotate) Titel und Quelle eintragen, z. B. „Quelle: ifo Institut“.
6. **Veröffentlichen**. Du bekommst einen Link und einen Einbettungscode. Den Einbettungscode fügst du später in WordPress ein.

**Tabelle mit Verlaufslinien testen:** Gleich vorgehen, aber mit `daten/uebersicht.csv` und dem Typ **Tabelle**. In den Tabelleneinstellungen die zwölf Monatsspalten (`2026-01` usw.) markieren und **Ausgewählte Spalten als kleine Diagramme anzeigen** wählen. Die Monatsspalten verschieben sich jeden Monat. Ob Datawrapper das bei automatischen Updates sauber mitmacht, ist genau der Punkt, den wir hier testen wollen.

## Wie geht es weiter?

- **Weitere Reihen:** In `abruf.py` oben unter `REIHEN` einen Eintrag ergänzen. Für weitere Bundesbank-Reihen genügt der Schlüssel der Reihe. Für Destatis und ZEW kommt noch je eine eigene Abruf-Funktion dazu.
- **Datenstand:** Bundesbank-Renditen kommen täglich, die Inflation etwa zur Monatsmitte, das ifo-Geschäftsklima meist in der vierten Woche eines Monats.
- **Später bei PLATOW:** Dieses Projekt läuft auf deinem privaten Konto und ist zum Üben gedacht. Für den echten Betrieb sollten Datawrapper und der automatische Abruf auf Konten von PLATOW laufen. Wo genau, klären wir mit Tim und der IT.

## Häufige Probleme

| Meldung | Lösung |
| --- | --- |
| `python` wird nicht gefunden (Windows) | Python neu installieren und den Haken bei „Add python.exe to PATH“ setzen. |
| `ModuleNotFoundError: No module named 'pandas'` | Die Umgebung ist nicht aktiv: `activate`-Zeile aus Schritt 1 wiederholen, dann `pip install -r requirements.txt`. |
| `Reihe nicht gefunden (404)` bei der Bundesbank | Der Schlüssel der Reihe hat sich geändert. In der Zeitreihen-Datenbank der Bundesbank die Reihe suchen und den neuen Schlüssel oben in `abruf.py` eintragen. |
| `Spalte 'Erwartungen' nicht gefunden` | Die ifo-Datei ist anders aufgebaut als erwartet. Die komplette Ausgabe an Claude schicken. Das Skript zeigt den Aufbau der Datei gleich mit an. |
| Fehler mit `SSL` oder `certificate` | Häufig im Firmennetz. Auf dem privaten Rechner zu Hause sollte es funktionieren. |
