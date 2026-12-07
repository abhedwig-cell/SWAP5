# Eén brongebonden invoer-naar-v5-mapping

## Scope en ingang

Deze mapping verwerkt één exact geïdentificeerd Andelst-watergeval plus een
expliciete v5-materiaaldeclaratie. De basis is canonical
`1eea023439958f565400395c7822d38f7d01eb3b`; het contract bouwt voort op de
[dekkingsmatrix](MACRO_V5_COVERAGE_AND_INPUT_CONTRACT.md).

De Python-adapter `app/hybrid_water/macro_v5_mapping.py` leest de bronbestanden
zelf en legt alle 14 invoeridentiteiten vast. De native adapters construeren
getypeerde materiaalparameters, een fysische begintoestand en de eerste forcing.
Zij voeren geen Richards-stap uit. De bestaande generieke projectopdracht blijft
macro1 weigeren: dit resultaat is nog geen uitvoerbare publieke v5-simulatie.

Het oorspronkelijke volledige project vraagt warmte. Het aparte versievaste
watergeval verandert uitsluitend `SWHEA=1` naar `SWHEA=0`; een exacte inverse
controleert dat alle overige bronbytes gelijk blijven. Het oorspronkelijke
warmteproject, gewijzigde actieve invoer en ontbrekende/tegenstrijdige v5-
declaraties worden geweigerd. Ruwe invoerbereiken worden niet algemeen toegelaten.

## Materiaal en oorspronkelijke initialisatie

De mapper leidt raster, laagindeling, statisch poriënvolume, domeinfracties,
potentiële domeinbodems en polygoondiameters af uit de ruwe SWP-invoer. De
oorspronkelijke integratievolgorde blijft behouden. Volumefracties worden niet
als waterdiepten behandeld. Materiaalidentiteit volgt uit de volledige
broninventaris en de expliciete fysieke declaratie, niet uit bewijs-ID509801.

De oorspronkelijke Kim-invoer2-initialisatie stopt bij een parameterverandering
van0,001. De bestaande exacte-wortelhelper geeft iets andere materiaalparameters
en daarmee een aantoonbaar andere minimale verzakking. Deze adapter behoudt
daarom uitsluitend de brongebonden parameterinitialisatie met die stopregel;
de bestaande Kim-wet en de exacte-wortelhelper blijven ongewijzigd. Een begrensde
invoercontrole weigert onvoltooide of ongeldige normalisatie.

De uitgebreide materiaalcontrole verduidelijkt ook de sorptiebetekenis. De
oorspronkelijke `PARLANGE`-initialisatie overschrijft bij `SWSORP=1` de ruwe
`SorpMax`/`SorpAlfa`-dummies met een fit van de hydraulische functies. Het oude
Task1-exportpakket bevat **die geïnitialiseerde coëfficiënten**. De geselecteerde
getypeerde v5-brug ontving dus niet de ruwe SWP-dummies.

De nieuwe expliciete v5-declaratie noemt deze vaste, reeds brongebonden
materiaalwaarden met hun archief-/payloadidentiteit. De adapter draagt die
verklaarde coëfficiënten over; hij berekent de Parlange-fit niet opnieuw.
De vergelijking van deze coëfficiënten is een invoer-/overdrachtscontrole,
geen onafhankelijke herkwalificatie van de theoretische fit en geen algemene
`SWSORP1/2`-vertaler. De geometrie-, Kim-, MvG-, beginstate- en forcingberekeningen
worden wel onafhankelijk van de oude pakketten uit broninvoer opgebouwd.

Bestaande productie-eigenaren leveren de MvG-vochttoestand, krimp, geometrie,
macrowatervoorraad en opslagcanonicalisatie. De snelle-drainagereferentie gebruikt
de hydrostatische toestand bij de **drainagebasis**, niet het werkelijke
begingrondwaterpeil. De oude initialisatiepakketten zijn uitsluitend testorakels.

## Eerste forcing en toestand

De eerste bronperiode is het droge interval vanaf de oorspronkelijke klok
35795 tot35795,002. Bestaande productiecomponenten lezen de echte weer- en
regenbestanden en vormen vaste gewasinvoer, wortelverdeling, Feddes-opname,
ET-vraag en Rutter/Boesten-voorstellen. De volledige oorspronkelijke Cauchy-
hoofdentabel en drainagebesturing worden ingelezen; de eerste ondergrens- en
drainagevragen worden door hun bestaande getypeerde eigenaren opgelost.

Beginvoorraden en biologische klok blijven gescheiden van forcingvoorstellen.
Canopy en Boesten beginnen bij hun oorspronkelijke nulvoorraad/-geheugen;
een geëvalueerd voorstel wordt niet als gecommitteerde begintoestand teruggezet.
Een onveranderlijke bronkopie voorkomt dat native lezers later gewijzigde
gebruikersbestanden consumeren. De kleine CRC-/materiaal-ID-gebonden
transportpakketten zijn interne mapperinvoer, **geen herstartformaat**.

## Gerichte kwalificatie en grenzen

Windows O0/O2 vergelijken alle 112 cellen, vijf domeinen en acht lagen met echte
oorspronkelijke Task1- en voorbereide-forcingpakketten uit bestaande Git-archieven.
De complete native mappinguitvoer is bytegelijk tussen O0 en O2. MvG-, Kim- en
verklaarde sorptiecoëfficiënten zijn exact; begindruk, vocht, statische geometrie,
domeinfracties en beginverzakking zijn exact. De maximale dynamische-volume-
afwijking is7,38e-18cm en de maximale celvoorraadafwijking5,42e-16cm. De onafhankelijk
opgetelde totale beginvoorraad is154,7122696654261cm, met nul verschil tegenover
het oorspronkelijke voorraadanker. De bestaande grenzen zijn niet verruimd.

Elke variant bevat twee gelijke geldige aanroepen, acht native weigeringen en
vijf preflightweigeringen. Beschadiging, truncatie, verkeerde operator,
vreemd materiaal/forcing-ID, extra woorden en ongeldige forcing publiceren
geen gereed resultaat. De native limiet blijft20seconden. De laatste lokale
maxima zijn0,66s O0 en0,37s O2; dit zijn mappingmetingen, geen simulatiesnelheden.

Eerdere materiaalnormalisatieverschillen en O2-CRC-censors blijven bewaard.
De oorspronkelijke nieuwe bitlus stagneerde bij de lokale compileroptimalisatie;
de uiteindelijke CRC gebruikt letterlijk de bestaande branchless tabelmethode.
De standaard O2-opties en alle fysieke/numerieke budgetten blijven behouden.

De [lokale kwalificatie](https://github.com/abhedwig-cell/SWAP5/blob/codex/macro-mapping07/integration/macro-mapping07/LOCAL_GATES.json)
en [status/herstelinformatie](https://github.com/abhedwig-cell/SWAP5/blob/codex/macro-mapping07/integration/macro-mapping07/STATUS.json)
onderscheiden actuele toelating en oorspronkelijke bewijsrollen.

Dit resultaat kwalificeert geen natte trajectperiode, algemene projectfamilie,
volledige oorspronkelijke uitvoer, publieke bootstrap/commit/retry of cold restart
van een ingevoerd gebruikersproject. De volgende gerichte stap is die werkelijke
publieke compositie, met afwijzing/herstel en eigen compound-native voortzetting.
`MACRO_EXTENDED_READY=false`, `MACRO_HISTORICAL_COMPLETE=false` en
`MACRO_SCIENTIFIC_EQUIVALENCE=NOT_QUALIFIED` blijven gelden.
