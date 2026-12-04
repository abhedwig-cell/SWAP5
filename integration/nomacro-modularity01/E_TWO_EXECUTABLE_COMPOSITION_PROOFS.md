# E — Twee werkelijk uitgevoerde compositieproeven

Fysische productiebron is exact canonical33000391f7a6. Alleen onafhankelijke
researchtools zijn toegevoegd. COMPOSITION_RESULTS.json bevat de zes oorspronkelijke
runreceipts met echte commandoregels, compilerprofielen, build-/inputbinding en
timings. Raw evidence wordt éénmaal bewaard via RAW_EVIDENCE.json. Het reproduceer-
pad gebruikt tools/modularity01/{materialize,compose,observe,drain_component}.py.

## Proef1: tillage, hydraulica, drainage

Exacte behouden input: model1-redist2-calendar-depths5-drain1-bottom6 uit commit
cfb0527cbe653c075ae9bd41ebe6e2ae66858d71, TILLAGE48_DISCOVERY_AND_REFERENCE_COMPONENT_RAW_V1,
member work/tillage48-inputs-v1/. Alle geselecteerde bestanden zijn tegen originele
memberhashes gecontroleerd; geen synthetische parameters opnieuw bedacht.
Beleid: saturated redistribution reference48, configured-dtmax-physical-growth-v2,
tillage-strict-water-1e-12-pond-jacobian48-v2, original-output.

| Controle | O0 | O2 |
|---|---:|---:|
| Werkelijke aaneengesloten dagen |35|35|
| Exacte cold windows |1→4,10→13,30→35 plus4→6,14→16|zelfde|
| Drainage-uitstroom, cm |0.8650655114131651|zelfde|
| Dagelijkse onafhankelijke Decimal80-waterfout max, cm |5.89331e-13|zelfde|
| Cumulatieve waterfout max, cm |4.55733e-13|zelfde|
| Onafhankelijk gecontroleerde native nodes |3955|3955|
| Dichtheidswet fout max |0|0|
| MvG-parameter relatieve fout max |5.00668e-15|zelfde|
| Extra26/27-cachefout max |0|0|
| Retentiewet theta(h) fout max |0|0|
| Dagen met dichtheidsverandering / regenreconsolidatie |26 /19|zelfde|

De observer leest de feitelijke native binary met struct, zonder production-
parser of hydraulische functie. Hij rekent rho-event/reconsolidatie en de zeven
MvG-parameters opnieuw uit, controleert PARAMVG→node-COFGEN, de extra26/27-
kritische sectie en theta(h), en vergelijkt h met geaccepteerde receiptstate.
Een bewust onvernieuwde verzadigingsparameter wijkt0.0964173333 af en wordt
als fout onderscheiden. Dit is een negatieve observercontrole, geen claim dat
een coherent CRC-herberekend corrupt checkpoint door productie is getest.

Daarnaast is de letterlijke oorspronkelijke drainflux_basic plus oorspronkelijke
AFGEN op O0/O2 gecompileerd met een expliciete geïsoleerde global fixture.
Zes analytisch berekende drainage/infiltratie- en verbodsgrensgevallen geven
exact0 fout; verkeerde weerstand wordt gedetecteerd. In de volledige trajecten
is drainage actief en exact gelijk aan de twee uitgaande receiptfluxen.
Beperking: de afzonderlijke interne modelsubsteps en de verticale transmissiviteits-
verdeling zijn niet volledig onafhankelijk opnieuw doorgerekend.

Koude voortzetting vergelijkt alle relevante fysieke daily fields, met alleen
worker-local revision apart gevalideerd. De optionele uitgebreide tillage-state
verschijnt alleen op publicatiedagen; die wordt niet als verdwenen fysica
geïnterpreteerd. Op elk koude eindpunt zijn result.end én volledige macro.bin
bytegelijk. Alle35 warme endpoints blijven als raw bewijs beschikbaar.

Selectiereview vond dat de eerste drie cold windows nog geen **volgend**
mechanisch event doorkruisten. Daarom zijn aanvullend4→6 en14→16 uitgevoerd
op ieder exact bestaand O0/O2-bundle: day5 en day15 liggen binnen die windows.
Alle fysieke receipts en volledige native eindpunten zijn exact. Er zijn geen
warme dagen of compilaties herhaald. De oorspronkelijke selectie en deze
gerichte aanvulling staan apart in EVENT_RESTART_RESULTS.json; de aanvullende
raw bytes hebben een eigen EVENT_RESTART_RAW.json/ZIP, zonder oude evidence
te herschrijven.

