# Praktische non-macro-release 06 — kandidaatroute

Deze route voert oorspronkelijke projecten zonder actieve macropori�n uit.
Het bronpakket noemt zijn echte broncommit in `RELEASE_MANIFEST.json`.
De actuele canonical-toelating, pakketbinding en vier afzonderlijke releasebesluiten
staan in `integration/f-ci/nomacro-complete01/RELEASE06_CANONICAL_ADMISSION_RECEIPT_V1.json`.
Een ontbrekend of nog onvolledig toelatingsrecord verleent geen releasekwalificatie.
De gekwalificeerde RC3 en zijn oorspronkelijke bronpakket blijven behouden.

De generieke route gebruikt `original-adaptive-day-seed-v1`. De bestaande
geregistreerde RC3-routes behouden hun eigen gedocumenteerde tijdstappolicies.

## Bestaand project uitvoeren

Gebruik Python 3.12+ met GNU `gfortran`, `gcc` en `ar` op PATH. Windows kan
MSYS2 UCRT64 gebruiken; Ubuntu de systeemcompilers. De Python-route gebruikt
alleen de standaardbibliotheek. Gebruik op Ubuntu zo nodig `python3`.
Het bronpakket bevat de oorspronkelijke bronarchieven en voorbeeldinvoer.
`RELEASE_MANIFEST.json` vermeldt de broncommit en SHA256 van ieder pakketbestand;
controleer ook de ZIP-hash tegen het bijbehorende pakketrecord. Pak uit naar een
nieuwe directory. Een Git-checkout of onderzoeksprovider is niet vereist.

Bereid de bronprovider eenmaal voor; dit compileert oorspronkelijke bronnen en
voert geen model uit. Gebruik vervolgens een projectdirectory met `swap.swp`
en alle daarin genoemde invoer:

```text
python -B tools/solute/run_water.py --no-macro-release --prepare-sources --reference-work provider
python -B tools/solute/run_original_project.py --project mijn-project --reference-work provider --build-only --kernel-opt O2 --donor-opt O2 --output mijn-build
python -B tools/solute/run_original_project.py --project mijn-project --reference-work provider --build-bundle mijn-build --days 4 --checkpoint-at 2 --output mijn-uitvoer
python -B tools/solute/run_original_project.py --project mijn-project --reference-work provider --build-bundle mijn-build --days 4 --restart mijn-uitvoer/accepted-column-1-day-2.zip --restart-day 2 --checkpoint-at 4 --output mijn-herstart
```

Alle uitvoerdirectories moeten nieuw zijn. Het commando gebruikt de bestaande
generieke invoerlezer en dezelfde rekenkern. Het bewaart de oorspronkelijke
uitvoerinstellingen en selecteert de bestaande oorspronkelijke TSPACK-policy.
Onondersteunde invoer wordt door de bestaande controles geweigerd. Actieve
macroporiën en `SWTILL=1` met `SWBOTB=9` zijn uitgesloten.

Zonder `--days` wordt de volledige oorspronkelijke periode uitgevoerd. De
nieuwe generieke opdracht heeft een wandtijdlimiet van300seconden voor model en
controller; compilatie valt daarbuiten. `--timeout-seconds` maakt die limiet
expliciet. Dit verandert geen fysische tijdstap, tolerantie of solverpolicy.
`--kernel-opt` en `--donor-opt` kiezen de optimalisatie van respectievelijk de
kernel en gegenereerde donoreenheden; de onveranderlijke bronprovider blijft O2.

SaltFarm vereist de bestaande voorbereiding vanuit de oorspronkelijke workbook;
het losse distributiesjabloon bevat niet alle benodigde gewasinvoer.
De voorbereiding hierboven maakt ook die oorspronkelijke invoer gereed.
De geregistreerde route is:

```text
python -B tools/solute/run_water.py --no-macro-release --model HYBRID_SALTFARM_WATER --reference-work provider --build-only --kernel-opt O2 --donor-opt O2 --output saltfarm-build
python -B tools/solute/run_water.py --no-macro-release --model HYBRID_SALTFARM_WATER --reference-work provider --build-bundle saltfarm-build --checkpoint-at 109 --timeout-seconds 300 --output saltfarm-volledig
```

