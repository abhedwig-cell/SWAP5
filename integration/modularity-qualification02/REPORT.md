# SWAP5-MODULARITY-QUALIFICATION02

Status: **uitgevoerd, begrensd compositiebewijs en voorgestelde integratie**.
Baseline: `5b28544af10acfa9f23a49ccc7fb0140bef78821`, canonical op 7 december 2026.
Voorganger: `978f4a6a472511a1e02c508e8b7febfb6b619169`,
`integration/nomacro-modularity01/`. Deze levering vervangt zijn bewijs niet.

A, B en de bestaande standaardkern van C werken zonder nieuwe fysische
productiecode. C heeft daarnaast een echte negatieve bevinding: de bestaande
covered-transfer-proef stopt omdat de vereiste positieve transfer nul is.
Daarom wordt geen algemene macrocompositionaliteit geclaimd.

De kleine generieke verbetering bestaat uit uitvoerbare dependencyselectie en
controle van werkelijk aanwezige bewijs-/executablebytes. Zij is afzonderlijk
reviewbaar, wijzigt geen productie-interface of admission-guard en verleent
zelf geen toelating. De non-macro release en macro-integratie behouden hun code.

## 1. Actuele bron en eigendom

De normatieve invarianten, verificatieprincipes, workstreams, execution protocol
en huidige Status-A/architectuur/traceability zijn gelezen. De nieuwste
canonical merge1865 is vastgesteld uit Git, ook waar een oudere gedateerde
Status-A-paragraaf nog 'admission pending' zegt. Canonical code en merge zijn
de huidige bron; historische wetenschap blijft beperkt tot haar eigen scope.

[MODULE_SOURCES.json](MODULE_SOURCES.json) bevat per interface de exacte Gitbron,
SHA256 en gedeclareerde symbolen. Werkelijke compilebron/object/compilerbytes
staan afzonderlijk in de originele BUILD- en core-results in het raw archief;
Gitblobhashes zijn geen substituut voor die bytes, inclusief regeleinden.

