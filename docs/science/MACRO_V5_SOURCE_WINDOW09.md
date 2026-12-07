# Eigen herstart over het eerste echte forcingvenster

De publieke v5-route is gericht doorgetrokken tot de eerste oorspronkelijke
regengrens en de eerste natte stap, vóór de dagelijkse gewas-/weerwisseling.
Het bereik blijft het afzonderlijke, exact geïdentificeerde watergeval met
expliciete materiaaldeclaratie. Een algemene invoerfamilie of volledige
historische equivalentie volgt hier niet uit.

## Aangetoonde lokale-klokfout

De eerdere eigen PUBLIC08-herstart op0,002dag bevatte een canopy-bronvenstereinde
van0,0020000000004074536dag. De producent trok de grote kalenderoorsprong af van
een al afgeronde forcingvraag. De afwijking4,07e-13dag overschrijdt de bestaande
64epsilon-voltooiingsgrens. O0/O2 bevestigen dat de bestaande Rutter-overgang
deze onvoltooide bron terecht weigert, zonder de volledige toestand te wijzigen.

Alleen de invoerkoppeling is gecorrigeerd: het eerste, op DTMAX afgekapte venster
behoudt het exact gedeclareerde lokale stapeinde. De fysieke wetten, minimale
stap, voltooiingsgrens, schema en herstartbytes worden niet aangepast.
Een daadwerkelijk opnieuw berekende producent levert dezelfde toestandwoorden,
met uitsluitend dat venstereinde en de consequent gewijzigde checksum anders.
De oude herstart blijft een expliciet geweigerde oorspronkelijke invoer.

## Droog naar echte regen

Vanaf de nieuw berekende eigen toestand op0,002dag loopt de geselecteerde route
naar0,8665dag: het echte einde van het eerste droge regenvenster. Daarna volgt
één oorspronkelijke DTMAX tot0,8685dag met positieve regen en canopyvoorraad.
De bron is0,301mm over het interval van dag1 op0,86650 tot dag2 op0,01700.
De bestaande regenlezer vormt dit in zijn reeds beschikbare oorspronggebonden
klokframe. De eerste dagelijkse gewas-/ET-invoer, dynamische hydraulische
Feddes-opname, Cauchy- en DRAMET3-eigenaren blijven behouden.

O0/O2 leveren bytegelijke volledige native toestanden. Een echte aangescherpte
natte afwijzing behoudt alle toestandwoorden; de kleinere retry is gelijk aan
de directe kleinere route. Een aparte-proces eigen herstart is exact gelijk
aan de warme voortzetting. De retry heropent het normale runtimebeleid vanuit
de volledige bewaarde toestand en claimt geen hergebruik van dezelfde solver.
De onafhankelijke voorraadcontrole omvat matrix, alle macrodomeinen, pond en
canopy. De grootste lokale afwijking is1,26e-13cm, binnen het bestaande1e-9cm
budget. De langste lokale route duurde3,59s; iedere native route blijft20s.

De nieuwe publieke ingang `app/hybrid_water/macro_window09.py` leest dezelfde
bronbestanden en expliciete declaratie en een eigen `--checkpoint`. Met
`--to-source-boundary` wordt het resterende eerste droge venster uitgevoerd;
anders de volgende kleine brongebonden stap. Een onvoltooide oude mini-staart
publiceert geen vervolgtoestand. De generieke projectopdracht blijft ongewijzigd.

Actuele toelating en oorspronkelijke bewijsrollen staan afzonderlijk in
`integration/macro-window09/`. `MACRO_EXTENDED_READY=false`,
`MACRO_HISTORICAL_COMPLETE=false` en `MACRO_SCIENTIFIC_EQUIVALENCE=NOT_QUALIFIED`
blijven gelden.
