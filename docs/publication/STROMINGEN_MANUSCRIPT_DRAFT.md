# Stromingen manuscript

## Werkstatus

Interne redactionele werkversie van 18 december 2026, gebaseerd op de op 16 oktober gereconcilieerde tekst (canonical `a86da5b6931b15ef8a5432fd03adc30a72491b65`). De redactie volgt de publicatieafbakening voor Stromingen. Niet voor indiening. De canonieke status van 16 december (`2dfc7795026ed71a220659a8d79c18513eedaf1d`) is geraadpleegd om veroudering te signaleren; kader 1 blijft een expliciet gedateerde, historische momentopname en is geen actuele modelstatus.

**Voorlopige penvoerder:** Ab Veldhuizen. **Coauteurs:** vast te stellen op basis van inhoudelijke bijdrage en goedkeuring van de uiteindelijke scope. De openbare bronnen [1] tot en met [4], [6] en [8] zijn op 18 december opnieuw geraadpleegd. Voor de MultiSWAP-terminologie is aanvullend de publieke webinar-aankondiging [5] geraadpleegd. De projectterminologie, kwalificaties en bronactualiteit moeten vóór indiening opnieuw worden gecontroleerd.

# Van MetaSWAP naar MultiSWAP

## De modernisering van SWAP naast MODFLOW 6 en Ribasim

Een verandering van de grondwaterstand kan gevolgen hebben voor het bodemvocht en de gewasverdamping. Omgekeerd bepaalt de waterhuishouding van de onverzadigde zone mede hoeveel water het grondwater bereikt. Ook het oppervlaktewatersysteem speelt daarin een rol. Wie de waterhuishouding van een gebied wil berekenen, heeft daarom niet alleen een beschrijving van elk afzonderlijk deel van het watersysteem nodig, maar ook van hun onderlinge wisselwerking.

In Nederland zijn voor die deelsystemen verschillende modelcodes ontwikkeld. Voor de onverzadigde zone komt met MultiSWAP een opvolger van MetaSWAP in beeld, gebaseerd op SWAP [4,5]. Tegelijkertijd vinden ontwikkelingen plaats rond MODFLOW 6 en Ribasim. Dit artikel plaatst de modernisering van de SWAP-modelbasis (SWAP5) in die context. Wat verandert er aan de manier waarop de onverzadigde zone in regionale en landelijke modellen kan worden opgenomen? En wat vraagt dat van de modelbouwer?

## Een instrumentarium in ontwikkeling

De modellen voor onverzadigde en verzadigde grondwaterstroming en het oppervlaktewater hebben ieder hun eigen numerieke aanpak, ruimtelijke schematisatie en toepassingsgeschiedenis. Figuur 1 laat zien op welke delen van het watersysteem de modelcodes zich richten.

Binnen het Nederlands Hydrologisch Instrumentarium (NHI) zijn eind 2025 stabiele versies beschikbaar gekomen van iMOD Python, voor de opbouw van MODFLOW 6-modellen, en van de iMOD Coupler, voor de koppeling met MetaSWAP [1]. De overstap naar MODFLOW 6 in regionale toepassingen is daarmee een aandachtspunt geworden. Ook van Ribasim verscheen eind 2025 een stabiele versie. Die biedt volgens het NHI een basis voor het vervangen van MOZART, DM en SIMRES. Regionale waterbeheerders gebruiken Ribasim al samen met MODFLOW 6; de landelijke schematisatie moet nog worden aangescherpt [1].

MODFLOW 6 beschrijft de stroming in het grondwater; Ribasim berekent de waterbalans en waterverdeling in een netwerk van oppervlaktewateren [2]. De verschillende ontwikkelingen wijzen in de richting van een instrumentarium waarin gespecialiseerde modellen een deel van het watersysteem beschrijven en gegevens met elkaar uitwisselen. Dit zegt nog niets over de geschiktheid van iedere afzonderlijke combinatie.

![Figuur 1. Eén watersysteem, verschillende modeldomeinen.](figures/stromingen/FIG1_HYDROLOGICAL_DOMAINS.svg)

*Figuur 1. De hydrologische domeinen in een gekoppeld instrumentarium. SWAP/SWAP5 beschrijft de onverzadigde zone en de waterhuishouding van de vegetatie, MODFLOW 6 het grondwater en Ribasim het oppervlaktewatersysteem en de waterverdeling. De figuur is conceptueel; de schematisatie en feitelijke koppeling verschillen per toepassing.*

