# B — Compositierisico en testselectie

Classificatie betreft interacties, niet automatisch toelating. Een fysisch
gekoppelde combinatie kan daarnaast niet gekwalificeerd of buiten scope zijn.
De volledige conservatieve matrix staat in COMPOSITION_RISK_MATRIX.json.
Er wordt geen onafhankelijkheid verondersteld uit alleen verschillende namen.

| Interactie | Fysische/stateclassificatie | Minimum niveau B, naast geldige A-bewijzen |
|---|---|---|
| Tillage ↔ hydraulica ↔ drainage ↔ pond | Wederzijds via water; gedeelde parameters/caches/state | Eén gezamenlijke event–regen–reconsolidatieproef, correcte watertransfer, actuele cache, actieve drainage, cold vóór/na event, afwijzing |
| Crop/wortel ↔ water ↔ warmte | Wederzijds via uptake, watergehalte, temperatuurstress | Actieve groeiperiode, veranderende tsoil/LAI/rootdiepte, zowel simple crop als WOFOST indien in domein, cold midden seizoen |
| Water ↔ drainage/onderrand/pond | Wederzijds, gedeelde owner h/theta/pond/gwl | Beide fluxrichtingen waar fysisch mogelijk, droge/natte/nulcapaciteitsgrens, signs en alle externe massatermen |
| Water → warmte; warmte → water via frost/root | Direct eenzijdig, effectief wederzijds bij actieve terugkoppeling | Capaciteit/conductiviteit actualiseren, tijdvolgorde; bij frost/oxygen de gezamenlijke feedback testen |
| Sneeuw ↔ warmte/water | Wederzijds en gedeelde sneeuw-/pondreservoirs | Sneeuwval/smelt/vloeibare opslag, isolatie, koude exacte state, eventsluiting |
| Vorst ↔ water/root | Wederzijds met temperatuur als driver | Grensovergang, reductie, afgewezen substep, oorspronkelijke tijdsluiting |
| Water/heat → CDE/AGE; CDE → crop via salinity | Eenzijdig zonder stress, wederzijds met stress | Native constituent-law, opname/transportfluxen, massa/leeftijd, bronleeftijd en koude historie; geen generiek waterbewijs als solutebewijs |
| Interceptie/ET ↔ crop/pond/water | Wederzijds; gedeelde canopy en water | Verdampingspartitie, reservoir, subdagforcing, geen dubbel tellen |
| Tijd → alle actieve processen | Eenzijdige scheduling plus feedback naar dt | Eventgrenzen, grote/kleine dt, geweigerde stap verandert geen eventindex |
| Restart ↔ alle actieve processen | Gedeelde serialized state, geen fysische onafhankelijkheid | Volledige relevante native parts, immutable metadata, coherente malformed states, exact warm/cold |
| Alleen read-only uitvoerobserver ↔ fysica | Onafhankelijk mits echt read-only en uitgevoerde bron gelijk blijft | Bron-/objectcustody plus korte integratiecontrole; uitvoerkalenderstate zelf kan wel persistent zijn |
| SWTILL1 + SWBOTB9 | **Buiten gebruikersscope** | Geen modelruns, ook geen negatieve selectie; geen migratieachterstand |
| Microscopic root + frost; microscopic root + compensation | **Historisch verboden**, volgens actuele reader en oorspronkelijke beperking | Guard behouden; geen Cartesian campaign selecteren |
| Tillage + hyst/snow/frost/solute buiten active_tillage-domein | **Niet gekwalificeerd/afgeschermd**, niet universeel fysisch onmogelijk | Eerst state/cache/fluxcontract; daarna gezamenlijke interactietest; geen guardverwijdering op basis van A alleen |

Pairwise is alleen passend wanneer alle relevante gedeelde owners en fluxen
door die paren worden gedekt. De beide uitgevoerde praktijkproeven zijn expliciet
driewegproeven; pairwise alleen zou event→cache→drain en water→heat→root missen.
De matrix markeert ononderzochte paren conservatief als niet gekwalificeerd.
Die classificatie is geen wetenschappelijke ongeldigheidsverklaring.

Praktische selectie:

1. Bepaal bron-, input-, schema-, fysica- en numerieke delta op echte Git-objecten.
2. Hergebruik ongewijzigde A slechts met bewezen domein en onveranderde dependencies.
3. Test nieuw/gewijzigd B inclusief indirecte feedback, gedeelde state en relevante triples.
4. Selecteer een kleine C-representant per resterend interactieregime.
5. Onbekende dependency, ontbrekend bewijs of niet gedekte state blokkeert erfadvies.

tools/modularity01/select.py implementeert een kleine, conservatieve research-
selectiehulp voor deze gevonden grens. Ze verwijdert geen bestaande gate en
autoriseert nooit zelf proof inheritance. Ze selecteert alle paren en een
hogere-ordeproef binnen de opgegeven modules; verdere reductie vereist ownerreview.