| Module | Werkelijke interface en state owner | Afhankelijkheid en onafhankelijkheid |
|---|---|---|
| Hydraulica | `mod_soil_water_solver_contract`: parameters, base_state, boundary, numerical, evaluation, result. `mod_reference_richards_legacy_binding` voert echte HeadCalc uit. FMR/donor bezit kandidaat h/theta/pond/gwl; kernel bezit accepted snapshot. `build_process_hydraulic_view` levert een gevalideerde kopie. | Constitutieve providers apart testbaar; volledige watersolve deelt wortelsinks, drainage, onderrand en macro-exchange. Newtonworkspace is geen fysieke owner. |
| Gewas/wortel | `mod_root_water_uptake_process`; `sample_committed_crop_hydroheat` leest h en T uit één lineage/revision/time-snapshot. In de uitgevoerde B-route beheert de oorspronkelijke donor cropkalender, ontwikkeling en uptake. | Losse opname-/assimilatiecontracten zijn modules; groei/stress/water/T vormen feedback. De typed sampler bewijst nog geen geauthenticeerde node-to-gridbinding. |
| Verdamping | `mod_restricted_surface_evaporation`, plus donor meteo/boundtop. Vraag/fluxresultaat; interceptie/verdampingsreservoirs behoren bij de actieve kolom/donor. | Weer/canopyvraag kan apart; werkelijke verdamping deelt pond- en waterbudget. Geen dubbele afvoer bij koppeling. |
| Bodemwarmte | `mod_soil_temperature_contract`, `mod_restricted_soil_temperature`; donor temperature. T plus benodigde heacon/heacap/voorgaande grenshistorie in fysieke checkpointstate. | Waterinhoud stuurt warmte; T stuurt wortels, vorst en transport. Volledige PDE/energiebalans is hier niet gekwalificeerd. |
| Drainage | `mod_drainage_process`, `mod_fmr_drainage_response_binding`; donor drainage. Gwl, hydraulische geleiding, levels/weerstanden leveren geïntegreerde afvoer. Uitgebreid oppervlaktewater heeft eigen state. | Losse responswetten apart; actuele transmissiviteit en waterafvoer vragen waterinterface en tillage-cacheconsistentie. |
| Onderrand | Boundaryvelden van soil-water-contract; `lower_boundary_receipt` bewaakt units/signs. Donor boundbottom en waar actief aquifer/history owner. | Een voorgeschreven flux is forcing; aquifer of headafhankelijke flux heeft dynamische feedback. Modi zijn niet vrij verwisselbaar. |
| Grondbewerking | `active_tillage43` en bestaande48-polish; gegenereerde originele MOD_tillage. Density, eventindex/fase en regenhistory blijven donor/native-owned; PARAMVG→COFGEN/thetar/thetas/extra26/27 zijn gekoppeld. | Geen onafhankelijke parameterpatch: waterherverdeling/pond en drainage moeten gezamenlijk sluiten. Bestaande invalidatie werkt in A; geen nieuw cacheframework nodig. |
| Stoftransport | `mod_solute_macropore_exchange`, donor solute en coefficient57-statebridge. Opgeloste/gesorbeerde massa, AGE en evt. aquifergeheugen hebben benoemde actieve owners. | Conservatief transport consumeert waterfluxen; zoutstress/uptake en temperatuurafhankelijke omzetting kunnen terugkoppelen. Water-PASS is geen stof-PASS. |
| Macroporiën | `macropore_single_column_runtime%execute`, source/sink-overlay, inner provider; kandidaat macrostate los van accepted. `macropore_continuation_state_t` bezit zeven velden: bodemindex, sorptivity, theta_ref, absorption_time, volume, water en dynamic_volume. | Disabled route moet direct Richards exact reproduceren. Actieve uitwisseling is een gedeelde interne flux en kan nieuwe nonlineariteit vormen. Standaardkern en covered regime hebben afzonderlijke conclusies. |
| Transacties | `mod_kernel_transactions` checkpoint/trial/commit; `daily_coupling` prepare/discard/accept. Alleen accept publiceert toestand/revisie. | Crosscutting owner, geen extra fysische voorraad. Buitenste donorisolatie bewezen; niet elk privaat donor-substep rollbackpad. |
| Restart | `mod_kernel_committed_persistence`, `mod_macropore_standard_codec`, `daily_host` native envelopes. Immutable build/input/schema-binding; herstel valideert voordat state wordt vervangen. | Alle actieve procesdelen én nodige historie/caches moeten mee. Een serialiseerbaar veld is nog geen wetenschappelijk gekwalificeerd herstel. Oude native readers/identiteiten blijven behouden. |

Invarianten geraakt:3,5,7,9,13,21,22,23,29. Bewijs versterkt expliciete
state-/flux-/evidencegrenzen. De gebruikte dagelijkse donorhost maakt generieke
tijd9/29 nog niet universeel waar; dat wordt niet met documentatie weggepoetst.

## 2. Compositie en beslisbare criteria

[COMPOSITION_MATRIX.json](COMPOSITION_MATRIX.json) onderscheidt55 paren,
directe fysische/callerkoppelingen, lifecycle-crosscuts en gedeelde drielingstate.
Niet iedere combinatie van drie modules vraagt een driewegproef. Wel:
water–drainage–tillage, water–crop–heat, water–crop–transport en
water–heat–transport wanneer hun gedeelde state werkelijk geraakt wordt.
Macro voegt een interne donor/ontvangerflux en eventueel nonlineariteit toe.

| Toelatingscriterium | Vereist toetsbaar bewijs; anders vervolgselectie |
|---|---|
| Afzonderlijke modules gekwalificeerd | Exacte bestaande authority, domein en terminal evidence; geen modulelabel zonder oorspronkelijke bytes. |
| Interfaces volledig en gelijk | Producer/consumer, units, signs, grid, geldigheidsbereik en gegenereerde interfaces gelijk; nieuwe semantiek selecteert B. |
| Eenduidige state owner | Fysieke voorraad éénmaal geteld; kandidaat detached van accepted; caches/historie expliciet. |
| Behoud sluit | Externe ledger en interne uitwisseling afzonderlijk; water, stof en eventuele energieclaims afzonderlijk. |
| Rollback en restart | Reject/discard/replay, exacte actieve state, ongeldige restore zonder mutatie, cold over volgend relevant event. |
| Geen nieuwe wederzijdse nonlineariteit | Feedbackgrafiek en daadwerkelijk geactiveerd regime vergelijken; bij nieuwe feedback gerichte meerwegproef en owning kwalificatie. |
| Timing/numerieke acceptatie consistent | Eventklok, fluxintegratie, substep/retry, tolerantie en policy expliciet; andere policy is geen metadata. |
| Gerichte interactieproef | Actieve processen en discriminerende observaties in hetzelfde venster. Een wintercase zonder groei kwalificeert geen groeifeedback. |

