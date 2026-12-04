# A — Werkelijke modulekaart

Onderzocht: canonical 33000391f7a654756ba63d07b06fd9730536bb08, 4 december 2026.
Dit is een broncodegestuurde architectuurbeoordeling, geen wetenschappelijke
releasekwalificatie. ACTUAL_SOURCE_EDGES.json bevat de daadwerkelijke USE/call-
regels met bestands-SHA's uit de gecompileerde donor en oorspronkelijke provider.

## Twee werkelijk verschillende grenzen

De geteste publieke nonmacro-route is tools/solute/run_water.py →
app/hybrid_water/daily_host.py → gegenereerde day_donor + day_kernel.
De donor voert de historische Richards- en procesvergelijkingen uit; de kernel
accepteert een samengevat kandidaatresultaat transactioneel. main.f90 roept
sample_reference_floor_interval en commit_reference_floor_candidate aan.
Dit is geen bewijs dat alle donorprocessen al zelfstandige, vrij combineerbare
implementaties van de generieke src-contracten zijn.

src/kernel/mod_kernel_transactions.f90 maakt de geaccepteerde toestand privé;
src/solver/mod_soil_water_solver_contract.f90 scheidt parameters, fysische
toestand, randen en numeriek beleid. mod_process_hydraulic_view.f90 bouwt een
expliciete kopie van head/water/pond/gwl. De donorroute gebruikt daarnaast
historische MOD_*- en variables-globals binnen een afzonderlijk workerproces.
Deze procesisolatie voorkomt delen tussen kolommen, maar verwijdert geen
verborgen koppelingen binnen één kolom.

## Contracten zoals uitgevoerd

P = persistent; W = werkruimte/afgeleid; G = historische gedeelde globale pool.
De eigenaar hieronder is de logische proceseigenaar; G betekent dat de taal-
interface schrijfbevoegdheid onvoldoende afdwingt. De typed kernel bezit de
geaccepteerde buitenste toestand, niet zelfstandig alle donorarrays.