## Waarom een opvolger van MetaSWAP?

In 2024 bestond SWAP vijftig jaar. In Stromingen is daar in 2025 uitgebreid op teruggeblikt [3]. In die halve eeuw ontwikkelde SWAP (Soil Water Atmosphere Plant) zich tot een procesgebaseerd model voor de verticale waterbeweging in de bodem, in samenhang met verdamping, gewasontwikkeling, wortelwateropname, drainage en interactie met het grondwater.

Bij de toepassing van deze kennis in gebiedsmodellen ontstond behoefte aan een snellere beschrijving van de onverzadigde zone. MetaSWAP maakt daarvoor gebruik van een vereenvoudigde beschrijving van de bodemwaterhuishouding en een database met SWAP-berekeningen. Het is ontwikkeld voor grootschalige toepassingen, waarin veel bodemprofielen worden doorgerekend [8].

Het NHI maakte in 2025 bekend dat WENR en Deltares aan een opvolger voor MetaSWAP werken. SWAP vormt de basis. De nieuwe opzet moet ruimte bieden om, afhankelijk van de toepassing, meer procesdetail te behouden of een snellere rekenroute te gebruiken [4]. In de publieke communicatie over een NHI-webinar in april 2026 wordt MultiSWAP als opvolger van MetaSWAP aangeduid [5]. MetaSWAP zelf blijft tijdens de overgang relevant, zoals ook blijkt uit de combinatie met MODFLOW 6 waarvoor eind 2025 een stabiele koppeling beschikbaar kwam [1].

Daarmee zijn drie namen in omloop. SWAP is het model met de lange wetenschappelijke geschiedenis; SWAP5 duidt in dit artikel op de modernisering van de SWAP-modelbasis. MultiSWAP is de naam die het NHI voor de ontwikkeling van de opvolger van MetaSWAP gebruikt. De ontwikkelingen zijn met elkaar verbonden, maar de exacte productinbedding en beschikbare functionaliteit zijn niet zonder meer uit die namen af te leiden.

## Van zelfstandig modelprogramma naar modelcomponent

Een traditionele SWAP-berekening is in beginsel overzichtelijk. Voor een locatie worden de meteorologische gegevens, de eigenschappen van bodem en gewas en de onderrandvoorwaarden vastgelegd. SWAP voert de simulatie uit en de resultaten kunnen worden geanalyseerd. De uitvoering ligt binnen één modelprogramma.

In een gekoppelde berekening kan de onderrandvoorwaarde van het bodemprofiel mede worden bepaald door een grondwatermodel dat tijdens dezelfde simulatie rekent. Dat model moet op zijn beurt informatie krijgen over de wateruitwisseling met de onverzadigde zone. De twee componenten moeten deze hydrologische wisselwerking kunnen beschrijven zonder elkaars interne softwareopbouw te hoeven kennen.

SWAP5 wordt daarom zo opgebouwd dat de wetenschappelijke rekenkern duidelijker te onderscheiden is van de verwerking van gegevens, de uitvoering van het model en de koppeling met andere modellen. Figuur 2 schetst die verandering. De afzonderlijke onderdelen kunnen dan gerichter worden aangestuurd en getoetst, terwijl het model ook zelfstandig bruikbaar moet blijven. Het doel is de bestaande proceskennis in verschillende modelomgevingen inzetbaar te maken.

![Figuur 2. Van zelfstandig modelprogramma naar modulaire modelomgeving.](figures/stromingen/FIG2_STANDALONE_TO_MODULAR.svg)

*Figuur 2. Schematische overgang van een zelfstandige modeluitvoering naar een omgeving met afzonderlijke onderdelen voor berekening, gegevensafhandeling en koppeling. De figuur schrijft geen specifieke productiearchitectuur voor.*

Die opzet sluit aan bij de ontwikkeling rond MODFLOW 6. iMOD Python ondersteunt de voorbereiding van grondwatermodellen; de iMOD Coupler voorziet in de uitwisseling met andere modellen [1,6]. Ribasim heeft een eigen rol bij de berekening van oppervlaktewater en waterverdeling. Figuur 3 plaatst deze modelnamen in de context van de huidige overgang. Het schema maakt geen aanspraak op een formeel vastgestelde NHI-architectuur.

