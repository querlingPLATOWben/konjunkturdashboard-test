/* =========================================================================
   PLATOW KONJUNKTURKOMPASS – EINSTELLUNGEN

   Hier pflegt die Redaktion alle Texte, Ereignisse und Indikatoren.
   Die Datei index.html muss dafür nicht angefasst werden.

   Drei Regeln, dann kann nichts schiefgehen:
   1. Texte stehen immer zwischen geraden Anführungszeichen: "so".
      Innerhalb eines Textes keine geraden " verwenden – deutsche „…“ sind erlaubt.
   2. Nach jedem Eintrag steht ein Komma (auch nach der schließenden Klammer }).
   3. Datumsangaben immer als "JJJJ-MM-TT", also z. B. "2027-01-02".

   Hat sich doch ein Fehler eingeschlichen, zeigt der Kompass statt der Daten
   einen Hinweis mit der Zeilennummer, in der das Problem liegt.
   ========================================================================= */

window.KONFIG = {

  /* ---------- Texte der Startseite ---------- */
  titel: "PLATOW Konjunkturkompass",
  kurztitel: "Konjunkturkompass",
  einleitung: "Zwölf Indikatoren, vier Fragen, eine Einordnung: Der PLATOW Konjunkturkompass zeigt, wohin sich die deutsche Wirtschaft bewegt. Die Daten kommen direkt von Bundesbank, ifo Institut und weiteren Quellen, werden täglich automatisch abgerufen und von der PLATOW-Redaktion eingeordnet.",
  artikelText: "aktuellen Konjunkturanalysen der Redaktion",
  artikelLink: "",      // Link zur Themenseite Konjunktur auf platow.de; leer = kein Link
  autor: "Redaktion PLATOW",


  /* ---------- Ereignisse ----------
     Erscheinen als gestrichelte Linien in den Grafiken und sind im Krisenvergleich wählbar.
     kurz   = Beschriftung an der Linie (wenige Zeichen, jeweils eindeutig)
     name   = Name im Krisenvergleich (jeweils eindeutig)
     anlass = ein Satz, was passiert ist
     datum  = Tag des Ereignisses
     Neues Ereignis: eine Zeile kopieren, unten einfügen, Angaben anpassen. */
  ereignisse: [
    { kurz: "Lehman",   name: "Finanzkrise",     anlass: "Insolvenz der US-Investmentbank Lehman Brothers", datum: "2008-09-15" },
    { kurz: "Corona",   name: "Corona-Pandemie", anlass: "Die WHO erklärt Covid-19 zur Pandemie", datum: "2020-03-11" },
    { kurz: "Ukraine",  name: "Energiekrise",    anlass: "Russlands Angriff auf die Ukraine", datum: "2022-02-24" },
    { kurz: "US-Zölle", name: "US-Zollschock",   anlass: "Die US-Regierung kündigt umfassende Importzölle an", datum: "2025-04-02" },
    { kurz: "Iran",     name: "Iran-Krieg",      anlass: "Angriff der USA und Israels auf Iran, danach Blockade der Straße von Hormus", datum: "2026-02-28" },
  ],


  /* ---------- Rezessionen im Euroraum ----------
     Grau hinterlegte Flächen. Quelle: CEPR-EABCN Euro Area Business Cycle Dating Committee
     (eabcn.org/dc). Fläche vom Quartal nach dem Höhepunkt bis zum Ende des Tiefpunkt-Quartals.
     Nur ändern, wenn das Komitee eine neue Feststellung veröffentlicht. */
  rezessionen: [
    { von: "2008-04-01", bis: "2009-06-30", text: "Höhepunkt 1. Quartal 2008, Tiefpunkt 2. Quartal 2009" },
    { von: "2011-10-01", bis: "2013-03-31", text: "Höhepunkt 3. Quartal 2011, Tiefpunkt 1. Quartal 2013" },
    { von: "2020-01-01", bis: "2020-06-30", text: "Höhepunkt 4. Quartal 2019, Tiefpunkt 2. Quartal 2020" },
  ],


  /* ---------- Die vier Bereiche mit Einschätzung der Redaktion und Indikatoren ----------
     kommentar       = Einschätzung der Redaktion zu diesem Bereich
     kommentarAutor  = z. B. "Klaus Brune"
     kommentarDatum  = z. B. "18. Dezember 2026"

     Neuer Indikator: CSV in den Ordner daten/ legen und hier eintragen.
     Pflicht: name, kurz, datei, einheit, art, dez, quelle.
     Für das Methodik-Fenster: untertitel, definition, reihe, link, einheitLang, bereinigung, erscheint.
     art: "niveau" = Menge oder Preisindex    → Veränderungen in %
          "rate"   = Prozentwert (Zins, Quote) → Veränderungen in Prozentpunkten (Pp)
          "punkte" = Umfrage-Index oder Saldo  → Veränderungen in Punkten
     dez = Nachkommastellen */
  bloecke: [
    { slug: "stimmung", name: "Stimmung", frage: "Wohin dreht die Konjunktur?",
      kommentar: "Platz für die Einschätzung der Redaktion zu diesem Bereich.", kommentarAutor: "", kommentarDatum: "",
      indikatoren: [
        { name: "ifo Geschäftserwartungen", kurz: "ifo-Erwartungen", datei: "daten/ifo_erwartungen.csv", einheit: "Punkte", art: "punkte", dez: 1,
          quelle: "ifo Institut", link: "https://www.ifo.de/umfragen/zeitreihen",
          reihe: "ifo Geschäftsklima Deutschland – Geschäftserwartungen, Indexwerte (Excel-Datei „Deutschland“ des ifo Instituts)",
          untertitel: "Index, 2015 = 100, saisonbereinigt · Erwartungen der Unternehmen für die nächsten sechs Monate",
          definition: "Das ifo Institut befragt jeden Monat Unternehmen aus Verarbeitendem Gewerbe, Dienstleistungssektor, Handel und Bauhauptgewerbe (rund 9.000 Meldungen). Sie geben an, ob sie ihre Geschäfte in den nächsten sechs Monaten „günstiger“, „gleichbleibend“ oder „ungünstiger“ erwarten. Aus dem Anteil „günstiger“ minus dem Anteil „ungünstiger“ bildet das ifo einen Saldo und veröffentlicht ihn als Index mit dem Durchschnitt des Jahres 2015 = 100.",
          einheitLang: "Indexpunkte (2015 = 100)",
          bereinigung: "saisonbereinigt durch das ifo Institut. Durch die Saisonbereinigung können sich frühere Werte nachträglich leicht ändern.",
          erscheint: "monatlich, für den laufenden Monat (Veröffentlichung meist in der zweiten Monatshälfte)" },
        { name: "ZEW-Konjunkturerwartungen" },
        { name: "Wöchentlicher Aktivitätsindex (WAI)", kurz: "WAI", datei: "daten/wai.csv", einheit: "Punkte", art: "punkte", dez: 2,
          quelle: "Deutsche Bundesbank", link: "https://statistiken.bundesbank.de/statistiken-de/zeitreihen/BBDE1/W.DE.Y.WAI.A2N400000.A.N.R00.A",
          reihe: "BBDE1.W.DE.Y.WAI.A2N400000.A.N.R00.A – Wöchentlicher Aktivitätsindex für die deutsche Wirtschaft",
          untertitel: "standardisierter Index (langfristiger Durchschnitt = 0), wöchentlich · Wachstum der letzten 13 Wochen gegenüber den 13 Wochen davor",
          definition: "Der WAI ist ein experimenteller Index der Bundesbank, der die realwirtschaftliche Aktivität in Deutschland möglichst zeitnah messen soll. Er verdichtet neun schnell verfügbare Reihen – Stromverbrauch, Lkw-Maut, weltweite Flugbewegungen, Google-Suchanfragen zu Arbeitslosigkeit, Kurzarbeit und Staatshilfe, Passantenzahlen in Innenstädten, Luftverschmutzung und Kreditkartenzahlungen – zusammen mit der monatlichen Industrieproduktion und dem vierteljährlichen Bruttoinlandsprodukt zu einem gemeinsamen Faktor. Der Wert beschreibt das trendbereinigte Wachstum der Aktivität im Durchschnitt der letzten 13 Wochen gegenüber den 13 Wochen davor. Er ist standardisiert, sein langfristiger Durchschnitt liegt bei null: Positive Werte bedeuten überdurchschnittliches Wachstum, negative unterdurchschnittliches Wachstum oder einen Rückgang. Der WAI ist keine offizielle Prognose der Bundesbank oder des Eurosystems.",
          einheitLang: "standardisierter Indexwert (langfristiger Durchschnitt = 0); Veränderungen in Punkten",
          bereinigung: "trendbereinigt. Die Bundesbank berechnet den Index jede Woche neu; werden Ausgangsdaten überarbeitet, ändern sich auch frühere Werte. Die Methodik wurde seit 2020 mehrfach angepasst.",
          erscheint: "wöchentlich, am ersten Werktag der Woche um 16 Uhr für die Vorwoche" },
      ]},
    { slug: "industrie", name: "Industrie und Außenhandel", frage: "Wie läuft das deutsche Geschäftsmodell?",
      kommentar: "Platz für die Einschätzung der Redaktion zu diesem Bereich.", kommentarAutor: "", kommentarDatum: "",
      indikatoren: [
        { name: "Auftragseingang Industrie" },
        { name: "Industrieproduktion" },
        { name: "Exporte in die USA und nach China" },
      ]},
    { slug: "finanzierung", name: "Finanzierung und Zinsen", frage: "Was heißt das für Banken und Unternehmen?",
      kommentar: "Platz für die Einschätzung der Redaktion zu diesem Bereich.", kommentarAutor: "", kommentarDatum: "",
      indikatoren: [
        { name: "Zinserwartung EZB in 12 Monaten" },
        { name: "Rendite 10-jährige Bundesanleihen", kurz: "Bund 10 J.", datei: "daten/bund_10j.csv", einheit: "%", art: "rate", dez: 2,
          quelle: "Deutsche Bundesbank", link: "https://statistiken.bundesbank.de/statistiken-de/zeitreihen/BBSIS/D.I.ZAR.ZI.EUR.S1311.B.A604.R10XX.R.A.A._Z._Z.A",
          reihe: "BBSIS.D.I.ZAR.ZI.EUR.S1311.B.A604.R10XX.R.A.A._Z._Z.A – „Aus der Zinsstruktur abgeleitete Renditen für Bundeswertpapiere mit jährlichen Kuponzahlungen / RLZ 10 Jahre / Tageswerte“",
          untertitel: "% p. a., börsentäglich · Rendite einer Bundesanleihe mit genau zehn Jahren Restlaufzeit",
          definition: "Die Bundesbank schätzt an jedem Börsentag aus den Kursen aller börsennotierten Bundeswertpapiere eine Zinsstrukturkurve (Svensson-Methode). Daraus leitet sie die Rendite einer Bundesanleihe mit jährlichen Kupons und genau zehn Jahren Restlaufzeit ab. Der Wert beschreibt damit eine rechnerische Standardanleihe. Er kann geringfügig von der Rendite der jeweils aktuellen zehnjährigen Bundesanleihe abweichen, die in Börsenmedien häufig zitiert wird.",
          einheitLang: "Prozent pro Jahr",
          bereinigung: "keine (Marktdaten)",
          erscheint: "börsentäglich (Tageswerte)" },
        { name: "Kredite an Unternehmen", kurz: "Kredite", datei: "daten/kredite_unternehmen.csv", einheit: "%", art: "rate", dez: 1,
          quelle: "Deutsche Bundesbank, Vorjahresrate berechnet von PLATOW", link: "https://statistiken.bundesbank.de/statistiken-de/zeitreihen/BBBS2/M.DB.Y.A.AT2B.A.J.U6.2240.Z01.Z",
          reihe: "BBBS2.M.DB.Y.A.AT2B.A.J.U6.2240.Z01.Z – Kredite, bereinigt um Forderungsverkäufe und -käufe (nach EZB/2021/2) / insgesamt / MFIs ohne Zentralnotenbanken / Geschäftspartner: nichtfinanzielle Kapitalgesellschaften / mit Sitz im Berichtsland / Index / kalender- und saisonbereinigt",
          untertitel: "% gegenüber dem Vorjahresmonat, monatlich · Kredite der Banken in Deutschland an nichtfinanzielle Unternehmen",
          definition: "Wie stark die Kredite von Banken und anderen Monetären Finanzinstituten in Deutschland (ohne Bundesbank) an inländische nichtfinanzielle Kapitalgesellschaften binnen eines Jahres gewachsen sind. Verkäufe und Käufe von Kreditforderungen, etwa bei Verbriefungen, sind herausgerechnet, damit sie nicht als neue Kreditvergabe oder als Tilgung erscheinen. Grundlage ist ein Index, den die Bundesbank für die Berechnung von Wachstumsraten veröffentlicht; PLATOW berechnet daraus die Veränderung gegenüber dem Vorjahresmonat. Anders als ein einfacher Vergleich der Kreditbestände bleiben dabei Veränderungen außen vor, die keine Kreditvergabe sind, etwa Umbewertungen oder statistische Umgliederungen. Einzelunternehmer und Selbstständige zählen statistisch nicht zu den Kapitalgesellschaften und sind nicht enthalten.",
          einheitLang: "Prozent gegenüber dem Vorjahresmonat",
          bereinigung: "kalender- und saisonbereinigt durch die Bundesbank; bereinigt um Forderungsverkäufe und -käufe",
          erscheint: "monatlich, in der Regel gegen Ende des Folgemonats" },
      ]},
    { slug: "preise", name: "Preise, Arbeit und Konsum", frage: "Was kommt bei den Haushalten an?",
      kommentar: "Platz für die Einschätzung der Redaktion zu diesem Bereich.", kommentarAutor: "", kommentarDatum: "",
      indikatoren: [
        { name: "Inflation Deutschland (HVPI)", kurz: "Inflation", datei: "daten/inflation.csv", einheit: "%", art: "rate", dez: 1,
          quelle: "Deutsche Bundesbank, Ursprungswerte: Statistisches Bundesamt", link: "https://statistiken.bundesbank.de/statistiken-de/zeitreihen/BBDP1/M.DE.N.HVPI.C.A00000.VGJ.LV",
          reihe: "BBDP1.M.DE.N.HVPI.C.A00000.VGJ.LV – Harmonisierter Verbraucherpreisindex Deutschland, Gesamtindex, Veränderung gegenüber Vorjahr",
          untertitel: "% gegenüber dem Vorjahresmonat, monatlich · Harmonisierter Verbraucherpreisindex",
          definition: "Prozentuale Veränderung des Harmonisierten Verbraucherpreisindex (HVPI) für Deutschland gegenüber dem gleichen Monat des Vorjahres (Gesamtindex). Der HVPI wird in allen EU-Staaten nach einheitlichen Regeln berechnet und ist die Grundlage für das Inflationsziel der EZB von 2 % auf mittlere Sicht. Er kann von der nationalen Inflationsrate nach dem Verbraucherpreisindex (VPI) abweichen, die in Deutschland meist gemeldet wird.",
          einheitLang: "Prozent gegenüber dem Vorjahresmonat",
          bereinigung: "nicht saisonbereinigt; der Vergleich mit dem Vorjahresmonat gleicht übliche Saisonmuster weitgehend aus",
          erscheint: "monatlich" },
        { name: "Arbeitslosenquote" },
        { name: "Einzelhandelsumsatz real" },
      ]},
  ],


  /* ---------- Einbettung in WordPress ----------
     Gibt es für einen Bereich eine eigene WordPress-Seite, deren Adresse hier eintragen.
     Leer lassen = Unterseiten innerhalb des Kompasses (…/#stimmung). */
  wordpressSeiten: { uebersicht: "", stimmung: "", industrie: "", finanzierung: "", preise: "", vergleich: "", krisen: "" },

};
