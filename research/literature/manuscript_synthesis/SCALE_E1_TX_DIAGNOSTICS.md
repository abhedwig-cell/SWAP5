# SCALE E1 · diagnose van geweigerde tijdstappen

Alle 61 geweigerde drukstapberekeningen uit de [verfijningsproef](SCALE_E1_REFINEMENT_RESULT.md) putten het maximum van zestien tijdstaphalveringen in de eerste transactie uit. De solver convergeerde bij de laatste poging en het beschikbare tijdscertificaat overschreed de grens voor acceptatie. Bij de eerste geweigerde B03-proef volstond één extra halvering. Vervolgens kon de volledige droge viercelvergelijking bij het strengere tijdscriterium worden herhaald.

## Diagnose van de 61 weigeringen

De bestaande applicatie en de publieke `fmr_serialized_reference_backend_t%run_trial` zijn met dezelfde aanvraag uitgevoerd op de historische LOW05-A-revisie `85fca2c965b38d15bb3a2157d07fef00146e9aca`. De replay controleert uitkomst, aantal geaccepteerde deelstappen en, bij voltooiing, exacte overeenkomst van de geboekte berging en debieten. De proeven met 4, 8 en 16 cellen leverden respectievelijk 15, 22 en 24 weigeringen op. In iedere geweigerde aanvraag registreerde de replay 17 pogingen, 17 afwijzingen op het tijdscriterium, nul afwijzingen op solverconvergentie of massabalans en nul ontbrekende tijdscertificaten. Geen deelstap werd geaccepteerd. De voltooide tijd en de vastgelegde applicatierevisie bleven nul. Alle 72 nulproeven slaagden opnieuw.

## Extra halvering voor B03

B03 heeft vier cellen en krijgt een onderranddrukstap van −75 naar −74 cm in het aangevraagde venster van 0,5 dag. Het tijdsbudget bedraagt 0,005 cm. Een genormaliseerd tijdscertificaat van ten hoogste 1 voldoet aan het criterium.

| Maximaal aantal halveringen | Uitkomst | Geaccepteerde deelstappen | Afwijzingen op tijdscriterium |
|---:|---|---:|---:|
| 16 | Geweigerd | 0 | 17 |
| 17 | Venster voltooid | 62 | 635 |
| 18 | Venster voltooid | 62 | 635 |
| 19 | Venster voltooid | 62 | 635 |

Bij zestien halveringen was het laatste genormaliseerde tijdscertificaat 1,1238459696. De gerapporteerde uitkomsten bij zeventien, achttien en negentien halveringen kwamen exact overeen. De 635 afwijzingen horen bij het volledige halve dagvenster. Het maximum aantal halveringen geldt per transactie. Het grootste absolute massaresidu van een geaccepteerde B03-deelstap was 6,78 × 10⁻²¹ cm. De tijds- en massatoleranties zijn in deze diagnose gehandhaafd.

## Effectieve kolom in het droge viercelvenster

B01, B03 en de effectieve kolom zijn opnieuw doorgerekend met maximaal zeventien halveringen en een tijdsbudget van 0,005 cm. De expliciete referentie is het gemiddelde van de B01- en B03-opnames met gelijke oppervlakteweging.

| Tijdsbudget | Expliciete referentie (mm) | Effectieve kolom (mm) | Relatief verschil |
|---:|---:|---:|---:|
| 0,01 cm | 0,04254594 | 0,04218544 | −0,84733% |
| 0,005 cm | 0,04254753 | 0,04218687 | −0,84768% |

Het relatieve verschil veranderde ongeveer 0,00034 procentpunt. In dit droge venster is de gevoeligheid voor deze aanscherping van het tijdsbudget klein ten opzichte van het gemeten aggregatieverschil. Dit betreft één synthetisch profiel van 3 cm onder een voorgeschreven onderranddrukstap. Ruimtelijke convergentie, de gevoeligheid in het natte venster en de toepasbaarheid bij dynamische uitwisseling met MODFLOW blijven open. De benodigde herhalingen geven aanleiding om rekenkosten apart te meten als de proef wordt uitgebreid.

## Reproductie

Volg de [verfijningsproef](SCALE_E1_REFINEMENT_RESULT.md#reproductie) tot de bronbestanden voor `scale_e1_time_grid` en het gewenste rooster beschikbaar zijn. Maak in `tests/fmig431` drie kopieën van elk van de twee bronbestanden en pas de [diagnostiekpatch](SCALE_E1_TX_DIAGNOSTICS.patch) toe vanuit die map.

```sh
for suffix in diag retry pair; do
    cp scale_e1_time_grid.f90 "scale_e1_tx_${suffix}.f90"
    cp run_scale_e1_time_grid.py "run_scale_e1_tx_${suffix}.py"
done
patch -p1 < /pad/naar/SCALE_E1_TX_DIAGNOSTICS.patch
```

Draai vanuit de repositoryhoofdmap `python tests/fmig431/run_scale_e1_tx_diag.py` afzonderlijk voor de drie roosters. Gebruik het viercelrooster voor `run_scale_e1_tx_retry.py` en `run_scale_e1_tx_pair.py`. De diagnostische uitvoer van GNU Fortran 14.2.0 kwam bij O0 en O2 exact overeen. De [meetuitvoer en bronhashes](SCALE_E1_TX_DIAGNOSTICS.json) bewaren de identieke uitvoer één keer per proef.

In `SCALE_TX_DIAG` volgen na het label budgetniveau, venster, materiaal, transactie-uitkomst, pogingen, halveringen, geaccepteerde deelstappen, solverafwijzingen, massa-afwijzingen, tijdsafwijzingen, afwijzingen door ontbrekende certificaten, laatste solverstatus, laatste certificaatstatus, voltooide tijd in dagen, grootste absolute massaresidu van een geaccepteerde deelstap en hoogste gerapporteerde tijdsindicator over transacties. De retry- en pairproeven voegen de laatst waargenomen genormaliseerde indicator toe. Iedere regel eindigt met de gerapporteerde certificaatreden. De vensters 1 tot en met 4 staan voor droog constant, droge drukstap, nat constant en natte drukstap. De materialen 1, 2 en 3 staan voor B01, B03 en de effectieve kolom. In de retryproef indexeren de vier niveaus de maxima 16 tot en met 19 bij hetzelfde budget. De hoogste gerapporteerde indicator in een voltooid venster omvat de gerapporteerde eindwaarden van de transacties. Tussentijdse verworpen pogingen kunnen een hogere indicator hebben.

De [rooster- en tijdsbudgetproef](SCALE_E1_SPATIAL_RESULT.md) vult de droge en natte vergelijkingen aan tot 32 cellen.