![Figuur 3. Terminologie tijdens de overgang.](figures/stromingen/FIG3_TERMINOLOGY_TRANSITION.svg)

*Figuur 3. Positie van de modelnamen tijdens de overgang. MetaSWAP blijft onderdeel van bestaande toepassingen; MultiSWAP wordt publiek als opvolger gepositioneerd. SWAP5 verwijst hier naar de modernisering van de SWAP-modelbasis. De precieze product- en projectinbedding moet bij publicatie worden afgestemd op actuele officiële documentatie.*

## Verschillende modellen, één waterhuishouding

Het verbinden van modelcomponenten roept hydrologische vragen op die een technisch werkende koppeling op zichzelf niet beantwoordt. Een eerste vraag is wat de uitgewisselde informatie voor ieder model betekent. In het voorbeeld van de bodemkolom moet het onverzadigde-zonemodel kunnen reageren op de door het grondwatermodel geleverde informatie; de resulterende wateruitwisseling moet ook hydrologisch passend in de grondwaterberekening worden verwerkt. Hetzelfde geldt voor de uitwisseling met oppervlaktewater.

Daarbij speelt de schaal van de beschrijving een rol. Een SWAP-profiel beschrijft verticale processen voor een locatie of een representatieve landeenheid. MODFLOW 6 beschrijft het grondwatersysteem in ruimtelijke elementen. Bij Ribasim vormt een netwerk het uitgangspunt. De schematisaties hoeven niet dezelfde ruimtelijke resolutie te hebben, zolang de gekozen modelopzet past bij de toepassing.

Ook in de tijd kunnen verschillen optreden. De veranderingen in bodemvocht tijdens een regenbui, veranderingen in het grondwater en ingrepen in het oppervlaktewaterbeheer hoeven niet op dezelfde tijdschaal te verlopen. De keuze van de tijdstappen en de wijze waarop de modellen tussentijds informatie uitwisselen, zijn daardoor onderdeel van de hydrologische schematisatie.

Het is dus van belang twee vragen uit elkaar te houden. Kunnen de componenten samen een berekening uitvoeren? En is de resulterende beschrijving van het watersysteem voldoende onderbouwd voor het beoogde gebruik? Een positief antwoord op de eerste vraag volstaat niet voor de tweede. De ruimtelijke schaal, de processen die voor de onderzoeksvraag bepalend zijn en de beschikbare gegevens spelen alle een rol in de beoordeling.

## Van werkende software naar gekwalificeerd gebruik

Voor een onderzoeker of waterbeheerder is het relevant te weten welke functionaliteit een model betrouwbaar kan bieden. Een nieuwe rekenroute kan technisch functioneren voordat voldoende is aangetoond voor welke toepassingen die route geschikt is. Binnen de ontwikkeling van SWAP5 wordt daarom onderscheid gemaakt tussen implementatie en kwalificatie.

Geautomatiseerde tests, referentieberekeningen, controles van de waterbalans en vergelijking met gedocumenteerd modelgedrag kunnen bij die kwalificatie verschillende functies vervullen. Ook de koppeling vraagt een beoordeling: een modelcomponent die zelfstandig is gekwalificeerd, is daarmee nog niet gekwalificeerd voor iedere toepassing met andere componenten.

![Figuur 4. Van technische implementatie naar gekwalificeerd gebruik.](figures/stromingen/FIG4_QUALIFICATION_PATH.svg)

*Figuur 4. De route van implementatie via kwalificatie naar gekwalificeerd en beheerd gebruik. Onderzoek staat daar afzonderlijk naast. De positie van een afzonderlijke functie volgt uit de kwalificatiebasis die bij publicatie van toepassing is.*

De ontwikkeling verloopt daarom in stappen. Voor sommige functies is een afgebakende toepassing al gekwalificeerd; voor andere loopt de kwalificatie nog of is verder ontwikkelwerk nodig. De langdurige ontwikkeling van SWAP biedt daarbij een waardevolle basis voor de modernisering. Wel moet telkens duidelijk zijn wat voor de nieuwe modelomgeving is getoetst en waar de toepassingsgrenzen liggen.

## Detail en rekentijd

