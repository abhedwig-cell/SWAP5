# MacroporiÃ«n v5: dekkingsmatrix en publiek invoercontract

**Status: voorgesteld invoercontract, bron- en bewijsinventaris.** Deze werkfase
implementeert geen publieke v5-adapter en verandert geen fysica, runtime,
solverpolicy of budget. Er zijn geen modelperioden, native routes of compilaties
uitgevoerd voor deze inventarisatie.

De exacte basis is canonical `c44348fda5bab6acbd7bbfcc8ce5f17a125dcf41`, na de
non-macro-release06. De productiebron is nog
`9e246577a1246a7d97f18cefd06d4b7f48cea169`. De bestaande bounded macrotoelating
is vastgelegd in de [INTEGRATION05-toelating](https://github.com/abhedwig-cell/SWAP5/blob/1efcbdac76287ab4f680b3b2e4e3211af7e57b49/integration/macro-integration05/CANONICAL_ADMISSION_RECEIPT.json).
De [actuele non-macro-release](RELEASE06_PRACTICAL_USER_ROUTE.md) blijft afzonderlijk.

De machineleesbare [matrix](https://github.com/abhedwig-cell/SWAP5/blob/codex/macro-route06-contract/integration/macro-route06/COVERAGE.json),
[bronfeiten](https://github.com/abhedwig-cell/SWAP5/blob/codex/macro-route06-contract/integration/macro-route06/SOURCE_FACTS.json) en het
[contract](https://github.com/abhedwig-cell/SWAP5/blob/codex/macro-route06-contract/integration/macro-route06/PUBLIC_V5_INPUT_CONTRACT.json) leggen
de precieze betekenis van onderstaande samenvatting vast. Bronfeiten noemen
commit, bestand of oorspronkelijk ZIP-lid, hash, regel en tekstanker.

## Wat de bestaande kwalificatie betekent

`MACRO_CORE_READY=true` en `MACRO_INTEGRATED_READY=true` gelden voor de expliciete
hydraulic-potential-wall-v5-kern binnen de toegelaten scope. De oorspronkelijke
481-daagse toepassing kwalificeert geselecteerde water-, kalender-, vaste
gewasinvoer-, Rutter/Boesten- en drainageprocessen, met onafhankelijke voorraad,
volledige native ketens en eigen koude herstart. De periode bestaat uit echte
gekoppelde native voortzettingen; zij wordt niet hernoemd tot Ã©Ã©n ononderbroken
481-daagse native procesaanroep.

Een geteste broncodeoptie, geldig configuratieobject of geaccepteerd numeriek
invoerbereik is geen bewijs voor iedere oorspronkelijke projectcombinatie.
De publieke generieke projectlezer staat momenteel `SWMACRO=0` toe. De oude
geregistreerde Python-Andelst-donorroute is geen publieke v5-route. Beide feiten
blijven behouden.

## Dekkingsmatrix

De eerste tien regels verdelen alle **42** velden die de oorspronkelijke
`read_macropore` daadwerkelijk leest. Dit is een complete readerinventaris;
de volledige historische combinatie-/toepassingsnoemer blijft gedeeltelijk.
De oorspronkelijke B0-reader is inventarisautoriteit, geen vervanging van een
exacte gecorrigeerde B1-referentie of van het afzonderlijke v5-model.

| ID | Familie / oorspronkelijke invoer | Actueel bewijs en grens | Eerste voorgestelde publieke v5-scope |
| --- | --- | --- | --- |
| M01 | `SWMBF`, `NKWT`: onmiddellijke bypass of kinematische golf | Standaardconfiguratie en v5-ratepoort eisen `SWMBF=1` | Alleen 1; golf 2 en actieve `NKWT` weigeren |
| M02 | `SWABS`: sorptiviteit of diffusie | Expliciete v5-law binnen de bestaande SWABS1-scope; andere benoemde operators hebben eigen rollen | Alleen expliciet v5/1; geen impliciete standaard-v1-selectie |
| M03 | `SWSEP`: Ernst/Youngs | Geselecteerde oorspronkelijke binding gebruikt 1; een bronargument voor 2 is geen v5-toepassingsbewijs | Alleen de geselecteerde 1-scope |
| M04 | Raster, domeinen, statische poriÃ«n, polygonen en deklaag | Getypeerde volumes/fracties aanwezig; geselecteerde geometrieÃ«n bewezen | Alleen aantoonbaar genormaliseerde, gekwalificeerde geometrie; deklaag niet stilzwijgend activeren |
| M05 | Interne-opvangverdeling en optionele geometrie | Geselecteerde oorspronkelijke afleiding beschikbaar | Alle actieve velden/defaults en domeinfracties expliciet afleiden |
| M06 | Plasdrempel, wanduitwisseling, minimumvoorraad en `SWDARCY` | v5-uitwisseling en voorraadbegrenzing bewezen binnen de gekozen scope | Eerste doel: drempel 0, Darcy 1; geen fluxreductie om acceptatie af te dwingen |
| M07 | Snelle drainage en aangesloten niveaus | Geselecteerde Ã©Ã©n-niveaubinding en actuele afvoer bewezen | Geen stilzwijgende reductie van meerdere niveaus naar niveau 1 |
| M08 | Krimp: bodemsoort, invoertype, typische punten en parameters | Geselecteerde klei/Kim-dynamiek bewezen met geÃ¯nitialiseerde parameters | Ruwe typische punten niet rechtstreeks als Kim-coÃ«fficiÃ«nten doorgeven |
| M09 | `SWSORP`, `SORPFACPARL`, `SORPMAX`, `SORPALFA` | Geselecteerde expliciete v5-coÃ«fficiÃ«nten bewezen; generieke betekenisvertaling ontbreekt | Actieve v5-parameterbetekenis afzonderlijk aantonen; oorspronkelijke dummies niet ongemerkt actief maken |
| M10 | `SWBMA` en oorspronkelijke gedetailleerde uitvoer | Native/diagnostische kernuitvoer is geen BMA/BAL/CSV-formaatkwalificatie | Onondersteunde uitvoervraag weigeren |
| M11 | Oorspronkelijke initialisatie en `SWINCO` | Task1-orakel stopt vÃ³Ã³r dynamiek; geselecteerde getypeerde initialisatie en eigen native herstart bewezen | Eigen gevalideerde omzetting; oorspronkelijk restartbestand niet als v5-native behandelen |
| M12 | Gezamenlijke residualen, voorraad en rollback | Bounded same-state-, massabehoud-, echte strengere afwijzing en kleinere retry bewezen | Alle bestaande acceptatiecriteria behouden |
| M13 | Actieve topinstroomherverdeling tussen domeinen | Volledige actieve afgeleide niet gekwalificeerd; onbeschikbaarheid blijft weigering | Niet activeren via invoer of een bevroren/fallback-afgeleide |
| M14 | Rutter/Boesten, vaste gewaskalender en gebeurtenissen | Geselecteerde 481-daagse water-/kalenderscope, inclusief canopy en oogst, bewezen | Zelfde expliciete samengestelde state en kalenderbinding |
| M15 | Dynamische gewasgroei/WOFOST en wortelgeheugen | Geen algemene macro-groeimodelkwalificatie | Afzonderlijk toekomstig proces-/state-/watercontract |
| M16 | Warmte | Oorspronkelijk Andelst vraagt `SWHEA=1`; de macro-kernpoort weigert actieve temperatuurstate | Eerste volledige-projectscope vereist 0; warmte 1 niet stilzwijgend uitschakelen |
| M17 | Sneeuw en vorst | Oorspronkelijke bron weigert macro+vorst expliciet; huidige macro-bootstrap weigert beide | Vorst is historische uitsluiting; sneeuw is een nog ongekwalificeerde samenstelling |
| M18 | Opgeloste stoffen en age | Oorspronkelijke macro-reader weigert `SWSOLU>0`; huidige standaardroute bevat die state niet | Alleen 0; een toekomstige uitbreiding is afzonderlijke wetenschap |
| M19 | Andere hydraulische modellen, hysterese en aanvullende stress | Huidige macro-poort begrenst de constitutieve/statefamilies | Alleen de verklaarde default-MvG-scope; bronbeschikbaarheid is geen toelating |
| M20 | Ondergrens, interne GWL en externe koppeling | Geselecteerde interne GWL/drainage bewezen; interne bottom-ID 2/3/7 hebben beperkingen | Eerste oorspronkelijke-projectdoel: expliciet gemapte impliciete-Cauchy-scope; geen enum-intcast of MODFLOW-promotie |
| M21 | Meerdere tiles/parallelle workers | Huidige macro-bootstrap eist Ã©Ã©n tile en Ã©Ã©n worker | SeriÃ«le scope; workerisolatie is geen parallelkwalificatie |
| M22 | Native toestand en cumulatieve uitvoerhistorie | Geselecteerde eigen v5-native en 481-prefix bewezen; originele macro-IO bij `SWINCO=3` meldt een beperking | Passend volledig compound container en aparte prefixbinding |
| M23 | Publieke oorspronkelijke-projectroute | Generieke reader en oorspronkelijke uitvoerselectie weigeren macro; v5-kern is getypeerd beschikbaar | Adapter nog te implementeren en kwalificeren |
| M24 | Historische/wetenschappelijke dekking | B0/B1/v5 en bewuste fysische verschillen hebben afzonderlijke rollen | Noemer en referentiegevallen vooraf vastleggen; geen statuspromotie |

### Drie vertaalrisico's die eerst moeten worden gesloten

1. **Warmtescope.** Het oorspronkelijke Andelst-project heeft `SWHEA=1`. Het
   481-daagse water-/kalenderbewijs kwalificeert geen ongewijzigde volledige
   uitvoering van dat project met warmte. De eerste voorgestelde volledige
   publieke projectscope accepteert dit bestand dus niet. Een later expliciet
   water-only afgeleid invoergeval behoudt zijn eigen identiteit, exact verschil
   en benodigde mappingkwalificatie. Deze werkfase maakt zo'n geval niet.
2. **Krimpparameters.** De onderzoeksbrug gebruikt geÃ«xporteerde parameters nÃ¡
   oorspronkelijke initialisatie. `SwShrInp=2` beschrijft typische punten;
   rechtstreeks `ShrParA` uit de SWP als `kim%alpha_k` gebruiken is niet daarmee
   bewezen. Ook laat de reader invoertype 3 toe terwijl de voorbeeldtekst alleen
   1/2 beschrijft. Dat is een te classificeren referentietak, geen automatisch
   nieuwe ondersteunde optie.
3. **Sorptiviteit.** Bij oorspronkelijk `SWSORP=1` beschrijft de voorbeeldinvoer
   `SorpMax` en `SorpAlfa` als dummies. De huidige geselecteerde v5-brug geeft
   expliciete waarden door en de getypeerde seed-law gebruikt die coÃ«fficiÃ«nten,
   zonder een ruwe `SWSORP`-dispatch. Een publieke adapter moet de actieve v5-
   parameterbetekenis vastleggen en bewijzen. Dit document wijzigt de bestaande
   v5-law niet en verklaart geen algemene SWSORP1/2-gelijkwaardigheid.

## Voorgesteld publiek invoercontract

### Expliciete ingang en eigenaar

Doel is een expliciete uitbreiding van het bestaande oorspronkelijke-project-
commando, bijvoorbeeld `--macro-profile <manifest>`. **Deze spelling is een
voorstel en bestaat nog niet als werkende CLI-optie.** De manifestkeuze bevat
de fysieke operator `hydraulic-potential-wall-v5` en de begrensde scope. Alleen
`SWMACRO=1` of een numerieke performancepolicy mag v5 niet selecteren.

De uitvoering blijft achter de bestaande Full Richards/FMR-bootstrap en het
bestaande transactionele mechanisme. Een compound canopy/Boesten-profiel gebruikt
de daarvoor geschikte getypeerde owner en bestaande certified-surface-native
adapter. Geen terugval op de oude donor-macroroute of permanente tweede runtime.

Macro0 blijft de bestaande publieke route. Macro0 met een tegenstrijdig actief
v5-manifest wordt geweigerd; er wordt geen inactieve macrostate aangemaakt.

### Invoer, afleiding en fysieke identiteit

De adapter bewaart alle oorspronkelijke invoerbytes en hashes en inventariseert
alle actieve selectors, tabellen en verwezen bestanden. Duplicaten, ontbrekende
actieve invoer, externe ontsnappende paden en onbekende actieve velden weigeren
vÃ³Ã³r dynamiek of publieke state/uitvoer. Defaults worden aan de echte bron en
initialisatie gebonden; een commentaarregel alleen is geen defaultautoriteit.

Een expliciete vertaallaag scheidt ruwe invoer, afgeleide materiaalparameters,
dynamische begintoestand, forcing, numerieke policy en uitvoer. Zij legt units,
tekens, node/layer/domainmappen en de basis voor volumes/oppervlakken vast.
`VlMpStSs` is bijvoorbeeld een fractie, niet het waterdieptevolume van iedere
cel. Interne ondergrens-ID's zijn geen generieke raw-SWBOTB-aliases.

Actieve v5-sorptiviteitsparameters worden als zodanig verklaard. Originele
dummies krijgen geen verborgen nieuwe betekenis. Materiaal-ID's worden
onveranderlijk aan hun echte parameters/bron/layout gebonden: de bewijs-ID
509801 is geen standaard-ID voor gebruikersprojecten en geen conversie-ID voor
een oudere fysieke state.

Het bestaande Task1-exportprogramma is een onafhankelijk brongebonden
initialisatie-orakel dat vÃ³Ã³r dynamiek stopt. Het is geen publieke mapper en
geen toestemming om onderzoeksprogramma's als productieruntime te gebruiken.
De eerste implementatiestap moet de nieuwe herbruikbare omzetting aantonen
tegen zo'n onafhankelijk orakel en de equivalente direct getypeerde v5-configuratie.

De eerste doel-envelope houdt `SWKIMPL=0`, `SWMBF=1`, `SWABS=1`, `SWSEP=1`,
`SWDARCY=1`, `SWSOLU=0`, `SWHEA=0`, `SWSNOW=0`, `SWFROST=0`, default-MvG en
de expliciete geselecteerde fixed-crop/drainage/geometriescope aan. Alleen
waarden binnen een daadwerkelijk gekwalificeerde mapping-envelope mogen later
een publieke uitvoering vrijgeven. Deze opsomming is geen nieuwe algemene
invoerkwalificatie en heft de huidige macro1-weigering niet op.

### Acceptatie, budgets en publicatie

Iedere aanvaarde stap behoudt de complete actuele matrix- en macroresidualen
op dezelfde teruggegeven toestand, gelijke/tegengestelde uitwisseling en een
onafhankelijke voorraadbalans. Matrix, macro, pond en canopy worden op hun juiste
basis Ã©Ã©n keer geboekt. Sorptiviteits- en geometriehistorie zijn geen extra
waterreservoirs. Afwijzing/censoring laat de gecommitteerde owner en publieke
uitvoer ongemoeid; een kleinere retry begint vanaf dezelfde echte checkpoint.

Elke native route blijft beperkt tot 20 seconden. Gewone compilaties houden 20 s,
de bestaande grote backend/bootstrap/originele-caller-uitzonderingen 60 s. De
oorspronkelijke geselecteerde Newton-, backtrack-, DTMIN-, DTMAX-, lokale,
temporele en periodebudgetten blijven behouden; strengere expliciete grenzen
worden niet automatisch verhoogd. De 300 s-controller van een afzonderlijke
non-macro-route verleent geen macro-uitzondering. Geen bron-/fluxreductie om
acceptatie af te dwingen. Ontbrekende metingen zijn geen nul en onvoltooide
routes zijn geen PASS.

Een controller mag voltooide native intervallen ketenen met echte state- en
prefixcontinuÃ¯teit. Een beÃ«indigde/onvolledige proef mag geen gedeeltelijk
succes of nieuwe publieke toestand opleveren. Dezelfde bestaande kern blijft
eigenaar van fysische tijd; de invoeradapter introduceert geen verplichte
middernacht, dagduur of vaste kalenderoorsprong.

### Herstart en uitvoer

Herstart valideert operator, materiaal, bron-/invoer-/forcingidentiteit, raster,
layout, complete stores/historie, lineage/revisie, CRC en de exacte native tijd.
Een oorspronkelijk `.end`/`macro.bin`-bestand is geen v5-native owner. Oudere
operators en hun states worden niet door een nieuwe ID hernoemd. Compound state
mag niet in een standard-only container worden afgevlakt. Onvertegenwoordigde
warmte-, gewas- of chemische state blijft een weigering.

Fysische koude continuÃ¯teit en cumulatieve uitvoerhistorie zijn aparte
verplichtingen. Zonder bewaard oorspronkelijk balansanker en volledige prefix
kan hoogstens een expliciete intervalbalans worden gerapporteerd. De huidige
macro0-uitvoerlezer weigert macro; BMA/BAL/CSV en hun cadences worden dus niet
automatisch onderdeel van de nieuwe route. Onondersteunde uitvoer wordt gemeld
en geweigerd, niet genegeerd.

## Geselecteerde vervolgstappen en status

1. Eerst Ã©Ã©n echte, brongebonden invoer-/materiaal-/initialisatie-/forcingmapping
   aantonen tegen Task1 en direct getypeerde v5, inclusief de bovenstaande
   betekenisverschillen. Geen nieuwe periode zolang die gates openstaan.
2. Dan kleine echte productie-entrygevallen O0/O2, betekenisvolle weigeringen,
   rollback/directe kleinere retry en eigen volledige compound-native cold.
3. Daarna Ã©Ã©n korte oorspronkelijke voortzetting over een forcing-/kalendergrens.
4. Alleen bij relevante veranderde afhankelijkheden Ã©Ã©n gemotiveerde volledige
   representatieve periode en kwalificatie op de echte canonical-postimage.

De huidige werkfase valideert de matrix/bronbinding/contractconsistentie en
documentatie. Nieuwe fysische, O0/O2- of toepassingskwalificatie is niet
geselecteerd: de runtime is ongewijzigd. Bestaand bewijs blijft bij zijn echte
oorspronkelijke bron en scope; oude afgesloten owners worden niet op een
geprojecteerde HEAD uitgevoerd.

`MACRO_EXTENDED_READY=false`, `MACRO_HISTORICAL_COMPLETE=false` en
`MACRO_SCIENTIFIC_EQUIVALENCE=NOT_QUALIFIED` blijven staan. Historische uitbreiding
krijgt per geselecteerde tak een exacte B0/B1/v5-referentie, bedoelde wet,
benodigde testcase, observabelen en foutbudget. Een bewuste v5-wijziging wordt
niet als letterlijke legacy-gelijkwaardigheid verkocht; oorspronkelijk geweigerde
solute-/vorstcombinaties worden geen ontbrekend historisch ondersteunde functies.
