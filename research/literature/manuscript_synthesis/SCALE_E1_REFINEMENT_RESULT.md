# SCALE E1 · gevoeligheid voor tijd- en roosterverfijning

De eerdere overeenkomst van circa 0,8% geldt voor het viercellenrooster en het oorspronkelijke tijdscriterium. De vervolgproef levert geen volledig vergelijkbaar resultaat bij een fijnere instelling. Van de 72 kolomruns met een drukstap werden er per compilerstand 61 geweigerd. Alle 72 bijbehorende nulproeven slaagden, zonder flux of verandering van waterberging.

## Proefopzet

Op dezelfde historische LOW05-A-bronrevisie is iedere oorspronkelijke cel in twee of vier cellen gesplitst. Het profiel blijft 3 cm dik. Op elk rooster zijn modelcertificaatbudgetten van 0,01, 0,005, 0,0025 en 0,00125 cm getest. Dit zijn strengere acceptatiecriteria voor de interne tijdstappen. De totale aanvraag van een halve dag en de opgelegde DATE5/HBOT5-randvoorwaarde blijven gelijk. De parameters van B01, B03 en de effectieve kolom zijn letterlijk overgenomen uit de [eerdere proef](https://github.com/abhedwig-cell/SWAP5/blob/6454d06144a2e44d63579d5bf2642448c7dd742f/research/literature/manuscript_synthesis/SCALE_E1_EFFECTIVE_RESULT.md).

Per combinatie zijn drie kolommen bij twee beginstanden getest. Een drukstap van +1 cm is uitgevoerd vanaf −75 cm en vanaf −25 cm. Naast elke drukstap is een nulproef met constante onderranddrukhoogte uitgevoerd. Een verschil voor een venster is alleen uitgerekend wanneer alle drie kolommen het venster hebben voltooid.

## Aantal geslaagde drukstapberekeningen per zes aanvragen

| Cellen | Budget 0,01 cm | 0,005 cm | 0,0025 cm | 0,00125 cm |
|---:|---:|---:|---:|---:|
| 4 | 6 | 2 | 1 | 0 |
| 8 | 2 | 0 | 0 | 0 |
| 16 | 0 | 0 | 0 | 0 |

De twee volledige viercelvergelijkingen bij 0,01 cm reproduceerden exact de gepubliceerde opnames. Bij 0,005 cm voltooide B01 het droge venster in 61 deelstappen, tegenover 42 deelstappen bij 0,01 cm. B01 nam respectievelijk 0,0496825 en 0,0496797 mm op. In hetzelfde venster werd B03 geweigerd. Dat kleine verschil voor B01 kan dus geen foutgrens geven voor het oorspronkelijke aggregatieverschil.

Bij iedere weigering bleef de vastgelegde revisie nul. De applicatie rapporteerde `FMR_APP_BOOT_RUNTIME_FAILED` (10) en de onderliggende status was `CANONICAL_STATUS_TRANSACTION_FAILED` (2). Deze status onderscheidt de diepere oorzaken niet. De volledige vergelijkingen zijn ook bij de fijnere roosters uitgebleven. Daarmee blijft onbekend welk deel van circa 0,8% is toe te schrijven aan de effectieve materiaalcurve en welk deel aan de discretisatie. De diagnostische O0- en O2-uitvoer kwam voor alle drie de roosters exact overeen. Iedere voltooide arm sloot de waterbalans binnen de bestaande grens van 1e-12 cm.

## Reproductie

Volg de reproductie-instructies van de effectieve-kolomproef tot de twee onderzoekskopieën en het consistente viercelrooster beschikbaar zijn. Maak in `tests/fmig431` kopieën van `scale_e1_effective_geometry.f90` naar `scale_e1_time_grid.f90` en van `run_scale_e1_effective_geometry.py` naar `run_scale_e1_time_grid.py`. Pas vanuit die map de [verfijningspatch](SCALE_E1_REFINEMENT.patch) toe met `patch -p1`. Voor een roostersplitsing geeft [het script](SCALE_E1_REFINEMENT_GRID.py) in een afzonderlijke tijdelijke checkout de nieuwe afstanden aan de FSI04-steunfixture. Gebruik argument 2 of 4 om respectievelijk 8 of 16 cellen te krijgen. Voer vanuit de hoofdmap met de eerdere compileropties `python tests/fmig431/run_scale_e1_time_grid.py` uit. Het testsucces van de runner duidt op geslaagde diagnostiek, inclusief de controles op weigering en behoud van toestand. [Uitvoer en bronhashes](SCALE_E1_REFINEMENT_RESULT.json)

De [vervolgdiagnose](SCALE_E1_TX_DIAGNOSTICS.md) classificeert de 61 weigeringen en herhaalt de droge viercelvergelijking bij 0,005 cm met één extra toegestane halvering.
