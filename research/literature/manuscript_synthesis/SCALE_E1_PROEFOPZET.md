# SCALE E1 · voorstel voor de tweekolommenproef

## Bestaand ontwerp en bewijs

Het [PUB-SG-onderzoeksontwerp](https://github.com/abhedwig-cell/SWAP5/blob/a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5/docs/publications/PUB-SG_SCIENTIFIC_CONTRACT.md) legt een tweekolommenproef vast als E1. Het ontwerp en het [experimentenregister](https://github.com/abhedwig-cell/SWAP5/blob/a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5/docs/publications/EXPERIMENT_REGISTER.md) zijn bewaard als historische stukken. Ze geven richting aan de proef. In de geraadpleegde canonieke publicatie- en integratiebestanden en de GitHub-resultaten voor PUB-SG, equivalente kolommen, aggregatie en heterogeniteit is geen uitgevoerde E1-vergelijking aangetroffen.

| Geraadpleegd bewijs | Wat de proef daarvan kan hergebruiken |
|---|---|
| [F-GC20](https://github.com/abhedwig-cell/SWAP5/blob/a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5/integration/f-ci/F-CI77_STATUS.json) en [F-GC25](https://github.com/abhedwig-cell/SWAP5/blob/a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5/integration/f-gc/F-GC25_G05_CAPABILITY_QUALIFICATION.json) | Oppervlakteweging, uitwisselingsboekhouding en tegelvolgorde. De F-GC25-proef voor gelijkwaardigheid betreft één tegel. |
| [F-GC49D](https://github.com/abhedwig-cell/SWAP5/blob/a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5/docs/status-a/POST_STATUS_A_CURRENT_STATE.md) | Een gekwalificeerd venster met gemengde N:1- en 1:1-topologie. De toepassingsbeschrijving laat overdraagbaarheid van heterogene kolommen expliciet open. |
| [QS1](https://github.com/abhedwig-cell/SWAP5/blob/a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5/docs/science/F-ROMV2_D7_QS1_ADJUDICATION.md) | Voorbeeld van teken- en timingfouten ondanks een sluitende waterbalans, binnen verticale modelreductie. |

## Vergelijking onder een opgelegde stijghoogte

Kies uit bestaande, gekwalificeerde invoergevallen twee hydraulisch verschillende profielen van gelijke oppervlakte. Houd atmosfeer, geometrie, wortelconfiguratie en drainagekeuze gelijk binnen een gedeeld geldig bereik. Varieer in deze eerste proef alleen de bodemhydrauliek, met twee gecatalogiseerde materialen en een fysisch uitlegbaar contrast. Gebruik voor alle armen Full Richards, dezelfde tijd- en roostertoleranties en dezelfde stijghoogtereeks bij hetzelfde vaste koppelvlak. Controleer het teken en de eenheden bij omzetting van de opgelegde hydraulische stijghoogte naar onderranddrukhoogte.

1. **Referentie.** Simuleer beide kolommen apart. Weeg uitwisseling, ET en berging op basis van oppervlakte.
2. **Effectieve kolom.** Bepaal één fysisch toelaatbare effectieve parameterisatie op een afzonderlijk kalibratievenster. Gebruik daarbij de gewogen bergingscurve en het tijdsprofiel van uitwisseling als doelen en leg de parameters vast vóór de toets. Gebruik dezelfde parameterisatie voor alle toetsvensters.
3. **Identiteitscontrole.** Herhaal de oppervlakteweging met twee kopieën van een homogeen profiel en vergelijk met één identieke kolom voor het hele oppervlak. Daarmee worden fouten in eenheden, oppervlakteweging of tijdsaggregatie zichtbaar.

Kies vóór uitvoering één toetsvenster met geringe dynamiek en één onafhankelijk venster waarin een neerslagpuls en een stijgende of dalende opgelegde stijghoogte de onderrandrespons kunnen veranderen. Leg begincondities vast via dezelfde forcing voor het voortraject. Bewaar de ruwe begin- en eindberging per kolom, zodat een verschil door de gekozen initialisatie controleerbaar blijft.

## Concrete startconfiguratie voor de technische voorproef

Gebruik de bestaande [LOW05-A-progressproef](https://github.com/abhedwig-cell/SWAP5/blob/a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5/tests/fmig431/test_low05a_progress.f90) als uitvoeringsreferentie. Die oefent de gewone getypeerde Reference-route met DATE5/HBOT5 en een wisselende onderranddrukhoogte. Neem eerst de ongewijzigde controle over. De proef gaat van `-75` naar `-74 cm` in `0,5 d` en bevat een vervolgstap met `-73,75 cm`. Het bestaande resultaat kwalificeert de toepassing van de onderrandvoorwaarde en het gedrag bij verkorte stappen en restart. De instellingen uit die proef geven geen algemene E1-nauwkeurigheidsgrens. [LOW05-A-protocol](https://github.com/abhedwig-cell/SWAP5/blob/a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5/docs/migration/F-MIG431-LOW05A_PROGRESS_PREREGISTRATION.md) · [Kwalificatie](https://github.com/abhedwig-cell/SWAP5/blob/a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5/docs/migration/F-MIG431-LOW05A_CLOSEOUT.md)

| Onderdeel | Gekozen startpunt | Te controleren vóór de pilot |
|---|---|---|
| Materialen | B01 en B03, elk 50% oppervlak, uit de vastgelegde Mualem-Van Genuchten-catalogus. Hun `KSATFIT` is respectievelijk 31,225016 en 19,077237 cm/d. Ook de retentieparameters verschillen. | Leg de volledige catalogusrijen vast. Verifieer de omzetting naar Reference-`cofgen`, inclusief de conventie voor `lambda` en uitgeschakelde `KSATEXM`. Vergelijk vooraf θ(h) en K(h) voor beide providers bij representatieve drukhoogten. |
| Beginconditie en bovenrand | Begin met de homogene broncontrole. Gebruik voor de gemengde combinatie één gemeenschappelijke drukhoogtegeschiedenis en per materiaal de daarbij passende vochttoestand. | Gebruik voor de gemengde armen dezelfde bovenrandforcing. De broncontrole gebruikt een materiaalafhankelijke evenwichtsflux. Die flux per materiaal opnieuw berekenen zou in de vergelijking ook de forcing laten variëren. Boek eventuele opstarttransiënten afzonderlijk. |
| Ondergrens | Een vast, gelijkgelegen ondervlak en dezelfde DATE5/HBOT5-tabel per arm. Gebruik de bekende bronreeks alleen voor de technische voorproef. | Leg de absolute datum en ondervlakhoogte vast als een latere toepassing van hydraulische stijghoogte naar drukhoogte moet worden omgerekend. Gebruik dezelfde externe aanvraagtijden, zodat de sampling op het voorsteleindpunt vergelijkbaar blijft. |
| Eerste vergelijking | Begin met een identiteitscontrole met twee identieke kopieën en een aparte rookproef met B01 en B03. Houd wortelopname en actieve drainage buiten deze technische voorproef. | Controleer geslaagde trajecten, fluxrichting, oppervlakteweging en massabalans. Een proef zonder actieve ET draagt geen conclusie over ET. Voeg pas na verificatie een afzonderlijk toetsvenster met een passende actieve processenconfiguratie toe. |

De [catalogus](https://github.com/abhedwig-cell/SWAP5/blob/04807fdcf45453a59b7f6c99fe97f1286c172833/integration/f-ross/F-ROSS01_GATE_C1_MATERIAL_CATALOG.json) is op blobidentiteit vergeleken met de [F-ROSS13-bronverwijzing](https://github.com/abhedwig-cell/SWAP5/blob/a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5/integration/f-ross/F-ROSS13_TRANSIENT_36_MATERIAL_QUALIFICATION_CONTRACT.json). De RossFast-kwalificatie draagt de herkomst van de materiaalrijen. Voor de combinatie met de Reference-toepassing is een aparte technische verificatie nodig. B12 blijft beschikbaar voor een vervolg met grotere doorlatendheidscontrasten. Het oorspronkelijke [prestatiecatalogusitem](https://github.com/abhedwig-cell/SWAP5/blob/a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5/benchmarks/performance/workload-catalog.json) legt de B12-parameters vast en signaleert dat daar geen volledige uitvoerbare B12-casus bij zat.

Deze keuzes maken de technische voorproef concreet. De effectieve parameterisatie, onafhankelijke toetsforcing, uitvoerbare configuraties en de hydrologische relevantiedrempel blijven open voor E1. De technische kolomproef is uitgevoerd op de vastgelegde LOW05-A-versie. Zie [de trajectresultaten](SCALE_E1_TRAJECTORY_RESULT.md).

## Controle van de materiaalomzetting

De catalogusrijen voor B01 en B03 hebben beide `h_enpr = 0 cm`. De Reference-provider gebruikt voor deze tak `cofgen(1:7)` voor achtereenvolgens θr, θs, KSATFIT, α, λ, n en m = 1 − 1/n. Rij 9 krijgt de cataloguswaarde `h_enpr`. De waarde van λ gaat rechtstreeks naar rij 5 en wordt in K gebruikt als exponent van de effectieve verzadiging. Gebruik `KSATEXM` uitgeschakeld. Voor de overige rijen dient bij het opbouwen van de pilot de getypeerde LOW05-A-initialisatie als uitgangspunt. Controleer expliciet welke waarden de daadwerkelijk geselecteerde provider en numerieke opties gebruiken. [Parameterherkomst](https://github.com/abhedwig-cell/SWAP5/blob/a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5/docs/science/soil-hydraulic-parameter-provenance.md) · [Fortran-provider](https://github.com/abhedwig-cell/SWAP5/blob/a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5/src/solver/mod_b110_default_mvg_provider.f90)

Voor de onderstaande negatieve drukhoogten vallen beide materialen binnen de gewone onverzadigde tak. Daar geven de bronformules, met $S_e = (1 + |\alpha h|^n)^{-m}$, een vochtgehalte $\theta_r + (\theta_s - \theta_r) S_e$ en een doorlatendheid $K_\mathrm{satfit} S_e^\lambda [1-(1-S_e^{1/m})^m]^2$. De waarden zijn onafhankelijk uit de gelezen bronformules berekend. De punten zijn vervolgens geverifieerd met de gecompileerde Reference-provider op O0 en O2. Zie de [uitvoer en reproduceerinstructies](SCALE_E1_PROVIDER_RESULT.md).

| Drukhoogte (cm) | θ B01 (m³/m³) | K B01 (cm/d) | θ B03 (m³/m³) | K B03 (cm/d) |
|---:|---:|---:|---:|---:|
| -150 | 0,182830 | 0,032090 | 0,277462 | 0,123110 |
| -75 | 0,265127 | 0,376182 | 0,344864 | 0,627579 |
| -74 | 0,266816 | 0,392669 | 0,346059 | 0,645211 |
| -73,75 | 0,267242 | 0,396924 | 0,346359 | 0,649717 |
| -50 | 0,314760 | 1,234192 | 0,377539 | 1,346926 |
| -25 | 0,379419 | 5,296518 | 0,414597 | 3,515233 |
| -10 | 0,415921 | 14,211734 | 0,434931 | 7,396787 |

De doorlatendheid van B03 is bij `-75 cm` groter dan die van B01, terwijl B01 bij `-25 cm` beter doorlatend is. Het contrast hangt dus af van de vochttoestand. De LOW05-A-reeks rond `-75 cm` blijft de eerste controle op uitvoering en boekhouding. Een extra, onafhankelijk gekozen natter toetsvenster kan later onderzoeken of het verschil in K doorwerkt in de geïntegreerde onderrandflux. De keuze van dat venster vereist controle van de drukhoogten door het hele profiel en van het geldigheidsbereik van de randvoorwaarden.

## Beoordeling en vervolg

Gebruik de onderrandflux per geaccepteerd interval om opwaartse en neerwaartse volumes apart te integreren. Rapporteer ook netto-uitwisseling, cumulatieve actuele ET, wortelzoneberging en het tijdstip van een eventuele fluxomkering. Toets de waterbalans per arm in de bestaande modeltolerantie en voer een verfijningscontrole uit om te bepalen of het verschil groter is dan de numerieke fout. Leg de drempel voor hydrologische relevantie vóór de toets vast op basis van het beoogde toepassingsdoel. Rapporteer de uitkomst ook als de effectieve kolom binnen die drempel blijft.

De opgelegde stijghoogte is invoer. De proef kan dus geen afwijking in een berekende grondwaterstand aantonen. Een vervolgstap met wederzijdse koppeling vereist een gekwalificeerde gekoppelde configuratie en een concrete hypothese over het effect van het gemeten fluxverschil op stijghoogte. Dat is vooral relevant als het verschil de numerieke fout overstijgt en door timing, fluxrichting of volume betekenisvol is. De materiaalkeuze is voorlopig vastgelegd voor de technische voorproef. Kalibratie- en toetsvensters en toleranties voor E1 staan nog open. De afzonderlijke proefuitvoer dekt de technische voorproef. De hoofdvergelijking met een effectieve kolom wacht op definitieve preregistratie.

## Effectieve kolom

De [synthetische vergelijking met één effectieve kolom](SCALE_E1_EFFECTIVE_RESULT.md) is uitgevoerd in twee halve-dagvensters. Daarbij is de geometrie van de technische steunfixture gecorrigeerd en is per beginstand een nulproef uitgevoerd. Ruimte- en tijdverfijning, actieve ET en grondwaterterugkoppeling blijven buiten de uitgevoerde proef.
