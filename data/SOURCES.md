# Bronnen en datakwaliteit

## Data

- **KNMI uurgegevens** (open data), gedownload 27 nov 2026 van
  `https://cdn.knmi.nl/knmi/map/page/klimatologie/gegevens/uurgegevens/uurgeg_<STN>_<decennium>.zip`.
  Ruwe zips in `raw/`, uitgepakt in `ext/`. Behandeld als onbetrouwbare invoer: alleen geparsed, nooit uitgevoerd.
- **KNMI daggegevens** `etmgeg_<STN>.zip` (in `raw/`, uitgepakt in `meta/`): alleen gedownload om metadata te zoeken, niet gebruikt in de analyse.
- **Stationscoördinaten**: header van de KNMI-uurgegevens-API (`meta/stations_header.txt`).
- Gebruikte variabelen: FH (uurgemiddelde wind, 0,1 m/s), FX (windstoot), T (temperatuur 1,5 m), U (relatieve vochtigheid), DR (neerslagduur), RH (neerslagsom), SQ (zonneschijnduur, afgeleid uit globale straling).
- Tijden staan in UT. Uurvak HH loopt van HH-1 tot HH UT. Daglicht wordt bepaald op het midden van het uurvak (NOAA-zonnestandformule).

## Stations

| STN | Naam | Rol | Lon | Lat | Beschikbaar | Gebruikt |
|---|---|---|---|---|---|---|
| 330 | Hoek van Holland | Den Haag-proxy, kust | 4,122 | 51,992 | volledig vanaf aug 1995 | 1996-2025 |
| 215 | Voorschoten | Den Haag-proxy, binnenland | 4,437 | 52,141 | vanaf 15 jul 2014 | 2015-2025 (2020 valt weg: 23% ontbrekend) |
| 210 | Valkenburg | Den Haag-proxy, binnenland | 4,430 | 52,171 | tot 2 mei 2016 | 1996-2015 |
| 344 | Rotterdam Airport | vergelijking | 4,447 | 51,962 | volledig | 1996-2025 |
| 260 | De Bilt (Utrecht) | vergelijking | 5,180 | 52,100 | volledig | 1996-2025 |
| 240 | Schiphol (Amsterdam) | vergelijking | 4,790 | 52,318 | volledig | 1996-2025 |
| 370 | Eindhoven Airport | vergelijking | 5,377 | 51,451 | volledig | 1996-2025 |
| 380 | Maastricht Airport | vergelijking | 5,762 | 50,906 | volledig | 1996-2025 |
| 280 | Eelde (Groningen) | vergelijking | 6,585 | 53,125 | volledig | 1996-2025 |
| 310 | Vlissingen | vergelijking, kust | 3,596 | 51,442 | SQ 5% ontbrekend | 1996-2025 |
| 235 | De Kooy (Den Helder) | vergelijking, kust | 4,781 | 52,928 | volledig | 1996-2025 |

**Keuze van de proxy.** Den Haag heeft geen eigen langlopend KNMI-station. De stad ligt tussen de kust (Scheveningen, 1 tot 4 km van het centrum) en het Groene Hart. Hoek van Holland ligt circa 13 km zuidwestelijk aan de Maasmond, met de windmast op een pier. Voorschoten en Valkenburg liggen circa 8 tot 10 km landinwaarts in open polder. Geen van de drie meet het stadscentrum op straatniveau. Daarom worden alle drie gerapporteerd als grenzen: HvH voor de kust en boulevard, Voorschoten/Valkenburg voor het binnenland.

## Ontbrekende data

- Per variabele 1991-2025: `../out/missing_by_var.csv`. Per station en jaar: `../out/missing_by_year.csv`.
- HvH mist T/U/DR/RH/SQ tot aug 1995. Daarom begint de periode in 1996.
- In 1996-2025 ontbreekt bij de hoofdstations minder dan 0,1% van de relevante uren. Een gemeenschappelijk masker (alleen uren waarin alle 9 stations geldig zijn) laat 0,02% vallen.
- Regel: een station-maand telt alleen mee als ten minste 80% van de daglichturen geldig is. Een jaar telt alleen mee met 12 geldige maanden.

