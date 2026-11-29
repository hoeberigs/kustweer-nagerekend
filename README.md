# Kustweer nagerekend

Verdient kustweer zijn slechte naam? Dertig jaar KNMI-uurmetingen van drie kuststations tegen zes stations landinwaarts.

- Notitie: [lindahoeberigs.com/notities/kustweer](https://lindahoeberigs.com/notities/kustweer)
- Film (45 s): [kustweer.mp4](https://lindahoeberigs.com/notities/kustweer.mp4)

**In English.** A data note on 30 years (1996-2025) of hourly KNMI weather observations, comparing the three Dutch coastal stations (Hoek van Holland, Vlissingen, De Kooy) with six inland stations. The coast gets about 155 more hours of sunshine a year and no more rain, but wind force 5 or more in one in three daylight hours against one in ten inland. That costs the coast about 585 usable outdoor hours a year, and every coastal station scored below every inland station in each of the 30 years. Den Haag has no station of its own and sits on the transition. The note and code are in Dutch; the analysis is in Python.

## Bevindingen

| Maatstaf, 1996-2025 | Aan zee (3) | Landinwaarts (6) | Verschil (95%-interval) | Elk jaar? |
|---|---|---|---|---|
| Zonuren per jaar | 1.928 | 1.773 | +155 (+140 tot +170) | 30 van 30 |
| Grijze dagen (minder dan 1 uur zon) | 77 | 87 | -10 (-11 tot -9) | 30 van 30 |
| Natte uren overdag | 10,5% | 11,1% | -0,7 procentpunt | 28 van 30 |
| Gemiddelde wind overdag | 6,4 m/s | 4,4 m/s | +1,9 m/s | 30 van 30 |
| Lichte uren met windkracht 5+ | 32% | 10% | | |
| Bruikbare buitenuren per jaar | 2.035 | 2.619 | -585 (-611 tot -557) | 30 van 30 |

Den Haag heeft geen KNMI-station. Voorschoten, 11 km landinwaarts, meet sinds 2014 en laat zien dat de extra wind daar grotendeels weg is (13,5% van de lichte uren windkracht 5+) terwijl ongeveer twee derde van de extra zon blijft. Dat is een aanwijzing op basis van één station, geen bewijs.

### Wat sneuvelde

- **"Den Haag heeft het slechtste weer van Nederland."** De eerste versie gebruikte Hoek van Holland als Den Haag. Met Voorschoten of Valkenburg komt de regio op plek 6 van 9; Rotterdam Airport, even ver van het centrum, op plek 4. Conclusie: de studie gaat over de kust, niet over de stad.
- **"Aan zee is het droger."** Overdag 0,7 procentpunt minder vaak nat, 's nachts gelijk. Te klein om te claimen.

## Definitie van een bruikbaar uur

| | Ruim | Streng |
|---|---|---|
| Licht | zon boven de horizon (midden van het uurvak) | idem |
| Neerslag | minder dan 0,05 mm en hooguit 6 minuten | helemaal droog, ook het uur erna |
| Gevoelstemperatuur (Steadman) | 5 tot 28 °C | 8 tot 25 °C |
| Wind (uurgemiddelde) | onder 8 m/s | onder 5,5 m/s, stoten onder 12 m/s |

Alle drempels zijn instelbaar in `scripts/usable.py`.

## Robuustheidstoetsen

1. **Drempels:** 720 combinaties van temperatuur-, wind-, regen- en daglichtgrenzen (`sensitivity.py`, `coast.py`). De kust heeft minder bruikbare uren in 606 van de 720, en in alle combinaties waarin wind meetelt. Zonder windcriterium is de kust even goed als het binnenland.
2. **Proxy-station:** Hoek van Holland tegen Voorschoten en Valkenburg (`robust.py`, `core.py`).
3. **Stationswijzigingen:** rang per periode van de windmast en na gedocumenteerde verplaatsingen elders (`segments.py`), plus een breuktoets op jaarreeksen.
4. **Klimaattrend:** 1996-2010 tegen 2011-2025.
5. **Toeval tussen jaren:** gepaarde bootstrap over jaren, 5.000 trekkingen.
6. **Ontbrekende uren:** opschalen, ontbrekend telt als onbruikbaar, gemeenschappelijk masker.
7. **Andere maatstaf voor "slecht weer":** zonuren, grijze dagen, natte uren dag en nacht, neerslagsom.
8. **Regenmeter bij harde wind:** herhaald met alleen neerslagduur (`extra.py`).

Stations, datakwaliteit en gedocumenteerde stationswijzigingen staan in [`data/SOURCES.md`](data/SOURCES.md).

## Reproduceren

Benodigd: Python 3.10+ met `pandas`, `numpy`, `pyarrow`; `unzip`; voor de film ook `ffmpeg` en Node (HyperFrames 0.9.26).

```bash
./scripts/run_all.sh
```

Dit haalt de KNMI-uurdata op (ongeveer 75 MB gezipt, 465 MB uitgepakt), draait alle analyses en bouwt `rapport.html` en `video/index.html`. De film renderen:

```bash
./scripts/make_sound.sh
cd video && npx hyperframes@0.9.26 render -o ../kustweer_nagerekend.mp4 --fps 30 --quality delivery
```

De film gebruikt Apples New York (op macOS in `/System/Library/Fonts/NewYork.ttf`) en Geist Mono (SIL OFL). Zet beide in `video/fonts/`; ze staan niet in deze repo omdat New York niet herverspreid mag worden.

## Structuur

| Map | Inhoud |
|---|---|
| `scripts/` | download, inlezen, analyse (`usable.py` bevat de definitie), robuustheidstoetsen, build-scripts |
| `out/` | resultaten als json en csv |
| `report/` | templates voor het rapport en de film |
| `rapport.html` | het rapport als losse pagina |
| `video/` | HyperFrames-compositie en tapijtdata voor de film |
| `data/SOURCES.md` | bronnen, stations, ontbrekende data, stationswijzigingen |

## Licentie

Code: MIT. Data: KNMI-uurgegevens, open data onder CC BY 4.0 (bron: KNMI). Bewerking en analyse: Linda Hoeberigs.
