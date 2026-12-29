# Brongebonden publieke v5-initialisatie

Deze afzonderlijke ingang composeert de toegelaten MAPPING07-waterprojectie
met de bestaande productie-initialisatie. Materiaal, beginvoorraad en eerste
droge forcing komen uit de veertien vastgelegde bronbestanden en de expliciete
v5-materiaaldeclaratie. De oorspronkelijke volledige warmtecase blijft geweigerd.
De generieke projectopdracht krijgt hierdoor geen ruimere toelating.

De Python-ingang `app/hybrid_water/macro_public08.py` accepteert `--input`,
`--v5-declaration`, `--native`, `--work` en `--output`. De expliciet gebouwde
native applicatie gebruikt de bestaande geserialiseerde productiecontext en
getypeerde hydrauliek. Uitgeschakelde oude fysische ingangen stoppen; er wordt
geen teststub of oorspronkelijk toestandspakket als invoer gebruikt.

Het bereik is alleen het eerste droge interval op lokale klok0 tot0,002dag.
Cauchy- en drainagetabellen behouden hun oorspronkelijke kalender. Dynamische
Feddes-opname, Rutter, Boesten en macrovoorraad delen de bestaande transacties.
De expliciete nulvector voor ondergrondse aanvoer hoort bij dat forcingcontract.
Logische kolomidentiteit en materiaalidentiteit blijven gescheiden.

Windows O0/O2 leveren bytegelijke volledige native toestanden. Een aangescherpte
negatieve proef verricht werkelijk één HeadCalc-aanroep en weigert. Het complete
oorsprongbestand blijft exact gelijk. De kleinere retry komt exact overeen met
de directe kleinere route. Omdat de productie-initialisatie geen wijzigbare
numerieke instellingen aanbiedt, wordt voor die retry het normale runtimebeleid
heropend met de volledige bewaarde toestand; dit is geen claim over dezelfde
solverinstantie. Eigen warme en aparte-proces native voortzetting zijn bytegelijk.

Een onafhankelijke lezer controleert CRC, matrix- en macrowater, pond, canopy,
lijn/revisie/klok en de bijbehorende budgetten. De massagrens blijft1e-9cm;
native aanroepen blijven maximaal20seconden, zonder fluxreductie. Lokale en CI-
bewijsrollen staan apart in `integration/macro-public08/`.

Dit is geen natte trajectkwalificatie, algemene invoerfamilie, volledige uitvoer-
of historische kwalificatie. `MACRO_EXTENDED_READY=false`,
`MACRO_HISTORICAL_COMPLETE=false` en wetenschappelijke equivalentie
`NOT_QUALIFIED` blijven van kracht.
