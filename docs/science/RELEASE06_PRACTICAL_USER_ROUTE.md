# Praktische non-macro-release 06 — kandidaatroute

De releasebeoordeling loopt op basis van canonical
`5b28544af10acfa9f23a49ccc7fb0140bef78821`. De afzonderlijke kandidaatbranch
`codex/nomacro-release06` voegt een gebruikersopdracht voor bestaande projecten toe.
De gekwalificeerde RC3 en zijn bronpakket blijven behouden.

De generieke route gebruikt `original-adaptive-day-seed-v1`. De bestaande
geregistreerde RC3-routes behouden hun eigen gedocumenteerde tijdstappolicies.

## Bestaand project uitvoeren

Gebruik een projectdirectory met `swap.swp` en alle daarin genoemde invoer.
Bereid de bronprovider voor volgens de bestaande RC3-handleiding. Voer vanuit
de kandidaatcheckout uit:

```text
python -B tools/solute/run_original_project.py --project mijn-project --reference-work provider --build-only --kernel-opt O2 --output mijn-build
python -B tools/solute/run_original_project.py --project mijn-project --reference-work provider --build-bundle mijn-build --days 4 --checkpoint-at 2 --output mijn-uitvoer
python -B tools/solute/run_original_project.py --project mijn-project --reference-work provider --build-bundle mijn-build --days 4 --restart mijn-uitvoer/accepted-column-1-day-2.zip --restart-day 2 --checkpoint-at 4 --output mijn-herstart
```

Alle uitvoerdirectories moeten nieuw zijn. Het commando gebruikt de bestaande
generieke invoerlezer en dezelfde rekenkern. Het bewaart de oorspronkelijke
uitvoerinstellingen en selecteert de bestaande oorspronkelijke TSPACK-policy.
Onondersteunde invoer wordt door de bestaande controles geweigerd. Actieve
macroporiën en `SWTILL=1` met `SWBOTB=9` zijn uitgesloten.

SaltFarm vereist de bestaande voorbereiding vanuit de oorspronkelijke workbook;
het losse distributiesjabloon bevat niet alle benodigde gewasinvoer.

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
De bredere discrete-convergentieautoriteit, volledige native-eindpuntvergelijking,
rollback, overige representatieve toepassingen en Windows/Ubuntu O0/O2 blijven
expliciete releasegates. Dit document verleent geen algemene releasekwalificatie.

## Vier afzonderlijke besluiten

`TECHNICAL_RELEASE_READY`, `PRACTICAL_FUNCTIONAL_COMPLETE`,
`HISTORICAL_COMPATIBILITY_COMPLETE` en `SCIENTIFIC_EQUIVALENCE` worden apart
beoordeeld. De eerste twee zijn nog niet vastgesteld voor de definitieve release.
Volledige historische compatibiliteit en algemene wetenschappelijke gelijkwaardigheid
zijn geen automatische voorwaarden voor praktische volledigheid.

Architectuurimpact: invarianten1,2,7,13,22,23. De kandidaatopdracht gebruikt de
bestaande invoeradapter en rekenkern. De uitvoeradapter accepteert voortaan een
ontbrekende `SWBR` bij water zonder stof/AGE; expliciete waarden en controles
voor actieve chemie blijven behouden. `src/` is ongewijzigd. Een bronproef
bevestigt dat de gegenereerde fysieke bronnen voor alle drie geregistreerde
routes en de eerder geteste generieke Hupsel-route exact behouden zijn. De
bestaande transactie-, restart-, invoer- en balanscontracten blijven gelden.