Een regionale of landelijke toepassing vergt vaak berekeningen voor veel bodemprofielen en perioden of scenario's. De keuze voor een bepaalde beschrijving van de bodemwaterhuishouding heeft daardoor niet alleen hydrologische gevolgen, maar beïnvloedt ook de rekentijd. De mogelijkheid om rekenroutes met verschillende eisen aan detail en snelheid te gebruiken is dan ook expliciet genoemd in de NHI-ontwikkeling rond MultiSWAP [4].

Meer detail is van waarde als het bijdraagt aan de beantwoording van de onderzoeksvraag. Een snellere route kan aantrekkelijk zijn wanneer veel berekeningen nodig zijn, mits deze voor het beoogde gebruik is gevalideerd. Die afweging kan per toepassing verschillen.

Een modulaire modelbasis kan helpen om de keuze voor hydrologische processen, de wijze van numeriek rekenen en de uitvoering van een gebiedstoepassing afzonderlijk vast te leggen. Dat is ook praktisch: bij een onverwachte uitkomst is het van belang te kunnen achterhalen welke modelversies en instellingen zijn gebruikt en of het verschil te maken heeft met een rekenkern, de schematisatie of de uitwisseling tussen modellen. Reproduceerbaarheid vergt daarom naast de rekenkernen ook toegankelijk versiebeheer, passende documentatie, herstartmogelijkheden, modelgegevens en tests.

## De stand van de ontwikkeling

### Kader 1. Een momentopname van SWAP5 op 16 oktober 2026

Dit kader beschrijft de situatie op commit `a86da5b6` [7]. Het maakt geen aanspraak op actualiteit na die datum. De bevroren Status-A-basis en later toegelaten uitbreidingen hebben ieder hun eigen toepassingsgrenzen.

- **Bodemwaterberekening:** de referentieoplosser voor de vergelijking van Richards, herstart vanaf een vastgelegde toestand en uitvoering van meerdere bodemkolommen waren voor afgebakende configuraties gekwalificeerd.
- **Aanvullende processen:** er waren begrensde uitbreidingen voor onder meer meteorologische invoer, gewasontwikkeling (met oogst en opvolgend gewas), wortelopname, macroporiën, vorst en verschillende routes voor stoftransport en stikstof. Daarmee waren niet alle historische SWAP-keuzes overgenomen.
- **Grondwaterkoppeling:** er waren technische koppeltrajecten en begrensde kwalificatiebewijzen voor SWAP5 en MODFLOW 6. Die kwalificatie gold niet automatisch voor een algemene grondwaterkoppeling, een volledige iMOD Coupler-productdriver of landelijke toepassing.
- **Nog te beoordelen of verder te ontwikkelen op die datum:** onder meer dagelijkse adaptieve worteldichtheid, bredere irrigatie-integratie, persistente bron- en oppervlaktewatermassa voor stoffen, hysterese, delen van de historische invoer en uitvoer, faseovergangen en nog niet toegelaten combinaties.

Het verschil tussen een beschikbare functie en een gekwalificeerde toepassing is bijvoorbeeld zichtbaar bij gewasrotatie en stoftransport. Dat er op deze peildatum routes bestonden voor oogst, braak en een opvolgend gewas betekende nog niet dat iedere historische kalenderconfiguratie was toegelaten. Bij stoftransport gold evenmin dat een gekwalificeerde configuratie zonder nadere beoordeling kon worden uitgebreid met andere bronnen, bergingen of randvoorwaarden.

*Redactioneel: dit kader moet worden vervangen door een opnieuw uit de geldende canonieke kwalificatiebasis afgeleide momentopname vlak voor indiening. Er zijn sinds 16 oktober nieuwe toelatingen. Deze historische opsomming is geen overzicht van wat in december 2026 ontbreekt.*

## Wat betekent dit voor de hydrologische praktijk?

Met MultiSWAP wordt gewerkt aan een opvolger voor MetaSWAP, op een moment waarop ook de modellen voor grondwater en oppervlaktewater in ontwikkeling zijn. Voor de modelbouwer biedt een modulaire inrichting de mogelijkheid om modelcomponenten en hun onderlinge uitwisseling gerichter te beschrijven en te onderzoeken. Dat schept ruimte voor verschillende toepassingen, maar de geschikte modelopzet moet per toepassing worden onderbouwd.

Voor verder onderzoek liggen er nog vragen rond de koppeling tussen modellen, ruimtelijke en temporele schaal, numerieke robuustheid, rekentijd en de wisselwerking tussen bodem, vegetatie, grondwater en oppervlaktewater. Met een nieuwe softwareomgeving zijn die vragen niet beantwoord. Zij kan wel helpen de berekeningen waarmee ze worden onderzocht afzonderlijk te organiseren en reproduceerbaar te maken.

