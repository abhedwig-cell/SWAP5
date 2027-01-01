# SCALE E1 · droge en natte drukstap op vier roosters

Bij het strengste geteste tijdsbudget van 0,0025 cm nam de effectieve kolom over vier roosters 0,8482 tot 0,8491% minder water op dan de expliciete referentie in het droge venster. In het natte venster was dat 0,7951 tot 0,7955%. De natte vergelijking op acht cellen was bij het ruimste budget duidelijk gevoeliger voor de tijdsdiscretisatie. De studie betreft een synthetische kolom van 3 cm met een voorgeschreven onderranddrukhoogte.

## Proefopzet

Op dezelfde [historische LOW05-A-bronrevisie](SCALE_E1_TX_DIAGNOSTICS.md) zijn de oorspronkelijke cellen ongesplitst gelaten of elk in twee, vier of acht cellen gesplitst. Elke variant gebruikt dezelfde materialen, nulflux aan de bovenrand en een droog (−75 → −74 cm) en nat (−25 → −24 cm) onderrandtraject over 0,5 dag. Per combinatie loopt ook een nulproef met constante onderranddrukhoogte. De expliciete referentie is het gemiddelde van de B01- en B03-wateropname met gelijke oppervlakteweging.

De eerste reeks gebruikt tijdsbudgetten 0,01 en 0,005 cm en maximaal 24 halveringen per transactie. De tweede reeks gebruikt 0,005 en 0,0025 cm en maximaal 28 halveringen. Het dubbele budget laat zien of het hogere maximum de voltooide trajecten beïnvloedt. De grens voor de genormaliseerde tijdsindicator bleef 1 en de massatolerantie 1 × 10⁻¹² cm. Het maximum van 512 geaccepteerde deelstappen per venster bleef gelijk.

## Verschil in cumulatieve wateropname

De tabel geeft 100 × (effectief − expliciet) / expliciet. De kolomkoppen noemen het tijdsbudget in cm. Voor 0,005 cm zijn de resultaten met maximaal 28 halveringen opgenomen.

| Cellen | Droog 0,01 (%) | Droog 0,005 (%) | Droog 0,0025 (%) | Nat 0,01 (%) | Nat 0,005 (%) | Nat 0,0025 (%) |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | −0,84733 | −0,84768 | −0,84909 | −0,81081 | −0,79548 | −0,79551 |
| 8 | −0,84733 | −0,84744 | −0,84869 | −0,70220 | −0,79523 | −0,79521 |
| 16 | −0,84758 | −0,84902 | −0,84864 | −0,79504 | −0,79508 | −0,79512 |
| 32 | −0,84766 | −0,84869 | −0,84819 | −0,79509 | −0,79509 | −0,79510 |

Op het 32-celrooster bij 0,0025 cm was de expliciete opname droog 0,042549356 mm en nat 0,063079056 mm. De effectieve opname bedroeg respectievelijk 0,042188455 en 0,062577513 mm. Ten opzichte van 0,005 cm veranderde het relatieve verschil op elk rooster met maximaal 0,00142 procentpunt in het droge venster en 0,000047 procentpunt in het natte venster. De twee strakste budgetten laten weinig gevoeligheid zien voor deze verfijning van tijd en rooster. Deze reeks geeft geen convergentieorde of onafhankelijke foutgrens.

Bij acht cellen veranderde de natte vergelijking van −0,70220% bij 0,01 cm naar −0,79523% bij 0,005 cm. B03 legde het halve dagvenster bij 0,01 cm af in één geaccepteerde deelstap met een genormaliseerde tijdsindicator van 0,99757 en een gemeten massaresidu van nul. Bij 0,005 cm waren het 81 deelstappen. De gemeten B03-opname veranderde daarbij van 0,04452761 naar 0,04464591 mm. Dit is een concreet voorbeeld van gevoeligheid voor het tijdscriterium ondanks een sluitende waterbalans.

## Weigeringen en rekenwerk

Van de 192 aangevraagde kolomruns per compilerstand slaagden er 189, waaronder alle 96 nulproeven. Alle 72 unieke drukstapcombinaties van rooster, tijdsbudget, venster en materiaal zijn ten minste eenmaal voltooid. De drie weigeringen betroffen het natte 32-celvenster bij 0,005 cm en 24 toegestane halveringen. Elke aanvraag stuitte in de eerste transactie op 25 tijdsafwijzingen. Er waren geen solver- of massa-afwijzingen en de vastgelegde applicatierevisie bleef nul. Met maximaal 28 halveringen slaagden deze drie runs. De andere runs bij 0,005 cm gaven met beide maxima exact dezelfde gerapporteerde uitkomsten. De proef bepaalt het minimaal benodigde aantal halveringen voor de drie weigeringen niet.

Het hoogste absolute massaresidu van een geaccepteerde deelstap in beide reeksen was 1,36 × 10⁻²⁰ cm. Het natte venster van B03 op 32 cellen en bij 0,0025 cm vergde 196 geaccepteerde deelstappen en 3060 tijdsafwijzingen. Dit zijn aantallen pogingen, geen gemeten rekentijden. De uitkomsten onderbouwen de wateropname voor deze voorgeschreven randvoorwaarde. Fysische nauwkeurigheid bij velddynamiek en bij terugkoppeling met MODFLOW is buiten deze proefopzet gebleven.

## Reproductie

Volg de [transactiediagnose](SCALE_E1_TX_DIAGNOSTICS.md#reproductie) tot de twee `tx_diag`-bestanden zijn aangemaakt. Maak in `tests/fmig431` de onderstaande kopieën en pas de [proefpatch](SCALE_E1_SPATIAL.patch) vanuit die map toe.

```sh
for suffix in spatial spatial_tight; do
    cp scale_e1_tx_diag.f90 "scale_e1_tx_${suffix}.f90"
    cp run_scale_e1_tx_diag.py "run_scale_e1_tx_${suffix}.py"
done
patch -p1 < /pad/naar/SCALE_E1_SPATIAL.patch
```

Gebruik afzonderlijke checkouts per rooster. Draai de [roostersplitser](SCALE_E1_SPATIAL_GRID.py) op de consistente viercelfixture met factor 2, 4 of 8. Voer beide Python-runners vanuit de hoofdmap uit met GNU Fortran 14.2.0 zoals in de transactiediagnose, met `OMP_NUM_THREADS=1`. Stel `LOW05A_RESULT` per reeks en rooster in op een eigen uitvoerpad. O0 en O2 leverden identieke diagnostische regels. De [meetuitvoer en bronhashes](SCALE_E1_SPATIAL_RESULT.json) bewaren die regels één keer per proef.

De [terugkoppelingsproef](SCALE_E1_FEEDBACK_RESULT.md) hergebruikt de strenge viercelinstelling en controleert het eindpunt afzonderlijk met MODFLOW 6.
