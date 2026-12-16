THEO VIEW - NEDERLANDSE UITLEG
(Engelse uitleg: zie README.md. Gratis voor persoonlijk, niet-commercieel gebruik. Geen financieel advies, zie DISCLAIMER.md.
 Niet verbonden met TradingView, MetaQuotes of een broker.)

OPTIONEEL: NIEUWSVLAGGEN
  Theo View haalt zelf GEEN nieuws op. Heb je een kalender die je mag gebruiken, sla die dan op als calendar.json naast server.py
  (formaat: zie README.md) en de vlaggen verschijnen. Zonder dat bestand is de vlag-knop verborgen.

THEO VIEW + METATRADER 5
========================

Wat is dit?
  Een klein programma dat op je eigen laptop draait en Theo View koppelt aan je
  MetaTrader 5. Je ziet dan alle symbolen van je broker  met echte
  koersen, in de Theo View grafieken. Het is ALLEEN-LEZEN: het kan niet handelen,
  vraagt nergens om je inloggegevens en praat alleen met je eigen computer
  (127.0.0.1), niet met het internet of je netwerk.

Eenmalig klaarzetten
  1. Installeer Python (64-bit) van https://www.python.org/downloads/
     Vink tijdens de installatie "Add python.exe to PATH" aan.
     Gebruik niet de Microsoft Store-versie. Kies Python 3.12 (64-bit). Werkt: 3.9 t/m 3.14, 64-bit; Python 3.15 of 32-bit werkt NIET met MetaTrader 5.
     (Staat er een "python3.exe" in WindowsApps die niets doet? Dat is alleen een
     snelkoppeling naar de Store; installeer gewoon Python van python.org.)
  2. Pak deze zip uit in een map, bijvoorbeeld op je bureaublad.

Elke keer gebruiken
  1. Open MetaTrader 5 en zorg dat je bent ingelogd (je ziet koersen lopen).
  2. Dubbelklik op  start-theo-view.bat
     De eerste keer installeert hij zelf de benodigde onderdelen (even wachten).
  3. Je browser opent Theo View. Linksboven in de balk staat "MT5" met de naam van je broker.
  4. Laat het zwarte venster open zolang je Theo View gebruikt. Sluit het om te stoppen.

  Staat MetaTrader 5 nog niet open? Geen probleem: Theo View toont dan demo-data met
  een melding en schakelt zelf over zodra MetaTrader 5 klaar is.

Wat je krijgt
  - Alle symbolen van je broker. Zoek in de watchlist (rechts) of typ een symbool bovenin.
    De watchlist toont standaard je Market Watch. Kies je een symbool dat daar niet in
    staat, dan voegt MetaTrader 5 het toe aan Market Watch (dat is nodig om data te krijgen).
  - Per grafiek de laatste 20.000 candles van de gekozen timeframe, daarna live bijgewerkt.
  - Alles uit de demo werkt ook hier: indicatoren, Script Editor, tekenen, replay, alerts.

Goed om te weten (eerlijk)
  - Dit is getest met een nagebootste MetaTrader 5, niet met een echte terminal.
    Controleer de eerste keer of de candles overeenkomen met je MetaTrader-grafiek.
  - Tijd: MetaTrader geeft candles in "servertijd" van de broker. Het programma gaat uit
    van UTC+2 in de winter en UTC+3 in de zomer (zoals bij de meeste forexbrokers).
    Staan de candle-tijden een of meer uren verkeerd? Start dan met een vaste
    verschuiving: open een opdrachtprompt in deze map en typ
        set THEO_TZ=+3
        py server.py
    (of +2, +1, enz.). In de statusbalk onderin verschijnt een waarschuwing als het
    programma vermoedt dat de tijd niet klopt.
  - Er worden maximaal 20.000 candles per grafiek geladen; verder terug scrollen laadt
    nog niets bij. Live updates komen elke seconde (geen tick-voor-tick).
  - Candles van MetaTrader kunnen iets afwijken van TradingView (andere liquiditeits-
    leveranciers, spreads, tijdzone van de dag-candle). Dat is normaal.
  - Het volume is het tick-volume van MetaTrader.

Problemen?
  - "Python is niet gevonden": Python installeren, zie boven.
  - Venster zegt dat MetaTrader 5 niet verbonden is: open MetaTrader 5, log in, wacht tot
    je koersen ziet. Draait MetaTrader als administrator? Start dan dit bestand ook als
    administrator, of start MetaTrader gewoon als normale gebruiker.
  - Poort bezet: sluit andere Theo View vensters.


SCREENER
- Knop in de rechterbalk (lijstje met pijltje). Toont per symbool de verandering over een periode (15 min t/m 3 maanden).
- "Market Watch only" = alleen symbolen in je Market Watch. "All broker symbols" = alle symbolen van de broker; die worden
  tijdelijk even geselecteerd om data te lezen en daarna weer teruggezet. Een volledige scan kan een minuut duren.
- P/L-kolom = winst/verlies van een LONG met de lotgrootte die je invult (standaard 0,01), in de valuta van je account,
  berekend met de tickwaarde van de broker. Zo zijn symbolen eerlijk vergelijkbaar.
- Alleen lezen: er worden geen orders of handelsfuncties gebruikt.

SCREENER: sneller (1 aanroep per symbool) en keuze "Same margin (equal capital)": je vult een marge-bedrag in (bv. 100)
en elk symbool krijgt zoveel lots als daarvoor nodig is; zo is winst/verlies eerlijk vergelijkbaar. De marge komt van je terminal
(order_calc_margin: alleen een berekening, er wordt nooit een order geplaatst).

SCREENER: knop "Volatility / margin" = dezelfde berekening als de VolatilityRanker EA: |geldbeweging per lot| / margin per lot
(stijgen of dalen maakt niet uit), met "Spread % of move" en een spreadscore 1-10 (genormaliseerd over de 10 getoonde symbolen).
Kies periode "1 hour" om gelijk te zijn aan de EA (60 minuten).

SCREENER: live. Zolang het scherm open is ververst de lijst vanzelf (Market Watch ca. elke 6 s, "All broker symbols" ca. elke 40 s).