| Proces; actuele bron | Parameters en gelezen toestand | Toegestane/logische mutatie, flux/resultaat | Persistent, workspace, invalidatie | Koppeling en acceptatie |
|---|---|---|---|---|
| Hydraulica/Richards; donor headcalc.f90, soilwater.f90, MOD_MvG_functions.f90; generieke src/solver-contracten | Grid, MvG/tabellen, randvoorwaarden, numeriek beleid; h/theta/pond, wortel- en drainagefluxen | h/theta/pond/gwl; waterfluxen | P h/theta/hysterese; W Newtonmatrix/conductiviteit; COFGEN is afgeleid en moet bij parameterwijziging vernieuwen | HeadCalc→RootExtraction/constitutieve functies; convergentie én dagelijkse waterguard |
| Gewas/wortel; MOD_cropdevelopment.f90, rootextraction.f90, wofost.f90 | Gewas/rotatie, meteorologie, h/theta/thetas, tsoil, cml | Gewasfenologie/biomassa/worteldiepte, qrot en stressfactoren | P kalendervlaggen, temperatuursommen, WOFOST-geheugens; W opnameverdeling | Crop→vraag→water; water/temperatuur/zout→stress; groei en uptake actief controleren |
| Verdamping/interceptie; MOD_meteo.f90, boundtop.f90 | Weer, canopy, ET-beleid, pond/h | peva/epond/ptra/interceptie en bovenrand | P interceptie- en verdampingsreservoirs; W ET-berekening | Gedeelde canopy/pond/waterbalans; geen dubbele verdampingsafvoer |
| Warmte; temperature.f90 | Thermische parameters/grid, theta/thetm1, weer/boven-/onderrand | tsoil, heacap/heacon, warmteflux | P temperatuur en benodigde historie; W lineaire thermische solve, afgeleide capaciteit/geleiding | Waterinhoud→warmte; warmte→wortel/solute/vorst; koude state exact. Volledige energie-equivalentie hier niet bewezen |
| Sneeuw; snow.f90 | Neerslag/luchttemperatuur/tsoil, canopy/pond | ssnow/slw, smelt/verdamping | P vaste/vloeibare sneeuw; W partitie | Massatransfer sneeuw↔water en isolatie↔warmte, timing verplicht |
| Vorst; frost.f90 | tsoil, verzadiging, temperatuurlimieten | rfcp en hydraulische beperkingen | P benodigde vorst-/tijdhistorie, W reducties | temperatuur→geleiding/opname; eventsluiting en waterguard gezamenlijk |
| Drainage; MOD_drainage.f90, drainage.f90 | .dra-weerstanden, drainniveau/spacing, gwl, ksatcp | qdrain/qdra/qdrtot, eventueel oppervlaktewaterstate | P oppervlaktewater/levels bij uitgebreide modus; W fluxverdeling; transmissiviteit moet actuele hydraulica volgen | Drainage↔water; richting, weerstand, partitie en geïntegreerde massabalans |
| Onderrand; boundbottom.f90 + groundwater adapters | Tijdserie/weerstanden/aquifer, h/gwl/fluxhistorie | qbot/randflux en aquifergeheugen waar actief | P aquifer/historie; W interpolatie; verschillende randen hebben verschillende fysieke state | Niet alle randen uitwisselbaar; head/flux-signatuur en netto water/stof gezamenlijk |
| Oppervlaktewater/pond; boundtop.f90, variables, drainage extended | Pondmaximum, runon/runoff, infiltratiecapaciteit | pond/runoff/infiltratie; ontvanger van tillage-watertransfer | P pond; W bovengrens/Jacobiaan | Watertransfer moet diepte in cm zijn, geen ongewegen som theta; nulcapaciteit expliciet |
| Grondbewerking; actuele active_tillage43.py + gegenereerde MOD_tillage/Change_MvGpars | Eventdiepte/type/intensiteit, textuur, rho, PARAMVG, h/theta/pond, vorige nraidt | rho→PARAMVG→COFGEN/thetar/thetas/thetsl/ksatfit; herverdeling water | P eventindex, fase, actieve coëfficiënten, density en gekoppelde hydraulische state; W Rho_last/werkarrays; calc_cofgen_extra is verplicht | Echte driehoek tillage–hydraulica–drainage; geen onafhankelijke parameterpatch zonder watertransfer |
| Stof/AGE; solute.f90 + CDE/AGE/admission-native wrappers | Waterfluxen, uptake, temperatuur, concentratie/sorptie/bronleeftijd | cml/cmsy/ageml, in-/uitgaande massa/leeftijd en aquifer waar ondersteund | P opgeloste/gesorbeerde massa, leeftijd, bron-/uitvoerhistorie; W transportsolve; temperatuurafhankelijke caches | Niet passief onafhankelijk: zoutstress→uptake, opname→transport; massaguard1e-10, constituent-law en prefixes afzonderlijk |
| Tijd; timecontrol.f90 en host | dtmin/max/numerieke groeiregel, weer/irrigatie/tillage/crop-events | dt en eventposities | P klok en benodigde eventhistorie; W trial-dt | Generieke kernelintervallen bestaan; deze host vraagt letterlijk dag n en t0+1. Subdagforcing leeft binnen donor |
| State/rollback/restart/input; daily_host.py, daily_coupling.py, experimental_project.py, specifieke native owners | Immutable input/build/policy binding; accepted stock/head/revision | Alleen kandidaat valideren→commit→publicatie; inputadapters kiezen ondersteunde domeinen | P native procesgeheugens en accepted state; W staging; afgeleide caches soms mee opgeslagen en gevalideerd | Manifest/hash/schema/inputcontrole, geen herschrijven oude identiteit; malformed-native weigering vóór bruikbare restore |

