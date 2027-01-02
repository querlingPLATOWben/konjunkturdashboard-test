"""
Konjunkturdashboard – automatischer Datenabruf (Startpaket)

Ruft die Zeitreihen ab, speichert sie als CSV-Dateien im Ordner "daten"
und erstellt eine Übersichtstabelle für Datawrapper.

    1. Rendite 10-jähriger Bundesanleihen  (Bundesbank-Schnittstelle, täglich)
    2. Inflation Deutschland (HVPI)        (Bundesbank-Schnittstelle, monatlich)
    3. ifo Geschäftserwartungen            (Excel-Datei vom ifo Institut, monatlich)
    4. Wöchentlicher Aktivitätsindex (WAI) (Bundesbank-Schnittstelle, wöchentlich)
    5. Kredite an Unternehmen              (Bundesbank-Schnittstelle, monatlich)
    6. Auftragseingang, Produktion, Einzelhandel, Arbeitslosenquote,
       Exporte in die USA und nach China    (Bundesbank-Schnittstelle, monatlich)
    7. Terminzins in einem Jahr, EZB-Einlagesatz (EZB-Schnittstelle, täglich)
    8. ZEW-Konjunkturerwartungen           (Excel-Datei vom ZEW, monatlich)

Neue Bundesbank-Reihe: unten in REIHEN einen Eintrag kopieren und anpassen,
danach die Reihe in konfig.js eintragen, damit der Kompass sie anzeigt.

Start im Terminal:   python abruf.py
"""

import io
import re
import sys
import datetime as dt
from pathlib import Path

import pandas as pd
import requests

# ---------------------------------------------------------------------------
# Einstellungen
# ---------------------------------------------------------------------------

ORDNER = Path(__file__).resolve().parent / "daten"
HEADERS = {"User-Agent": "Konjunkturdashboard-Test/0.1 (Lernprojekt)"}
TIMEOUT = 60  # Sekunden

BUNDESBANK_API = "https://api.statistiken.bundesbank.de/rest/data"
EZB_API = "https://data-api.ecb.europa.eu/service/data"
IFO_SEITE = "https://www.ifo.de/en/umfragen/time-series"
ZEW_DATEI = "https://ftp.zew.de/pub/zew-docs/div/konjunktur.xlsx"