Alle acht zijn noodzakelijk. Pairwise volstaat alleen voor bestaande disjuncte
seams; het overschrijft geen owning release/admission-contract.

## 3. Werkelijk uitgevoerde proeven

[RESULTS.json](RESULTS.json) behoudt originele commands, compilerprofielen,
BUILD/input/binding, kosten, endpoints, afwijzingen en onafhankelijke observaties.
[RAW_EVIDENCE.json](RAW_EVIDENCE.json) bindt één30,7MB archief met3.607 originele
members; CRC en elke member-SHA256 zijn na schrijven teruggelezen.

| Proef | O0 en O2, ieder afzonderlijk | Resultaat en grens |
|---|---|---|
| A water+drainage+tillage |16 aaneengesloten dagen, cold4→6 en14→16 over volgende mechanische events.1.808 native nodes per profiel. |PASS. Drainage0,443061858577cm;10 density-change-dagen,6 regenreconsolidatiedagen. Max onafhankelijke dagwaterfout3,65747e-13cm; prefix3,86083587e-13cm. |
| B crop+heat+water |185 dagen, cold149→153 en180→185.136 rechtstreeks uit END gelezen T-nodes per profiel. |PASS.46 dagen actieve opname, max0,636192420506cm/dag, LAI5,6, DVS>0 en veranderende T. Dagwaterfout5,067e-14cm; prefix8,5918147e-13cm. Simple crop, WRT=0 verwacht; geen WOFOST-biomassaclaim. |
| C water+optionele standaardmacro-exchange |Bestaande PERCH20-driver: echte Richards/providers, disabled exact h/theta/macro, actieve exchange, serialized trial/discard/replay/commit, persisted snapshot en volgende reductiestap. |PASS. Qexc0,0293308360474; matrixresidu1,17094e-18cm, macroresidu−1,76996e-17cm. Bestaande drivergrenzen blijven exact; die zijn geen nieuwe universele1e-10-certificering. |
| C schijfcomponent |Bestaande standaardcodec met2 domains/4nodes, alle zeven velden; fysieke schijfroundtrip. Verkeerde magic, truncatie en signalling-NaN. |PASS. Bitgelijke state; drie echte decoderweigeringen laten bestaande bestemming intact. Dit is aanvullend componentbewijs, niet een volledige disk-FMR-integratieproef. |

A valideert densitywet, zeven MvG-parameters, node-COFGEN en extra26/27,
retentie en drainage-receiptpartitie zonder productieparser/constitutieve functie.
Parameterfout≤1,600824e-15 relatief; cache-/retentiefout0. Een bewust stale
verzadigingsparameter wijkt0,0964173 af en wordt onderscheiden. De drainformule
en alle verticale substepverdelingen zijn hier niet onafhankelijk herberekend.

A/B controleren per cold endpoint **volledige macro.bin en result.end bytegelijk**,
fysieke receipts exact en worker-local revision afzonderlijk. In ieder profiel
wordt een ZIP met geldige CRC maar gewijzigde native inhoud geweigerd. Vervolgens
wordt1cm aan de kandidaatinterface geïnjecteerd: weigering, accepted
day/revision/stocks/head onveranderd, geen accepted checkpoint, private worker
gestopt. Dat bewijst buitenste isolatie; geen universele in-place donorrollback.

**Niet-groene oorspronkelijke bevindingen blijven bewaard:**

- De eerste A-build miste de sparse reference-patchdirectory. Het pre-model
  FileNotFoundError en zijn BUILD/stdout/stderr blijven behouden. Checkoutdekking
  is aangevuld; de succesvolle run heeft een eigen nieuwe directory/receipt.