Grassgrowth en Hupsel kunnen voor de generieke opdracht rechtstreeks de meegeleverde
directories `reference/swap-4.3.1/projects/2.grassgrowth` en
`reference/swap-4.3.1/projects/1.hupselbrook` gebruiken. De geregistreerde
Grassgrowth/Hupsel/SaltFarm-routes behouden hun eerdere eigen policies en blijven
via `run_water.py --no-macro-release` beschikbaar.

## Gecontroleerde voortgang

Vanuit een schoon bronpakket van de genoemde canonical zijn Grassgrowth1827,
Hupsel1096 en SaltFarm1461 volledig uitgevoerd op Windows O2. Koude
voortzettingen vanaf respectievelijk dag365,365,109 hebben exact dezelfde
volledige fysieke dagrecords als de overeenkomstige suffixen van de warme runs.
De generieke kandidaatroute heeft daarnaast oorspronkelijke Hupsel-invoer
zonder projectspecifieke softwarewijziging over1096dagen uitgevoerd.
Na herstel van de onterechte eis voor een afwezige, inactieve chemische `SWBR`
werkt ook het oorspronkelijke Grassgrowth-project over1827dagen. De invoer is
ongewijzigd. De koude voortzetting1→365 heeft exact dezelfde fysieke records,
volledige native toestand en364 oorspronkelijke uitvoerrecords als de warme run.
Hupsel heeft daarnaast een exacte koude2→33-voortzetting over een echte
maandelijkse rapportagegrens, inclusief de oorspronkelijke maanduitvoer.

De onafhankelijke dagelijkse water- en toepasselijke stofbalansen voldoen aan
de bestaande absolute grens van1e-10. Cumulatieve afwijkingen worden afzonderlijk
gerapporteerd; een cumulatieve grens van1e-10 wordt hiermee niet bewezen.
Afwezigheid van oorspronkelijke convergentiewaarschuwingen is gecontroleerd.
Daarnaast zijn alle drie toepassingen vanuit een schoon bronpakket volledig
gekwalificeerd op Windows en Ubuntu met kernel en gegenereerde donor O0/O2:
twaalf volledige perioden, twaalf exacte volledige fysieke/native koude
voortzettingen, niet-lege oorspronkelijke uitvoer en openbare transactietests.
Een onafhankelijke lezer heeft de oorspronkelijke HTTP-archieven volledig
gecontroleerd, inclusief bron- en objecthashes en dagbalansen. De oorspronkelijke
Richards-convergentiecriteria en complete diagnostiek zijn afzonderlijk geaudit;
dit is geen onafhankelijke herberekening van iedere nodale PDE-residu.
De formele canonical-toelating blijft een afzonderlijk besluit in het genoemde
record; dit document vervangt dat besluit niet.

## Vier afzonderlijke besluiten

`TECHNICAL_RELEASE_READY`, `PRACTICAL_FUNCTIONAL_COMPLETE`,
`HISTORICAL_COMPATIBILITY_COMPLETE` en `SCIENTIFIC_EQUIVALENCE` worden apart
beoordeeld in het canonical-toelatingsrecord. Volledige historische compatibiliteit
en algemene wetenschappelijke gelijkwaardigheid zijn geen automatische voorwaarden
voor praktische volledigheid. De bestaande zuurstof-/referentiebeperkingen,
sterkere cumulatieve balansbevindingen en onvolledige gehele fysieke energiebalans
blijven gelden. Nieuwe projectinvoer krijgt door uitvoering geen automatische
wetenschappelijke validatie; de oorspronkelijke backendprovenance blijft bewaard.

Architectuurimpact: invarianten1,2,7,13,22,23. De kandidaatopdracht gebruikt de
bestaande invoeradapter en rekenkern. De uitvoeradapter accepteert voortaan een
ontbrekende `SWBR` bij water zonder stof/AGE; expliciete waarden en controles
voor actieve chemie blijven behouden. `src/` is ongewijzigd. Een bronproef
bevestigt dat de gegenereerde fysieke bronnen voor alle drie geregistreerde
routes en de eerder geteste generieke Hupsel-route exact behouden zijn. De
bestaande transactie-, restart-, invoer- en balanscontracten blijven gelden.
