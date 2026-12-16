# Volledige energierekening: systeemgrens en nog open bereik

Deze aanvulling verandert het toegelaten energiecontract van Science54 niet.
De oorspronkelijke numerieke B1-bodemwarmte is een geleidingsmodel; de optionele
E08/E52-uitbreidingen hebben een expliciet ruimer fysisch model. Een reproduceerbare
implementatie van het oorspronkelijke model en een volledige energierekening zijn
afzonderlijke oordelen.

## Oorspronkelijke vergelijking en voorraad

De letterlijke `SWAP/temperature.f90` uit bronarchief SHA256
`1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151`
heeft member-SHA256
`92c39d296f41a60cfe3b66f8d1886ea938a53b4e0ea49e7ae1a23dd9680bd338`.
De materiaalrekening gebruikt de gemiddelde oude/nieuwe waterfractie; dezelfde
warmtecapaciteit vermenigvuldigt de oude en de nieuwe temperatuur in de
geleidingsvergelijking. De zelfstandige lezer `energy_scope.py` controleert de
werkelijke bronregels en de exacte symbolische identiteit:

`C1*T1 - C0*T0 - Cmid*(T1-T0) = (C1-C0)*(T1+T0)/2`.

Dit geldt voor de lineaire mengvoorraad bij vaste geometrie en vaste vaste-stof-
fractie, en waterfracties binnen het poriënvolume. Vermenigvuldiging met `dz`
geeft voorraad per oppervlak. Bij veranderende waterfractie hoort een fysieke
voorraadrekening ook de echte enthalpie van water- en gastransport te bevatten.
De identiteit levert op zichzelf geen gemeten warmtefout: daarvoor moeten alle
buitenpoorten van precies dezelfde daadwerkelijke transactie zijn gemeten.
Het eerdere tegenfeitelijke `C*dT`-verschil wordt daarom niet opgewaardeerd tot
een vastgestelde B1-fout. Er is geen oorspronkelijke/default B1-correctie gekozen.

## Eigenaren en vereiste bewijsstukken

| Controlevolume | Vereiste voorraad en buitenpoorten | Huidige kwalificatie |
| --- | --- | --- |
| Warme vaste bodem met vloeibaar water en gas | Vaste referentie-enthalpie, begin/eind water en temperatuur per cel; werkelijke water/gas-grens- en bronstromen met donortemperatuur; geleiding en oppervlaktecontact | E08/E52, uitsluitend het vastgelegde model en materiaalbereik |
| Oppervlaktewater/ijs en overgang naar kale bodem | Vloeibare/ijsvoorraad en latente warmte; straling, atmosferisch contact, neerslag, damp, drainage/export; precies dezelfde oorsprong over leegloop | E52 met oorspronkelijke native Windows/Ubuntu O0/O2-bewijzen |
| Onderschepte warme vloeistof en eenvoudige gewas-/Rutterroute | Gemeten werkelijke onderscheppingsvoorraad, temperatuur, neerslag/damp/export; eigenaar voor capaciteit/harvest-overgang | Afzonderlijk E24/E26-bereik; geen automatische samenvoeging met iedere E52-route |
| Algemene levende/dode gewasvoorraad | Droge/vochtige biomassa, warmtecapaciteiten, temperatuureigenaar, groei/respiratie/harvest en eventuele chemische voorraad | Open: geen universele voorraad- en poortdefinitie toegelaten |
| Algemene vijver/reservoir buiten de expliciete oppervlaktefase | Massa, fase, temperatuur, geometrie en alle verbindingen/uitlaten; iedere interne verbinding aan beide zijden dezelfde enthalpie | Open buiten het daadwerkelijk gekwalificeerde fasevolume |
| Bevriezende bodem | Bodemijs-/vloeistofmassa, latente voorraad, consistente ontdooi-/vriesreferentie en watertransport | Open voor algemene bodemvriesenthalpie; sneeuw/ijs aan het oppervlak bewijst dit niet |
| Reacties en onbekende externe donoren | Expliciete reactie-energie of donorenthalpie, eigenaar en eenheden | Open zodra actief; ontbrekende bijdrage mag niet nul worden ingevuld |

## Acceptatie van een volgende uitbreiding

Een volgende proef krijgt vooraf een concrete actieve voorraad, eigenaar en
volledige lijst poorten. Zij moet per cel en vanaf dezelfde vaste oorsprong sluiten;
interne contacten vallen exact tegen elkaar weg. Massaverlies draagt dezelfde
enthalpie in de voorraad en in de export. Een geactiveerde maar onbekende donor
weigert de proef. Een even grote tegengestelde lokale fout, ontbrekende actieve
poort, dubbel intern contact, reset van de oorsprong en foutieve temperatuurnul
mogen geen geldig sluitingsbewijs opleveren.

E52 behoudt zijn oorspronkelijke grenzen `1e-9 J/cm2` en `1e-12 kg/m2` en
bron-/HTTP-identiteiten. Het opnieuw lezen van dezelfde Git-bytes is hergebruik;
het levert geen nieuwe host-, procescombinatie- of veldkwalificatie op. De huidige
Science55-waterproef heeft geen gemeten volledige thermische buitenpoorten en
wordt daarom niet als nieuwe energieproef geboekt.

De praktische release blijft bruikbaar binnen haar geregistreerde profielen en
beperkingen. `whole_SWAP_energy_qualified=false`, universele particuliere rollback
en historische wetenschappelijke gelijkwaardigheid blijven open.
`SWTILL=1` met `SWBOTB=9` blijft uitgesloten, ook uit negatieve controles.
