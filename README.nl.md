# Theo View

**[English](README.md)** · Nederlands · [Live demo (nagemaakte data)](https://theotrader.github.io/theo-view/)

Een onafhankelijke grafiekomgeving voor je browser, met een **alleen-lezen** koppeling naar je eigen **MetaTrader 5**. Candles,
tekentools, 26 ingebouwde indicatoren, een script-editor, meerdere grafieken naast elkaar, bar replay, alerts en een live
**screener**. Alles draait op je eigen computer.

> Gratis voor persoonlijk, niet-commercieel gebruik (PolyForm Noncommercial 1.0.0). Geen financieel advies, zie [DISCLAIMER.md](DISCLAIMER.md).
> Niet verbonden met TradingView, MetaQuotes of een broker.

![Grafiek met indicatoren](chart.png)

## Wat het doet
- Candles, bars, lijn, vlak en Heikin Ashi; timeframes M1 t/m MN1 (ook week en maand)
- Tekentools (trendlijnen, Fibonacci, rechthoeken, long/short-positietool en meer), per symbool bewaard
- 26 ingebouwde indicatoren en **Trading Sessions**-boxes (Sydney / Tokyo / Londen / New York en hun killzones)
- **Script Editor** voor een gedocumenteerd deel van de Pine Script v5-syntaxis (alleen indicatoren)
- Meerdere grafieken, watchlist, prijsalerts met geluid, bar replay, templates
- **Screener** met periodes van 15 minuten tot 3 maanden: grootste stijgers en dalers in %, winst/verlies bij gelijke marge,
  en de score *Volatility / margin* met spread-informatie, live ververst
- Gekoppelde crosshair door alle vensters, aftellen tot sluiting van de candle, symbool zoeken door te typen
- Bij terugscrollen laadt hij automatisch oudere geschiedenis bij

![Screener](screener.png)

## Veiligheid en privacy
- De lokale server luistert **alleen op 127.0.0.1** en vraagt een willekeurige sleutel per sessie.
- **Alleen-lezen**: er worden geen handelsfuncties gebruikt. Er worden geen wachtwoorden of rekeningnummers gevraagd of bewaard.
- Geen telemetrie, geen accounts, geen analytics. De grafiekbibliotheek zit in deze repo, dus de pagina laadt niets van derden.

## Wat je nodig hebt
- Windows 10/11, **Python 3.9 t/m 3.14 (64-bit)**, bij voorkeur **3.12**, en de **MetaTrader 5**-terminal, ingelogd bij je broker.
- Python 3.15 of een 32-bit versie werkt **niet** met het MetaTrader5-pakket. Heb je meerdere versies, dan kiest `start-theo-view.bat` zelf een geschikte.

## Snel starten
1. Installeer Python 3.12 (64-bit) van https://www.python.org/downloads/ en vink *Add python.exe to PATH* aan.
   Gebruik niet de Microsoft Store-versie. (Staat er een `python3.exe` in WindowsApps die niets doet? Dat is alleen een snelkoppeling naar de Store.)
2. Download deze repo als zip (Code, dan Download ZIP) en pak hem uit in **één lege map**.
3. Open MetaTrader 5 en log in.
4. Dubbelklik op **`start-theo-view.bat`**. De eerste keer installeert hij zelf de benodigde onderdelen. Je browser opent Theo View.
   Laat het zwarte venster open zolang je het gebruikt; sluit het om te stoppen.

Is MetaTrader 5 nog niet open? Dan toont Theo View demo-data en schakelt het zelf over zodra MetaTrader klaar is.
Zonder MetaTrader kun je de [live demo](https://theotrader.github.io/theo-view/) proberen.

## Screener in het kort
- Knop in de rechterbalk. Kies een periode en of je alleen je Market Watch of **alle symbolen van de broker** wilt zien.
  Bij "alle symbolen" worden symbolen tijdelijk geselecteerd om data te lezen en daarna teruggezet; een volledige scan kan een minuut duren.
- **Zelfde lotgrootte** of **zelfde marge** vergelijken: de geldkolom rekent met de tickwaarde en marge van je broker, in de valuta van je account.
  Een SHORT is het omgekeerde van een LONG.
- **Volatility / margin**: |geldbeweging per lot| gedeeld door de marge per lot, ongeacht stijgen of dalen, met "Spread % of move" en een spreadscore van 1 tot 10 (genormaliseerd over de 10 getoonde symbolen).
- De lijst ververst zichzelf zolang het scherm openstaat. Alleen lezen: er wordt nooit een order geplaatst.

## Pine Script-ondersteuning (deel)
Theo View heeft een **eigen interpreter**, geschreven op basis van openbare documentatie. Het is *niet* de engine van TradingView en
ondersteunt een deel van Pine Script v5, **alleen indicatoren** (geen `strategy()`, geen orders). Niet-ondersteunde onderdelen geven een duidelijke
foutmelding met het regelnummer; de help in de Script Editor toont wat wel kan. Plak geen scripts van anderen in issues of in de repo tenzij hun licentie dat toestaat.

## Optioneel: nieuwsvlaggen
Theo View haalt zelf **geen** nieuws op. Heb je een kalender die je mag gebruiken, sla die dan op als `calendar.json` naast `server.py`
(formaat: zie [README.md](README.md)) en de vlaggen verschijnen. Zonder dat bestand is de vlagknop verborgen.

## Goed om te weten
- **Tijd:** MetaTrader geeft candles in servertijd van de broker. Het programma gaat uit van UTC+2 in de winter en UTC+3 in de zomer.
  Staan de tijden een of meer uren verkeerd? Open een opdrachtprompt in deze map en typ `set THEO_TZ=+3` en daarna `py server.py` (of +2, +1, enz.).
  Onderin de statusbalk verschijnt een waarschuwing als het programma vermoedt dat de tijd niet klopt.
- **Candles:** bij het openen worden maximaal 20.000 candles geladen; scroll je naar links, dan laadt hij automatisch oudere geschiedenis bij.
  Live updates komen elke seconde (niet tick voor tick).
- **Afwijkingen:** candles uit MetaTrader kunnen iets afwijken van andere platforms (andere prijsleveranciers, spreads, tijdzone van de dagcandle). Het volume is tick-volume.
- Getest is vooral met een nagebootste MetaTrader. Controleer de eerste keer of de candles overeenkomen met je eigen MetaTrader-grafiek.

## Problemen?
- **"Er is geen geschikte Python gevonden":** installeer Python 3.12 (64-bit), zie hierboven.
- **Venster zegt dat MetaTrader 5 niet verbonden is:** open MetaTrader 5, log in en wacht tot je koersen ziet. Draait MetaTrader als administrator? Start dan dit bestand ook als administrator, of start MetaTrader als normale gebruiker.
- **Poort bezet:** sluit andere Theo View-vensters.

## Licentie
Theo View: [PolyForm Noncommercial 1.0.0](LICENSE). Onderdelen van derden: zie [NOTICE.md](NOTICE.md).