# Jede Reihe ist ein Eintrag. Neue Reihen kommen einfach hier dazu.
# Den Schlüssel einer Bundesbank-Reihe findest du in der Zeitreihen-Datenbank
# der Bundesbank. Er besteht aus zwei Teilen: Aus "BBDE1.W.DE.Y.WAI..." wird
#   "flow": "BBDE1"   (alles vor dem ersten Punkt)
#   "key":  "W.DE.Y.WAI..."   (alles danach)
# "name" ist der Dateiname im Ordner daten (ohne .csv) – genau so muss er
# auch in konfig.js bei "datei" stehen.
# Optional: "umrechnung": "vorjahr" rechnet einen Index in die Veränderung
# gegenüber dem Vorjahr in Prozent um.
REIHEN = [
    {
        "name": "bund_10j",
        "titel": "Rendite 10-jährige Bundesanleihen",
        "einheit": "%",
        "quelle": "Deutsche Bundesbank",
        "typ": "bundesbank",
        "flow": "BBSIS",
        "key": "D.I.ZAR.ZI.EUR.S1311.B.A604.R10XX.R.A.A._Z._Z.A",
        "start": "2016-01-01",
    },
    {
        "name": "inflation",
        "titel": "Inflation Deutschland (HVPI)",
        "einheit": "% ggü. Vorjahr",
        "quelle": "Deutsche Bundesbank / Eurostat",
        "typ": "bundesbank",
        "flow": "BBDP1",
        "key": "M.DE.N.HVPI.C.A00000.VGJ.LV",
        "start": "2016-01",
    },
    {
        "name": "wai",
        "titel": "Wöchentlicher Aktivitätsindex",
        "einheit": "Index, langfristiger Durchschnitt = 0",
        "quelle": "Deutsche Bundesbank",
        "typ": "bundesbank",
        "flow": "BBDE1",
        "key": "W.DE.Y.WAI.A2N400000.A.N.R00.A",
        "start": "2016-01-01",
    },
    {
        "name": "kredite_unternehmen",
        "titel": "Kredite an Unternehmen",
        "einheit": "% ggü. Vorjahr",
        "quelle": "Deutsche Bundesbank",
        "typ": "bundesbank",
        "flow": "BBBS2",
        "key": "M.DB.Y.A.AT2B.A.J.U6.2240.Z01.Z",   # Index; wird unten in die Vorjahresrate umgerechnet
        "start": "2015-01",                          # ein Jahr früher, damit die Rate ab 2016 vorliegt
        "umrechnung": "vorjahr",
    },
    # --- Industrie und Außenhandel (Ursprungswerte: Statistisches Bundesamt) ---
    {
        "name": "auftragseingang",
        "titel": "Auftragseingang Industrie",
        "einheit": "Index 2021 = 100",
        "quelle": "Deutsche Bundesbank / Statistisches Bundesamt",
        "typ": "bundesbank",
        "flow": "BBDE1",
        "key": "M.DE.Y.AEA1.A2P300000.F.C.I21.A",
        "start": "2005-01",
    },
    {
        "name": "produktion",
        "titel": "Produktion in der Industrie",
        "einheit": "Index 2021 = 100",
        "quelle": "Deutsche Bundesbank / Statistisches Bundesamt",
        "typ": "bundesbank",
        "flow": "BBDE1",
        "key": "M.DE.Y.BAA1.A2P300000.G.C.I21.A",
        "start": "2005-01",
    },
    {
        "name": "exporte_usa",
        "titel": "Exporte in die USA",
        "einheit": "% ggü. Vorjahresmonat",
        "quelle": "Deutsche Bundesbank / Statistisches Bundesamt",
        "typ": "bundesbank",
        "flow": "BBDA1",
        "key": "M.DE.N.EX.S.A.US.A.V.ABA.A",    # Ursprungswerte; wird in die Vorjahresrate umgerechnet
        "start": "2015-01",
        "umrechnung": "vorjahr",
    },
    {
        "name": "exporte_china",
        "titel": "Exporte nach China",
        "einheit": "% ggü. Vorjahresmonat",
        "quelle": "Deutsche Bundesbank / Statistisches Bundesamt",
        "typ": "bundesbank",
        "flow": "BBDA1",
        "key": "M.DE.N.EX.S.A.CN.A.V.ABA.A",
        "start": "2015-01",
        "umrechnung": "vorjahr",
    },
    # --- Zinsen (EZB) ---
    {
        "name": "terminzins_1j",
        "titel": "Terminzins in einem Jahr",
        "einheit": "%",
        "quelle": "Europäische Zentralbank",
        "typ": "ezb",
        "flow": "YC",
        "key": "B.U2.EUR.4F.G_N_A.SV_C_YM.IF_1Y",
        "start": "2016-01-01",
    },
    {
        "name": "einlagesatz",
        "titel": "EZB-Einlagesatz",
        "einheit": "%",
        "quelle": "Europäische Zentralbank",
        "typ": "ezb",
        "flow": "FM",
        "key": "D.U2.EUR.4F.KR.DFR.LEV",
        "start": "2016-01-01",
    },
    # --- Arbeit und Konsum ---
    {
        "name": "arbeitslosenquote",
        "titel": "Arbeitslosenquote",
        "einheit": "%",
        "quelle": "Deutsche Bundesbank / Bundesagentur für Arbeit",
        "typ": "bundesbank",
        "flow": "BBDL1",
        "key": "M.DE.Y.UNE.UBA000.A0000.A01.D00.0.R00.A",
        "start": "2005-01",
    },
    {
        "name": "einzelhandel",
        "titel": "Einzelhandelsumsatz real",
        "einheit": "Index 2021 = 100",
        "quelle": "Deutsche Bundesbank / Statistisches Bundesamt",
        "typ": "bundesbank",
        "flow": "BBDE1",
        "key": "M.DE.Y.GUA1.N2G470000.A.C.I21.A",
        "start": "2005-01",
    },
    # --- ZEW (Excel-Datei) ---
    {
        "name": "zew_erwartungen",
        "titel": "ZEW-Konjunkturerwartungen",
        "einheit": "Saldo in Punkten",
        "quelle": "ZEW – Leibniz-Zentrum für Europäische Wirtschaftsforschung",
        "typ": "zew",
    },
    {
        "name": "ifo_erwartungen",
        "titel": "ifo Geschäftserwartungen",
        "einheit": "Index (2015 = 100)",
        "quelle": "ifo Institut",
        "typ": "ifo",
    },
]