- De ongewijzigde `test_ppa_wu05_migmac01_active_e2e` compileerde en voerde echt
  uit, maar stopte bij `active covered transfer missing`: H2=−66,6295773451,
  COVERED=0. Er is geen assertion afgezwakt. De apart bestaande PERCH20-kern
  selecteert een ander, aantoonbaar actief uitwisselingsregime. Zijn PASS maakt
  deze covered-laagbevinding niet groen. Oorzaak en owning macro-integratie
  blijven nader te onderzoeken; er is geen productiepatch parallel gemaakt.

## 4. Minder kwalificatiewerk, aantoonbare grenzen

De representatieve recente selectie omvat acht canonical merges,1858–1865;
[RECENT_PR_SURFACES.json](RECENT_PR_SURFACES.json) bevat echte merge-SHA's en
alle onderzochte commit-pathsurfaces. Niet iedere merge bevat zijn PR-nummer in
de Git-titel; die identiteit wordt niet verzonnen. Van201 onderzochte fasen
veranderen184 geen app/src/reference. Dat bewijst **niet** dat184 fasen alleen
documentatie zijn: tests, runners en inputmanifests kunnen wel degelijk wijzigen.
Werkelijke recente CI-seconden per kostenklasse zijn UNKNOWN; geen geschatte
besparing wordt als gemeten CI-winst gepresenteerd.

| Kostenoorzaak | Concrete recente bronselectie | Proportionele keuze |
|---|---|---|
| Nieuwe fysische interactie |65 thermal/bottom,66 crop/bottom,67 snow,68 snow/crop,69 snow/bottom |Nieuwe gezamenlijke actieve B/C-vensters; onafhankelijke oorspronkelijke A erft alleen met identiteit. Geen nieuwe vergelijking afleiden uit nieuwe wrappernaam. |
| Interface/state |Native bridges en caches bij65–69 |Source inverse, volledige actieve state, coherente negatieve payloads en cold over relevante eventknopen. |
| Numerieke policy |62/FSI35-closure en geselecteerde bestaande tijdpolicy |Echte solver/acceptatie-policy delta kwalificeert gericht. Alleen selectie-/provenancewijziging is geen nieuwe fysica. |
| Broncode-identiteit |69 source-anchor en actuele C/S/M-publication |Custody/publicationcontrole bindt echte producer/object/input. Zij selecteert geen nieuwe primaire periode. |
| Documentatie/metadata |Latere readbacks/receipts/checkpoints, pathinventaris per commit |Descriptieve Markdown geen modelselectie; executable manifests, JSON-input en workflowwijzigingen eerst beoordelen. |
| Onveranderde perioden |Actuele69-ownerselectie zegt expliciet `primary_model_reexecution_selected=false` |Behoud die regel.66-recovery selecteerde ontbrekende cold observaties; geen voltooide warme periode opnieuw uitvoeren. |

De huidige `fci-canonical.yml` bevat reeds impactselectie en specifieke
mean7-verifierdispatch. `fci107-rossfast-transform-cache-admission.yml` bindt nog
expliciete owning preservation, verwacht600s volgens69-selectie. Alleen de
bevoegde owner kan dat contract vervangen; deze studie verklaart het niet vervallen.

Gemeten lokale kosten: source-provider63,45s; C-standaard178 sourceproviders/
driverbestanden,179 compiler/linkrequests per profiel. O0 compile51,02s,
link0,517s, native+assertions0,949s; O2 compile121,57s, link0,412s,
native+assertions0,304s. Fysica apart van driverassertions is UNKNOWN.
Codec heeft slechts twee productieproviders, vier requests, totaal1,22/1,76s.
De grote accepted-backend closure is dus een concrete resterende afhankelijkheid,
geen bewijs dat iedere module zo duur moet compileren.

## 5. Kleine generieke verbeteringen en toetsbaar hergebruikbeleid

`tools/modularity02/dependency_selection.py` geeft reviewselectie, geen PASS.
Voor11 modules zijn er55 mogelijke paren. Een drainagewijziging selecteert
1 fysisch paar en behoudt de gezamenlijke drainage/tillage/waterproef. Alleen
descriptieve Markdown selecteert0 modelperioden; onbekende bron, JSON-input,
workflow, module of padontsnapping blokkeert. Shared host en restart verruimen
de juiste lifecycledekking. Zes testmethoden bewaren deze grenzen, inclusief
een controle dat 'tillage' niet foutief als AGE-transport wordt gematcht.