Daarmee krijgt de modernisering van SWAP een bredere betekenis dan die van een nieuwe versie van een bestaand model. Voor de dagelijkse praktijk zal uiteindelijk bepalend zijn of de gekozen combinatie van modellen een onderbouwde beschrijving van de waterhuishouding oplevert, of de berekening navolgbaar is en of duidelijk is binnen welke toepassingsgrenzen de uitkomsten kunnen worden gebruikt.

## Bronnen voor deze werkversie

[1] NHI (2026). Nieuwe releases voor modelsoftware, 10 juni 2026. https://nhi.nu/nieuwsoverzicht/nieuwe-releases-voor-modelsoftware/

[2] NHI. Ribasim. https://nhi.nu/modelcode/ribasim/

[3] Heinen, M., Mulder, M., Hack-ten Broeke, M., Bartholomeus, R. en Van Dam, J. (2025). SWAP 50 jaar. Stromingen, editie 1, 2025. https://nhv.nu/kennis/stromingen/swap-50-jaar/

[4] NHI (2025). Nieuwe module voor onverzadigde zone, 18 juni 2025. https://nhi.nu/nieuwsoverzicht/nieuwe-module-voor-onverzadigde-zone/

[5] Het Waterschapshuis (2026). NHI-webinar #4: MultiSWAP: opvolger van MetaSWAP, webinar van 15 april 2026. https://www.hetwaterschapshuis.nl/nhi-webinar-4-multiswap-opvolger-van-metaswap

[6] NHI. iMOD5 en iMOD Suite. https://nhi.nu/tooling/imod-5-en-imod-suite/

[7] SWAP5 repository. Post-Status-A current canonical state, historische momentopname op commit a86da5b6931b15ef8a5432fd03adc30a72491b65, geraadpleegd 16 oktober 2026. https://github.com/abhedwig-cell/SWAP5/blob/a86da5b6931b15ef8a5432fd03adc30a72491b65/docs/status-a/POST_STATUS_A_CURRENT_STATE.md

[8] Van Walsum, P.E.V., Kok, H. en Leander, R. (2026). MetaSWAP V9: theory and model implementation. Deltares, 1 maart 2026. https://www.deltares.nl/expertise/publicaties/metaswap-v9-theory-and-model-implementation

## Redactionele notities voor indiening

1. De terminologie SWAP5, MultiSWAP en MetaSWAP moet vlak voor indiening worden gereconcilieerd met de actuele project- en publieke autoriteit. De titel legt de nadruk op MultiSWAP als publiek benoemde opvolger, niet op een formele identiteit van MultiSWAP en SWAP5.
2. Kader 1 is bewust historisch gebleven. Herbouw het vanuit de dan geldende canonieke kwalificatiebasis; de werkversie van oktober beschrijft niet de stand van december. De huidige Status-A-documentatie bevat na oktober tal van begrensde toelatingen. Een afzonderlijke actualisatie moet de eigenaar, scope en relevante bron per claim verifiëren.
3. De tekst mag niet worden uitgebreid met P1-resultaten over de transactionele moderniseringsmethodiek.
4. De tekst mag niet worden uitgebreid met PUB-GC-resultaten over koppelsemantiek, response-identiteit, convergentie of whole-window exchange.
5. De schaalparagrafen mogen niet worden uitgebreid met PUB-SG-resultaten over equivalente kolommen of transferability.
6. De paragraaf over rekentijd mag geen P2-, DIFFICULTY- of ROM-resultaten bevatten.
7. Voor indiening moeten alle externe bronnen opnieuw op actualiteit worden gecontroleerd. De oorspronkelijke NHI-nieuwsoverzichtpagina (eerdere bron 5) kon bij deze herlezing niet worden geopend; de officiële webinar-aankondiging van Het Waterschapshuis is een directe aanvullende terminologiebron.
8. De vier conceptuele figuren zijn ongewijzigd. Controleer hun labels en bijschriften bij de uiteindelijke status- en terminologieactualisatie. Maak daarna de Word-versie met het auteursjabloon van Stromingen (https://nhv.nu/auteursinstructies/) en laat de coauteurs tekst, figuren en publicatieafbakening goedkeuren.