## Daadwerkelijke dependency graph

```mermaid
flowchart LR
 I[SWP MET CRP DRA BBC adapters] --> D[Private donor worker]
 W[Weer en eventklok] --> C[Crop canopy en uptakevraag]
 W --> T[Temperatuur]
 W --> L[Tillage en reconsolidatie]
 C --> R[Richards water]
 R --> C
 R --> T
 T --> C
 T --> F[Vorst]
 F --> R
 S[Sneeuw] --> R
 T --> S
 L --> H[PARAMVG COFGEN density caches]
 H --> R
 L --> P[Pond watertransfer]
 P --> R
 R --> B[Drainage en onderrand]
 B --> R
 R --> Q[CDE AGE]
 T --> Q
 Q --> C
 D --> A[Dagkandidaat stocks head fluxen]
 A --> K[Typed kernel commit/reject]
 K --> N[Accepted ZIP plus native procesdelen]
 N --> D
```

De G-pool en callvolgorde zijn deel van het actuele contract. Een diagram dat
hier alleen generieke src-procesinterfaces tekent zou de uitgevoerde route
verkeerd voorstellen. Broninventaris: 186 Python-adapterbestanden, 21.532 regels;
dit zijn omvangsmetingen, geen maat voor fysieke complexiteit.

## Verborgen koppelingen en invariantbeoordeling

1. **Gedeelde mutable state, vastgesteld:** MOD_tillage gebruikt rechtstreeks
variables.h/theta/pond, MOD_MvG.PARAMVG/COFGEN, MOD_texture_orgmat.bdens en
MOD_meteo.nraidt. Wortelopname leest dezelfde water-/temperatuur-/zoutpools.
Logische owners bestaan, maar compilerprivate procesgrenzen zijn onvolledig.
2. **Afgeleide state, vastgesteld en in proef correct:** tillage werkt naast
PARAMVG ook node-COFGEN, extra26/27, thetar/thetas/thetsl/ksatfit bij. De bestaande
correctie hergebruikt calc_cofgen_extra; er is hier geen aangetoonde noodzaak
voor nog een cacheframework. Negatieve stale-cachewaarde wijkt0.0964173 af.
3. **Meervoudige representatie, vastgesteld:** h/theta in donor, accepted head/
stock in kernel, native kopieën en gevalideerde hydraulische views. Dit zijn
carrier/snapshotkopieën; geen bewijs van meerdere geautoriseerde committed
owners. Consistentie moet wel expliciet blijven worden gecontroleerd.
4. **Dagafhankelijkheid, vastgesteld:** DailyHost.step en main.f90 koppelen
ticket/day aan dagintervallen, terwijl generieke kernelcontracten dat niet
vereisen. Invarianten9/10 zijn voor deze frontend slechts gedeeltelijk bereikt.
5. **HeadCalc:** de bekeken moderne src-bridge gebruikt expliciete workspace,
statebinding en providers. Geen bewezen externe toegang tot private Newton-
werkarrays gevonden in deze begrensde analyse. COFGEN-toegang is toegang tot
historische constitutieve globals, geen bewijs van een private HeadCalc-lek.
6. **Herhaalde checks:** host, generated native owner, Python restorevalidator
en bron/evidencevalidator controleren verwante binding/massa/statevoorwaarden.
Sommige duplicatie beschermt verschillende trustgrenzen; niet blind verwijderen.
7. **Invariant1/2/3/4/5/7/9/10/13/21/22/23/29:** typed kernel en rollback zijn
reëel; volledige IO-vrije, compacte en willekeurig composeerbare donorprocessen
zijn niet aangetoond. Numeriek beleid is expliciet selecteerbaar maar soms via
configuratiegebonden guardroutes gekoppeld. Private workerworkspace is praktisch
geïsoleerd; kwalificatiebewijs voor alle interne rollbackpaden ontbreekt hier.
