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

## Probeer eerst de demo (zonder installatie)
Open de **[live demo](https://theotrader.github.io/theo-view/)** in je browser. Die draait op nagemaakte data en laat dus de grafieken,
tekentools, indicatoren en script-editor zien, maar niet je eigen MetaTrader-koersen en niet de screener.

## Installeren met je eigen MetaTrader 5 (stap voor stap)
Je hebt nodig: **Windows 10/11**, de **MetaTrader 5**-terminal en **Python**. Je hebt **geen** GitHub-account nodig en je hoeft zelf geen `pip`
of `requirements.txt` te draaien: het startscript installeert wat het nodig heeft.

1. **Downloaden.** Klik op deze pagina op de groene knop **Code** (rechtsboven) → **Download ZIP**. Een account is niet nodig.
2. **Uitpakken.** Open je map Downloads, rechtsklik op de zip → **Alles uitpakken…** → kies een map zoals Documenten. Draai niets vanuit de zip zelf en houd alle bestanden bij elkaar in die ene map.
3. **Python.** Ga naar https://www.python.org/downloads/, download **Python 3.12** (*Windows installer (64-bit)*) en start hem. **Vink "Add python.exe to PATH" aan voordat je op Install Now klikt.**
   Heb je al Python 3.9 t/m 3.14 (64-bit)? Dan is dat goed, vervangen hoeft niet. Python 3.15 of een 32-bit versie werkt niet met het MetaTrader5-pakket; staan er meerdere versies op je computer, dan kiest het startscript zelf een geschikte. Gebruik niet de Microsoft Store-versie.
4. **MetaTrader 5.** Installeer hem via je broker of MetaQuotes en log in. Een **demo-account** is een veilige eerste keuze. Wacht tot de koersen lopen, laat de terminal **open** staan zolang je Theo View gebruikt en zet de symbolen die je wilt zien in Market Watch (Theo View kan ze ook zelf toevoegen).
5. **Starten.** Dubbelklik in de uitgepakte map op **`start-theo-view.bat`**. Windows SmartScreen kan waarschuwen over het bestand: klik op **Meer informatie → Toch uitvoeren** (het bestand is gewone tekst; je kunt het in Kladblok openen om het te lezen). De eerste start duurt langer omdat hij twee kleine pakketten installeert. Laat het zwarte venster open; je browser opent vanzelf, en doet hij dat niet, kopieer dan het adres uit het zwarte venster naar je browser.

### Hoe zie je dat het werkt?
Je ziet een grafiek en een watchlist, er staat **geen "DEMO DATA"-label**, de koersen bewegen zolang de markt open is, en de prijs klopt met die in MetaTrader 5. In het weekend staan de koersen stil; dat is normaal.

### Problemen?
- **"Er is geen geschikte Python gevonden":** installeer Python 3.12 (64-bit) zoals bij stap 3 en let op dat je *Add python.exe to PATH* aanvinkt.
- **Het venster zegt dat MetaTrader 5 niet verbonden is:** open MetaTrader 5, log in en wacht tot de koersen lopen. Draait MetaTrader als administrator? Start dan `start-theo-view.bat` ook als administrator, of start MetaTrader als normale gebruiker.
- **Candle-tijden staan een uur of meer ernaast:** zie "Goed om te weten" hieronder (`THEO_TZ`).
- **Poort bezet:** sluit andere Theo View-vensters en start opnieuw.
- **Er staat nog DEMO DATA:** MetaTrader is nog niet open of niet ingelogd. Wacht even; Theo View schakelt zelf over.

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

## Licentie
Theo View: [PolyForm Noncommercial 1.0.0](LICENSE). Onderdelen van derden: zie [NOTICE.md](NOTICE.md).