MONATE = {  # englische und deutsche Monatsnamen
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12,
    "januar": 1, "februar": 2, "märz": 3, "maerz": 3, "mai": 5, "juni": 6, "juli": 7,
    "oktober": 10, "dezember": 12,
    "jan": 1, "feb": 2, "mär": 3, "mrz": 3, "mar": 3, "apr": 4, "jun": 6, "jul": 7, "aug": 8,
    "sep": 9, "sept": 9, "okt": 10, "oct": 10, "nov": 11, "dez": 12, "dec": 12,
}


# ---------------------------------------------------------------------------
# Quelle 1: Bundesbank (Schnittstelle, CSV)
# ---------------------------------------------------------------------------

def hole_bundesbank(reihe, basis=BUNDESBANK_API, format_="sdmx_csv"):
    url = f"{basis}/{reihe['flow']}/{reihe['key']}"
    params = {"format": format_, "startPeriod": reihe["start"]}
    antwort = requests.get(url, params=params, headers=HEADERS, timeout=TIMEOUT)
    if antwort.status_code == 404:
        raise ValueError("Reihe nicht gefunden (404). Stimmt der Schlüssel noch? "
                         f"Abgefragt wurde: {antwort.url}")
    antwort.raise_for_status()

    tabelle = pd.read_csv(io.StringIO(antwort.text), sep=None, engine="python")
    spalten = {str(s).strip().upper(): s for s in tabelle.columns}
    if "TIME_PERIOD" not in spalten or "OBS_VALUE" not in spalten:
        raise ValueError("Unerwartetes Format. Erste Spalten: "
                         f"{list(tabelle.columns)[:10]}\nErste Zeilen:\n{antwort.text[:500]}")

    df = tabelle[[spalten["TIME_PERIOD"], spalten["OBS_VALUE"]]].copy()
    df.columns = ["datum", "wert"]
    df["datum"] = df["datum"].astype(str).map(zeitpunkt)
    df["wert"] = pd.to_numeric(df["wert"].astype(str).str.replace(",", "."), errors="coerce")
    df = df.dropna()
    if df.empty:
        raise ValueError(f"Keine lesbaren Werte. Erste Zeilen der Antwort:\n{antwort.text[:500]}")
    if reihe.get("umrechnung") == "vorjahr":
        df = vorjahresrate(df)
    return df


def zeitpunkt(text):
    """Liest Zeitangaben wie '2026-12-30', '2026-12' oder Kalenderwochen wie '2026-W52'."""
    text = text.strip()
    m = re.match(r"^(\d{4})-W(\d{1,2})$", text)
    if m:  # Wochenwert: Datum des Sonntags, mit dem die Kalenderwoche endet
        return pd.Timestamp(dt.date.fromisocalendar(int(m.group(1)), int(m.group(2)), 7))
    return pd.to_datetime(text, errors="coerce")


def vorjahresrate(df):
    """Veränderung gegenüber dem gleichen Monat des Vorjahres in Prozent."""
    df = df.sort_values("datum")
    vorjahr = df.assign(datum=df["datum"] + pd.DateOffset(years=1)).rename(columns={"wert": "vorjahr"})
    df = df.merge(vorjahr, on="datum")
    df["wert"] = (df["wert"] / df["vorjahr"] - 1) * 100
    return df[["datum", "wert"]]


def hole_ezb(reihe):
    """EZB-Schnittstelle: gleiches Prinzip wie bei der Bundesbank, nur andere Adresse."""
    return hole_bundesbank(reihe, basis=EZB_API, format_="csvdata")


# ---------------------------------------------------------------------------
# Quelle 2: ifo Institut (Excel-Datei, Link ändert sich jeden Monat)
# ---------------------------------------------------------------------------

def finde_ifo_datei():
    """Sucht auf der ifo-Seite den aktuellen Download-Link und lädt die Datei."""
    seite = requests.get(IFO_SEITE, headers=HEADERS, timeout=TIMEOUT)
    seite.raise_for_status()
    # z. B. /en/download/ifo-business-climate-december-2026
    links = re.findall(r'href="([^"]*/download/ifo-business-climate-[a-z]+-\d{4})"', seite.text)
    if not links:
        raise ValueError("Kein Download-Link zum ifo Geschäftsklima auf der Seite gefunden.")
    link = links[0] if links[0].startswith("http") else "https://www.ifo.de" + links[0]

    datei = requests.get(link, headers=HEADERS, timeout=TIMEOUT)
    datei.raise_for_status()
    if datei.content[:2] == b"PK":  # Excel-Dateien beginnen mit "PK"
        return datei.content, link

    # Falls der Link erst auf eine Zwischenseite führt: dort den .xlsx-Link suchen
    xlsx = re.findall(r'href="([^"]+\.xlsx)"', datei.text)
    if not xlsx:
        raise ValueError(f"Unter {link} wurde keine Excel-Datei gefunden.")
    ziel = xlsx[0] if xlsx[0].startswith("http") else "https://www.ifo.de" + xlsx[0]
    datei = requests.get(ziel, headers=HEADERS, timeout=TIMEOUT)
    datei.raise_for_status()
    return datei.content, ziel