`reuse.py` controleert terminal PASS, expliciet beoordeelde closure, elf niet-lege
artifactrollen en werkelijke bestandbytes: source/caller/contract/input/test/
oracle/object/executable/toolchain/environment/oorspronkelijk bewijs. Claim,
domein, state-schema, timing, numeriek beleid, flags en authority moeten gelijk
zijn. Candidate-SHA mag veranderen zonder modelherhaling als de relevante surface
gelijk is. Vijf testmethoden weigeren alle gewijzigde semantische velden,
ontbrekende rollen, tampering en FAILED/UNKNOWN/NOT_SELECTED-status.

[REUSE_RESULT.json](REUSE_RESULT.json) is daadwerkelijk berekend over de echte
O0-standaardkern: object/executable/compilerbytes en originele terminal evidence
zijn opnieuw gelezen, met **nul nieuwe modeluitvoeringen**. Het resultaat is
ELIGIBLE_FOR_OWNER_REUSE, niet een automatisch admissioncertificaat. De oracle
is hier expliciet de bestaande testassertie in de echte driver; er wordt geen
onafhankelijke volledige macrofysica-oracle bij verzonnen.

Praktisch beleid:

1. **Modulekwalificatie A:** benoem vergelijking, referenceketen B0→correctedB1→B2,
   domein, input/state/flags/compiler en oorspronkelijke fysieke oracle.
2. **Interfacekwalificatie B:** bind producer/consumer, units/signs/grid,
   ownership, caches, timing, reject/commit en restore. Nieuwe gedeelde owner
   of niet-lineaire feedback kan niet van losse module-PASS erven.
3. **Integrale kwalificatie C:** kies representant per echt interactieregime,
   met processen aantoonbaar actief. Gebruik pairwise bij disjuncte seams;
   meerwegtests voor gedeelde voorraad/flux/events. Bestaande admission blijft gelden.
4. **Bewijshergebruik:** immutable oude producer en raw bytes behouden; nieuwe
   candidate afzonderlijk noemen; alle relevante artifact- en semantische
   identiteiten controleren. UNKNOWN of ontbrekende raw betekent geen inheritance.
5. **Gewijzigde dependency surface:** selecteer de geraakte A/B/C-claim en eigenaar;
   een USE-graaf of gedeeld bestand alleen bewijst geen fysische impact of vrijstelling.
6. **Historische compatibiliteit:** oude native/schema-readers en exacte referenties
   behouden. Geen oud checkpoint een nieuwe binding geven. Bevestigde legacydefecten
   volgen de afzonderlijke referencekwalificatie, geen stille compatibiliteitsfix.
7. **Onzekerheid:** rapporteer dagelijkse én cumulatieve budgets, ongeteste PDE/
   energie, WOFOST-/zuurstofscope en private rollback afzonderlijk. De oude
   Hupsel1096-prefix2,66923e-10cm wordt niet door de korte B185-PASS opgeheven.

Dit vermindert aantoonbaar selectie-duplicatie en modelherhaling bij ongewijzigde
executablebytes. De tools zijn opt-in en integreren nog niet automatisch in de
releaseautoriteit. Er is geen eerlijk gemeten versnelling van de hele release-CI.

## 6. Guards en gecontroleerde vervolgintegratie

| Guardfamilie | Oordeel |
|---|---|
| Alleen HEAD/branch veranderd → oude modelperiode opnieuw |Overbodig als alle relevante executable/input/contract/evidencebytes bewezen gelijk zijn; vervang selectiegrond, behoud custodycontrole. |
| Iedere actieve combinatie → alle paren/Cartesian matrix |Overbodige selectie; gebruik fysieke edges en shared-state triples. |
| Hardcoded original_output als drager van processtate |Kandidaat voor componentinterface; momenteel niet veilig verwijderbaar zonder volledige stateoverdracht en owning admission. |
| Dubbele wrapper-/magicnamen voor dezelfde ongewijzigde equations |Identiteitsadministratie kan generieker; bestaande readers/negatieve controles behouden. Een naamverschil bewijst geen nieuwe fysica. |
| Tillage/cache/table, nieuwe feedback, numerical-policy guards |Behouden totdat de betreffende interface/kwalificatie echt sluit. |
| Salinity zonder solute; oxygen zonder benodigde T |Echte ontbrekende leverancier; behouden. |
| SWTILL1/SWBOTB9 |Bestaande gebruikersscope;0 model- en negatieve selecties. Behouden. |
| Manifest/schema/hash/finiteness/accepted-state guards |Echte trustgrenzen; behouden. |

