# SCALE E1 · grondwaterterugkoppeling in één synthetisch venster

Met grondwaterterugkoppeling nam de effectieve kolom 0,37 tot 0,70% minder water op dan de expliciete B01/B03-referentie. Daardoor eindigde de berekende grondwaterstijghoogte 0,012 tot 0,021 mm hoger. De uitkomsten gelden voor twee gekozen lineaire grondwaterresponsen en twee synthetische beginstanden. Het onafhankelijke eindpunt is nagerekend met MODFLOW 6.8.0. Deze proef toetst uitwisseling op vensterniveau.

## Proefopzet

De [ruimtelijke proef](SCALE_E1_SPATIAL_RESULT.md) legde dezelfde onderranddruk op aan alle armen. Hier bepaalt de opgenomen hoeveelheid water mede de onderrandstijging. De SWAP-berekening gebruikt dezelfde 3 cm dikke viercelkolom, B01 en B03 op elk 50% oppervlak, dezelfde effectieve curve, nulflux aan de bovenrand en een droog (−75 cm) en nat (−25 cm) beginprofiel. Iedere aanroep start opnieuw bij dezelfde beginconditie voor het betreffende materiaal. Over 0,5 dag loopt de DATE5/HBOT5-randvoorwaarde lineair van de beginwaarde naar de onderzochte eindwaarde. De SWAP-tijdsinstelling is 0,0025 cm met maximaal 28 halveringen en een massatolerantie van 10⁻¹² cm.

De grondwatercel zou zonder SWAP-opname 1 cm stijgen. Voor een eindstijging Δh en een cumulatieve, positieve SWAP-opname U geldt per eenheid grondoppervlak `C × (Δh − 1 cm) + U(Δh) = 0`. De expliciete respons gebruikt het gemiddelde van de B01- en B03-opnames bij dezelfde Δh. Voor de effectieve variant wordt het nulpunt opnieuw bepaald met de opname van de effectieve kolom. Bisectie zoekt in [0, 1] cm. Elke oplossing heeft een actief tekenwisselend interval met breedte ten hoogste 10⁻⁷ cm en een balansresidu kleiner dan 5 × 10⁻⁹ cm. Beide C-waarden zijn gekozen illustratieve responscoëfficiënten. Ze combineren de capacitantie van de stijghoogtetoestand en de horizontale geleidbaarheid over het halve dagvenster. Ze zijn geen fysische kalibratie en worden niet als extra fysische reservoirinhoud bovenop SWAP geboekt.

## Uitkomsten

| Beginstand | C | Opname expliciet (mm) | Opname effectief (mm) | Relatief verschil | Eindstijghoogte effectief min expliciet (mm) |
|---|---:|---:|---:|---:|---:|
| Droog | 0,005 | 0,022956 | 0,022851 | −0,457% | +0,02098 |
| Droog | 0,020 | 0,035057 | 0,034812 | −0,699% | +0,01225 |
| Nat | 0,005 | 0,027903 | 0,027800 | −0,371% | +0,02070 |
| Nat | 0,020 | 0,047971 | 0,047673 | −0,619% | +0,01485 |

Wanneer de kolom minder opneemt, valt de daling ten opzichte van de vrije grondwaterstijging kleiner uit. De hogere eindstijghoogte vergroot vervolgens de opname door de effectieve kolom. In deze vier vergelijkingen dempt die terugwerking het verschil in opname ten opzichte van het vaste druktraject van +1 cm. De uitkomst voor andere grondwaterresponsen of dynamische vensterreeksen volgt hier niet uit.

## Onafhankelijke MODFLOW-controle

Een lineair, volledig verzadigd testmodel bevat één berekende cel en één buur met opgelegde stijghoogte. De cellen zijn 1 × 1 m en de laag is 1 m dik. Beide starten op 0 m. De CHD-buur krijgt 0,02 m gedurende één tijdstap van 0,5 dag. De opslagterm voor de berekende cel levert C/2 en de verbinding met de CHD-buur levert de andere C/2 over het venster. Een WEL-onttrekking voert de SWAP-opname af in m³/d. De twee nulproeven zonder WEL-opname leveren 1 cm stijging. Voor elk van de acht eindpunten is een nieuw MODFLOW-proces gestart. De berekende stijghoogte week maximaal 3,27 × 10⁻⁸ cm af van het eindpunt uit de bisectie. Het maximale door MODFLOW gerapporteerde budgetresidu was 5,421 × 10⁻²⁰ m³/d. De afzonderlijke SWAP-massacontroles slaagden en de meetuitvoer was bij O0 en O2 identiek. Een herhaling van de gehele MODFLOW-reeks gaf identieke numerieke uitvoer.

De losse WEL-doorrekeningen toetsen teken, eenheden en de eindpuntrespons onafhankelijk van de algebraïsche grondwatervergelijking. De geaccepteerde productie-interface gebruikt een prepared solve, de SWAP-correctortangent en afzonderlijke commit van toestand en uitwisselingsboekhouding. De proef gaat niet over dat uitvoeringspad. F-GC49D levert daarvoor al technische dekking van de N:1-topologie en sluit de wetenschappelijke overdraagbaarheid naar heterogene kolommen expliciet uit. Een volgende vergelijkbare toepassing kan dezelfde drie materiaalarmen onder de bestaande productie-interface toetsen. Zij moet de stap van DATE5/HBOT5 naar de vaste fysieke koppelinterface expliciet vastleggen. [F-GC49D](https://github.com/abhedwig-cell/SWAP5/blob/cd00a529353ceeb01e0e265d79c9fd1a33f41920/integration/f-gc/F-GC49_STATUS.json) · [Koppelcontract](https://github.com/abhedwig-cell/SWAP5/blob/cd00a529353ceeb01e0e265d79c9fd1a33f41920/docs/integration/SWAP5_MODFLOW6_FIXED_INTERFACE_CLOSEOUT.md)

## Reproductie

Volg de [verfijningsproef](SCALE_E1_REFINEMENT_RESULT.md#reproductie) tot het viercelrooster en de twee `scale_e1_time_grid`-bestanden klaarstaan. Kopieer in `tests/fmig431` de Fortran-driver en Python-runner naar `scale_e1_feedback.f90` en `run_scale_e1_feedback.py`. Pas vanuit die map de [patch](SCALE_E1_FEEDBACK.patch) toe met `patch -p1`. Plaats [SCALE_E1_FEEDBACK_ORACLE.py](SCALE_E1_FEEDBACK_ORACLE.py) daarnaast onder de naam `scale_e1_feedback_oracle.py`. Draai vanuit de repositoryhoofdmap `python tests/fmig431/run_scale_e1_feedback.py` met dezelfde GNU Fortran-opties als de [ruimtelijke proef](SCALE_E1_SPATIAL_RESULT.md#reproductie), `OMP_NUM_THREADS=1` en `LOW05A_RESULT` ingesteld op het gewenste JSON-pad.

Verifieer de Linux-release `mf6.8.0_linux.zip` met de SHA-256 uit het [resultaatbestand](SCALE_E1_FEEDBACK_RESULT.json). De release meldt `6.8.0+8680167.dirty`. Roep de [MODFLOW-controle](SCALE_E1_FEEDBACK_MF6.py) aan met het uitgepakte `mf6`-programma en het onbewerkte JSON-bestand van de SWAP-runner als argumenten. De [meetuitvoer](SCALE_E1_FEEDBACK_RESULT.json) bevat de SWAP-steunpunten, alle eindpunten, beide nulproeven en de bronhashes. [MODFLOW-release](https://github.com/MODFLOW-ORG/modflow6/releases/tag/6.8.0)