def monat(wert):
    """Macht aus 'January 2026', '01/2026', '2026-01' oder einem Datum einen Zeitpunkt."""
    if isinstance(wert, (pd.Timestamp, dt.datetime, dt.date)):
        return pd.Timestamp(wert).to_period("M").to_timestamp()
    if isinstance(wert, (int, float)) and not pd.isna(wert) and float(wert).is_integer() and 30000 <= wert <= 50000:
        return (pd.Timestamp("1899-12-30") + pd.Timedelta(days=int(wert))).to_period("M").to_timestamp()  # Excel-Datumszahl
    text = str(wert).strip().lower()
    m = re.match(r"^([a-zäöü]+)\.?[\s\-/']*(\d{4}|\d{2})$", text)  # 'January 2026', 'Dez 91', 'Dec-91'
    if m and m.group(1) in MONATE:
        jahr = int(m.group(2))
        jahr += 0 if jahr > 999 else (1900 if jahr > 50 else 2000)
        return pd.Timestamp(jahr, MONATE[m.group(1)], 1)
    m = re.match(r"^(\d{1,2})[/.](\d{4})$", text)
    if m:
        return pd.Timestamp(int(m.group(2)), int(m.group(1)), 1)
    m = re.match(r"^(\d{4})[-/m](\d{1,2})", text)
    if m:
        return pd.Timestamp(int(m.group(1)), int(m.group(2)), 1)
    return pd.NaT


def hole_ifo(reihe):
    inhalt, quelle = finde_ifo_datei()
    blaetter = pd.read_excel(io.BytesIO(inhalt), sheet_name=None, header=None)
    for name, roh in blaetter.items():
        for i in range(min(20, len(roh))):
            zeile = [str(v).lower() for v in roh.iloc[i].tolist()]
            spalten = [j for j, v in enumerate(zeile) if "expectation" in v or "erwartung" in v]
            if not spalten:
                continue
            daten = roh.iloc[i + 1:, [0, spalten[0]]].copy()
            daten.columns = ["datum", "wert"]
            daten["datum"] = daten["datum"].map(monat)
            daten["wert"] = pd.to_numeric(daten["wert"], errors="coerce")
            daten = daten.dropna()
            if len(daten) > 12:
                print(f"     ifo-Datei: {quelle}, Blatt '{name}', Spalte '{roh.iloc[i, spalten[0]]}'")
                return daten
    # Nichts gefunden: Aufbau der Datei ausgeben, damit wir den Leser anpassen können
    vorschau = "\n".join(f"Blatt '{n}':\n{r.head(8).to_string()}" for n, r in list(blaetter.items())[:3])
    raise ValueError(f"Spalte 'Erwartungen' nicht gefunden in {quelle}.\n{vorschau}")


# ---------------------------------------------------------------------------
# Quelle 3: ZEW (Excel-Datei mit den historischen Zeitreihen)
# ---------------------------------------------------------------------------

def hole_zew(reihe):
    """Sucht in der ZEW-Datei die Spalte mit den Konjunkturerwartungen für Deutschland."""
    antwort = requests.get(ZEW_DATEI, headers=HEADERS, timeout=TIMEOUT)
    antwort.raise_for_status()
    blaetter = pd.read_excel(io.BytesIO(antwort.content), sheet_name=None, header=None)
    bester = None
    for name, roh in blaetter.items():
        # Kopfzeilen je Spalte zu einem Text verbinden; leere Zellen überspringen
        kopf = roh.head(30).apply(lambda spalte: " ".join(str(x) for x in spalte if pd.notna(x)).lower())
        for j, text in kopf.items():
            text = f"{str(name).lower()} {text}"
            punkte = 0
            punkte += 2 if ("deutschland" in text or "germany" in text) else 0
            punkte += 2 if any(w in text for w in ("erwartung", "expectation", "sentiment")) else 0
            punkte -= 3 if any(w in text for w in ("lage", "situation", "current")) else 0
            punkte -= 3 if any(w in text for w in ("euro", "usa", "china", "japan", "great britain")) else 0
            if punkte < 2:
                continue
            for d in range(roh.shape[1]):  # erste Spalte, die sich als Datum lesen lässt
                daten = roh.iloc[:, [d, j]].copy()
                daten.columns = ["datum", "wert"]
                daten["datum"] = daten["datum"].map(monat)
                daten["wert"] = pd.to_numeric(daten["wert"], errors="coerce")
                daten = daten.dropna()
                daten = daten[daten["wert"].between(-100, 100)]
                if len(daten) > 24 and (bester is None or punkte > bester[0]):
                    bester = (punkte, name, j, daten)
                if len(daten) > 24:
                    break
    if bester is None:
        vorschau = "\n".join(f"Blatt '{n}':\n{r.head(8).to_string()}" for n, r in list(blaetter.items())[:3])
        raise ValueError(f"Spalte 'Konjunkturerwartungen Deutschland' nicht gefunden.\n{vorschau}")
    print(f"     ZEW-Datei: Blatt '{bester[1]}', Spalte {bester[2] + 1}")
    return bester[3]