## Proef2: crop/root, numerieke warmte, water

Geregistreerde onveranderde Hupsel-input, model HYBRID_HUPSEL_WATER,34nodes,
dagelijkse oorspronkelijke numerieke policy en originele warmte. Eerst365dagen
O0/O2 met cuts149→153 en180→185. Die draaien daadwerkelijk uptake en eenvoudige
maïsfenologie, maar WRT=0 hoort bij die eenvoudige cropmodus. Een observer die
WRT>0 als universele eis stelde faalde terecht als **observer**, niet als model.
Die oorspronkelijke resultaten en fout blijven behouden.

Daarom aanvullend de bestaande exacte O0/O2-bundles gebruikt voor de volledige
1096-daagse rotatie, met koude windows149→153,530→535,900→905. Geen nieuwe
compilatie of productiecode voor die aanvulling.

| Controle | O0 | O2 |
|---|---:|---:|
| Volledige rotatiedagen |1096|1096|
| Dagen met actieve transpiration |623|623|
| Max transpiration, cm/dag |0.690148388411|zelfde|
| Max werkelijke LAI |5.6|zelfde|
| Max werkelijke wortelmassa, kg/ha |1453.401102107042|zelfde|
| Rechtstreeks uit oorspronkelijke END gelezen temperatuurwaarden |238|238|
| Cold volledige native en fysieke receipts |exact|exact|
| Dagelijkse Decimal80-waterfout max, cm |9.99765498e-11|zelfde|
| Totale prefixfout max, cm |2.6692277665e-10|zelfde|

De observer leest de oorspronkelijke Fortran sequential recordstructuur en
SWEND/filter/grid/snow/reduction/hysteresis/heat-selectors vóór TSOIL, en bewaart
de volledige34temperaturen op zeven cold/endpoints. Temperatuur verandert;
opname, LAI, ontwikkelingsstadium en worteltoestand zijn actief.
De numerieke warmte/water/root-koppeling werkt voor deze rotatie, maar volledige
energiebalans of algemene warmte-PDE-equivalentie is hier niet gekwalificeerd.
Dagforcing wordt binnen de donor met oorspronkelijke subdagstappen verwerkt;
de buitenste hostinterface blijft daggebonden.

## Werkelijke negatieve controles en rollback

In alle zes trajecten:

1. Native inhoud in ZIP gewijzigd, ZIP-CRC geldig maar manifestinhoud fout:
   publieke verify_checkpoint weigert de identiteit/dag/content.
2. Na een geldige cold restore1cm extra invoer geïnjecteerd aan de kernel-
   kandidaatinterface: kernel weigert; accepted ownerday/revision/stocks/head
   blijven gelijk; geen accepted ZIP verschijnt; private donorworker wordt gestopt.

Dit bewijst fail-closed **buitenste transactie en isolatie** voor deze interface,
niet in-place rollback van alle private donorarrays of iedere Richards-substep.
Daarvoor blijft gericht bestaand of aanvullend niveauB-bewijs nodig.

De cumulatieve Hupsel-waterfout is groter dan1e-10 cm. De bestaande dagelijkse
guard wordt niet versoepeld en slaagt; een aanvullende eis dat iedere integrale
prefix≤1e-10 is **niet aangetoond**. Geen positief integraal certificaat hieruit.
Uitgesloten SWTILL1/SWBOTB9:0 modelruns.

## Reproductie

Vanaf deze branch met Python3 en GNU Fortran/GCC16.2, PATH met de MSYS2ucrt64-bin:

```text
python -B tools/solute/run_water.py --prepare-sources --no-macro-release --reference-work WORK/provider
python -B tools/modularity01/materialize.py WORK/tillage
python -B tools/modularity01/compose.py --proof tillage --input WORK/tillage/input --provider WORK/provider --build BUILD/tillage --output WORK/tillage-O0 --opt O0
python -B tools/modularity01/compose.py --proof crop --provider WORK/provider --build BUILD/crop --output WORK/crop-O0 --opt O0
python -B tools/modularity01/compose.py --proof crop --provider WORK/provider --build BUILD/crop --output WORK/crop-full-O0 --opt O0 --reuse-build --crop-full
```

Herhaal met O2 en eigen nieuwe output/buildpaden. observe.py verwacht de genoemde
WORK/tillage-O0/O2 en WORK/crop-full-O0/O2-mappen. Registreer disposable output
volgens de gedeelde storagepolicy; voer niet in een andere chats active resource uit.
Grote bronarchieven blijven in Git; de materializer extraheert één input.