Geen bestaande productieguard is hier veilig verwijderbaar verklaard of verwijderd.
De lijst onderscheidt overbodige **selectiegronden** van nog noodzakelijke
configuratie-/statecontracten. Een generiek cacheframework, nieuwe fluxinterface
of restartregistry is niet gebouwd: A toont bestaande invalidatie correct en
overlap met release/macro maakt parallelle stateherschrijving onjuist.

Voor kortere resterende releasekwalificatie: review deze twee kleine tools als
afzonderlijke VQ-integratie; laat de owning nonmacro/macro-stromen hun exacte
surfaces en bestaande authorities mappen; erf bewezen ongewijzigde componenten;
voer alleen nieuwe actieve events/feedback en ontbrekende cold windows uit;
draai vereiste stabiele-candidate admission éénmaal. Onderzoek covered-transfer
via zijn eigen macrowerkstroom. Geen whole-model releasecertificering uit deze studie.

## 7. Reproductie en herstel

Werkbranch: `codex/modularity-qualification02`. De gedeelde opslagregistry gebruikt
chat-ID `01a24f5e-1454-76e1-a6bc-657eaaac74af`. Alle grote intermediates lagen
buiten OneDrive in de door cleanup.py toegewezen allocation. Acht ontbrekende
oude registraties zijn als blocked gemeld, niet verwijderd of omzeild.

Gebruik Python-B en de gedeelde start/allocate-lifecycle. De concrete oorspronkelijke
commands staan in RESULTS/BUILD/events. In hoofdlijnen:

```text
python -B tools/modularity02/test_select.py
python -B tools/modularity02/test_reuse.py
python -B tools/modularity02/analyze.py
python -B tools/solute/run_water.py --prepare-sources --no-macro-release --reference-work WORK/provider
python -B tools/modularity02/materialize.py WORK/tillage
python -B tools/modularity02/compose.py --proof tillage --input WORK/tillage/input --provider WORK/provider --build BUILD/tillage --output WORK/tillage-O2 --opt O2
python -B tools/modularity02/compose.py --proof crop --provider WORK/provider --build BUILD/crop --output WORK/crop-O2 --opt O2
python -B tools/modularity02/core.py --opt 2 --output BUILD/standard-core
python -B tools/modularity02/core.py --opt 2 --case codec --output BUILD/codec
```

Elf selector-/reuse-testmethoden, de repositorydocumentatiecheck en
`mkdocs build --strict` zijn geslaagd. De eerste docs-locatorcheck miste door
sparse checkout de bestaande testbank-runners; na onveranderde checkoutdekking
slaagt die check. De oorspronkelijke formattingcheck zag CRLF als whitespace
door een te brede nieuwe JSON-binaryregel; die is gecorrigeerd naar text/eol=lf.
Beide oorspronkelijke uitkomsten en de hercontrole staan in VERIFICATION.json.

Herhaal alleen geselecteerde profielen met O0. Voor source-provider/bouw zijn de
originele source-archives, projects **en patches** nodig in een sparse checkout.
De observer in deze levering verwijst expliciet naar de oorspronkelijke O0-v2
recoverydirectory; gebruik bij reproductie dezelfde indeling of wijzig uitsluitend
die observerpadselectie. Dit is geen reden om de oude raw actors te herschrijven.
Raw restore: verifieer archiefhash en alle memberhashes, extraheer onder een eigen
geregistreerde allocation; bewijsreceipts met fysieke paden mogen worden verplaatst
als hun logische artifactnamen en bytes identiek blijven. Compiletoolchainbytes
moeten zelfstandig overeenkomen; een manifest alleen installeert geen compiler.