## Stationswijzigingen (gedocumenteerd door KNMI)

Bronnen:
- KNMI WR-26-01 (homogenisatie v2.0, bijlage L)
- KNMI TR-26-04 (potentiële wind, par. 4.1 en bijlagen B en F)
- KNMI TR-394 (parallelmetingen Valkenburg-Voorschoten)
- KNMI logboek wijzigingen uur- en daggegevens
- KNMI Handboek Waarnemingen

URL's:
- https://cdn.knmi.nl/system/data_center_publications/files/000/072/465/original/WR26-01.pdf
- https://cdn.knmi.nl/system/data_center_publications/files/000/072/522/original/TR26-06.pdf
- https://cdn.knmi.nl/knmi/pdf/bibliotheek/knmipubTR/TR394.pdf
- https://www.knmi.nl/kennis-en-datacentrum/dataset/logboek-wijzigingen-uur-daggegevens
- https://cdn.knmi.nl/knmi/pdf/bibliotheek/knmipubDIV/handboekwaarnemingen.pdf

| Station | Datum | Wijziging | Raakt |
|---|---|---|---|
| 330 HvH | 2007-08-31 | nieuw platform en windopstelling op de Noorderhoofdpier | wind |
| 330 HvH | 2012-11-13 tot 2018-04-30 | operationele windmast op de Splitsingsdam (40,6 m +NAP), verstoord door windturbines | wind |
| 344 Rotterdam | 1998-01-07 | windmast verplaatst | wind |
| 235 De Kooy | 2001-01-11 / 2007-04 | windmast 120 m verplaatst / meetveld naar andere kant van de baan | wind / alles |
| 380 Beek | 2005-11 | meetveld 1770 m verplaatst | alles |
| 260 De Bilt | 2008-09-26 | 220 m naar het oosten; wind op 20 m hoogte | T, wind |
| 280 Eelde | 2009-05 / 2019 | naar noordzijde baan / zonnepark op 30 m | T |
| 310 Vlissingen | tot 2007-12-03 | wind omgerekend van 20 naar 10 m | wind |
| 260, 310, 330 | 2011-05-02 | reductie naar 10 m gestopt en ook historisch verwijderd | wind |
| 240 Schiphol | 2014-05-21 | windmast circa 195 m naar het noorden | wind |
| 210 naar 215 | 2014-2016 | parallelmeting: Voorschoten meet circa +10% neerslag, +1,2 uur neerslagduur per maand, -0,3 m/s wind; volgens KNMI geen voortzetting | alles |

**Niet bevestigd:** de invoerdatum van de elektronische regenmeter en neerslagdetector (DR); verplaatsingen in Eindhoven; verplaatsingen van de temperatuur- en neerslaginstrumenten in HvH. Zonneschijn wordt sinds 1991-1993 op alle stations uit globale straling afgeleid, dus vóór de onderzoeksperiode.

**KNMI-disclaimer:** de uurreeksen zijn niet gehomogeniseerd en volgens KNMI niet geschikt voor trendanalyse. De trendvergelijking in het rapport (1996-2010 tegen 2011-2025) is daarom alleen bedoeld als check op de stabiliteit van de rangorde, niet als klimaattrend.

## Statistische breuktoets

Script `scripts/robust.py`, sectie breaks. Methode: de jaarreeks per station minus de netwerkmediaan, met de grootste t-waarde over alle splitsjaren. Uitkomsten:
- HvH: zonneschijn circa -94 uur per jaar vanaf 2000 (t = 6,2), ook zichtbaar in Vlissingen (t = 9,0).
- Maastricht: wind -0,22 m/s vanaf 2014 (t = 7,0), consistent met de gedocumenteerde mastwissel.
- HvH wind: geen significante breuk (t = 2,1).