# ---------------------------------------------------------------------------
# Ablauf
# ---------------------------------------------------------------------------

def main():
    ORDNER.mkdir(exist_ok=True)
    uebersicht, monatswerte, fehler = [], {}, []

    for reihe in REIHEN:
        try:
            holen = {"bundesbank": hole_bundesbank, "ezb": hole_ezb, "ifo": hole_ifo, "zew": hole_zew}[reihe["typ"]]
            df = holen(reihe)
            df = df.sort_values("datum").drop_duplicates("datum", keep="last")
            if df.empty:
                raise ValueError("Keine Werte erhalten.")

            # 1) Zeitreihe als CSV speichern (für Liniendiagramme)
            aus = df.copy()
            aus["datum"] = aus["datum"].dt.strftime("%Y-%m-%d")
            aus.columns = ["Datum", f"{reihe['titel']} ({reihe['einheit']})"]
            aus.to_csv(ORDNER / f"{reihe['name']}.csv", index=False)

            # 2) Werte für die Übersicht: aktuell und etwa einen Monat vorher
            letzte = df.iloc[-1]
            monatlich = df["datum"].diff().median() > pd.Timedelta(days=20)
            stand = letzte["datum"].strftime("%m/%Y" if monatlich else "%d.%m.%Y")
            frueher = df[df["datum"] <= letzte["datum"] - pd.Timedelta(days=28)]
            vorher = frueher.iloc[-1]["wert"] if len(frueher) else None
            uebersicht.append({
                "Indikator": reihe["titel"],
                "Einheit": reihe["einheit"],
                "Aktuell": round(letzte["wert"], 2),
                "Vormonat": None if vorher is None else round(vorher, 2),
                "Veränderung": None if vorher is None else round(letzte["wert"] - vorher, 2),
                "Stand": stand,
                "Quelle": reihe["quelle"],
            })
            monatswerte[reihe["titel"]] = df.set_index("datum")["wert"].resample("MS").mean()
            print(f"OK   {reihe['titel']}: {len(df)} Werte, zuletzt {letzte['wert']:.2f} "
                  f"(Stand {stand})")
        except Exception as e:  # eine fehlerhafte Quelle soll die anderen nicht stoppen
            fehler.append(reihe["titel"])
            print(f"FEHLER {reihe['titel']}: {e}")

    # 3) Übersichtstabelle mit den letzten 12 Monaten (für Datawrapper-Tabelle mit Verlaufslinie)
    if uebersicht:
        tabelle = pd.DataFrame(uebersicht)
        ende = max(s.index.max() for s in monatswerte.values())
        monate = pd.date_range(end=ende, periods=12, freq="MS")
        for m in monate:
            tabelle[m.strftime("%Y-%m")] = [
                round(monatswerte[t].get(m, float("nan")), 2) for t in tabelle["Indikator"]
            ]
        tabelle.to_csv(ORDNER / "uebersicht.csv", index=False)

    (ORDNER / "stand.txt").write_text(
        f"Letzter Abruf: {dt.datetime.now():%d.%m.%Y %H:%M}\n"
        f"Erfolgreich: {len(uebersicht)} von {len(REIHEN)}\n", encoding="utf-8")

    print(f"\nFertig: {len(uebersicht)} von {len(REIHEN)} Reihen aktualisiert. Dateien in: {ORDNER}")
    if fehler:
        print("Nicht aktualisiert: " + ", ".join(fehler))
        sys.exit(1)  # macht Fehler in GitHub sichtbar (rotes Kreuz + E-Mail)


if __name__ == "__main__":
    main()
