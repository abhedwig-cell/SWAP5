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

## Beoordeling en vervolg

Gebruik de onderrandflux per geaccepteerd interval om opwaartse en neerwaartse volumes apart te integreren. Rapporteer ook netto-uitwisseling, cumulatieve actuele ET, wortelzoneberging en het tijdstip van een eventuele fluxomkering. Toets de waterbalans per arm in de bestaande modeltolerantie en voer een verfijningscontrole uit om te bepalen of het verschil groter is dan de numerieke fout. Leg de drempel voor hydrologische relevantie vóór de toets vast op basis van het beoogde toepassingsdoel. Rapporteer de uitkomst ook als de effectieve kolom binnen die drempel blijft.

De opgelegde stijghoogte is invoer. De proef kan dus geen afwijking in een berekende grondwaterstand aantonen. Een vervolgstap met wederzijdse koppeling vereist een gekwalificeerde gekoppelde configuratie en een concrete hypothese over het effect van het gemeten fluxverschil op stijghoogte. Dat is vooral relevant als het verschil de numerieke fout overstijgt en door timing, fluxrichting of volume betekenisvol is. Materiaalkeuze, kalibratie-/toetsvensters en toleranties zijn nog niet vastgelegd. Dit voorstel bevat geen uitgevoerde proef of definitieve preregistratie.
