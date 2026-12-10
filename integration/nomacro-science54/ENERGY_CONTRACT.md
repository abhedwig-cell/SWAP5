# Energiecontract en resterende kwalificatie

De praktisch vrijgegeven niet-macropore routes en de afzonderlijke, optionele
energie-uitbreidingen hebben verschillende kwalificaties. Dit contract verbindt
de bestaande bewijzen aan hun oorspronkelijke bron; het verleent geen nieuwe
kwalificatie aan een andere bron of aan ongeteste combinaties.

## Voorraad, systeemgrens en lokale sluiting

Voor ieder geaccepteerd interval geldt voor het expliciete controlevolume:

`R_E = (E_soil + E_surface_phase) - E_origin - integral(P_exterior dt)`.

De oorsprong blijft dezelfde bij gedeeltelijke drainage, volledige afvoer van
de oppervlaktefase, overgang naar kale bodem en koud hervatten. Energievoorraden
en alle advectieve enthalpieën gebruiken dezelfde temperatuurnul. Een veranderende
warmtecapaciteit rechtvaardigt geen vervanging van de voorraadverandering door
alleen `C * delta(T)`. Werkelijke ontvangende en leverende waterstromen en hun
temperaturen moeten expliciet bekend zijn. Ontbrekende actieve poorten weigeren
de transactie; zij worden niet stilzwijgend nul.

Iedere bodemcel moet afzonderlijk sluiten. Interne geleiding en fase-bodemcontact
komen met tegengestelde tekens in de twee deelnemende volumes voor. Zij verdwijnen
uit de buitenbalans. Een sluitende kolomsom alleen is onvoldoende: tegengestelde
lokale fouten kunnen daarin wegvallen. Een intern contact dubbel meetellen is
eveneens een fout. Beide gevallen hebben bestaande negatieve controles.

De warme bodemvoorraad bevat de expliciet gemodelleerde voelbare warmte van vaste
stof, vloeibaar water en gas. De oppervlaktefase bevat vloeistof en ijs met hun
voelbare/latente enthalpie. Werkelijke straling, atmosferisch warmtecontact,
neerslagenthalpie, dampenthalpie, bodemgrenswarmte en externe waterenthalpie zijn
de buitenpoorten in de geselecteerde route. Een volledig afgevoerde fase heeft
geen fysieke massa of enthalpie meer. De afzonderlijk geboekte afrondingsrest
blijft zichtbaar; voorraad, oorsprong en poort worden daarvoor niet aangepast.

## Ongewijzigd bewijs

E52 (`b488b39acf365a54e43f3fe1764042235a83919c`,
`integration/nomacro-energy52/AUDIT/ENERGY52_SCIENCE_CLOSURE_V1.zip`,
SHA256 `56ef8973bb08fcd01985a0d149a6067bd0cfa76e75ea153f36381fc704a39aba`)
bevat de zelfstandige lezers en oorspronkelijke native Windows/Ubuntu O0/O2
resultaten voor de vastgelegde vervaardigde warme bodemroute met oorspronkelijke
waterstroming: gedeeltelijke faseafvoer, volledige verwarmde vloeistofafvoer en
werkelijke kale-bodemverdamping. Alle cellen en werkelijke oudercomponenten zijn
met 100 cijfers beoordeeld. De vaste energietolerantie is `1e-9 J/cm2`; de
massatolerantie is `1e-12 kg/m2`. De grootste volledige-oorsprongsrest bedraagt
`1.0301116591677456973e-10 J/cm2`, de grootste massarest
`3.6010605173671811e-13 kg/m2`.

Dezelfde bewijslijn omvat echte weigering, ongewijzigde geaccepteerde/pending/
publieke thermische bytes, directe herhaling en volledige native koude
voortzetting. De genoemde parameters zijn vervaardigde discriminatieproeven,
geen historische veldkalibratie. Afzonderlijke warme gewas-/Rutterbewijzen en
E25-werkruimtebewijzen behouden hun eigen domein; hun samenvoeging vormt geen
bewijs voor willekeurige combinaties.

## B1-correctie en interne rollback

Een numeriek gebrek in het oorspronkelijke B1-warmtemodel is hiermee niet
aangetoond. De oorspronkelijke B1/default/SRC-vergelijkingen blijven behouden.
Een correctie vereist een reproduceerbaar lokaal tegenvoorbeeld met oorspronkelijke
invoer en onafhankelijke energierekening, gevolgd door behoud van ongewijzigde
routes. Het wijzigen van particuliere werkbytes alleen is geen dergelijk bewijs.

E25 kwalificeert de overschrijf-eigenschappen van de oorspronkelijke warme
thermische werkruimten binnen zijn vastgelegde bereik. Science53 kwalificeert
een afzonderlijke optionele Feddes-herbevestiging na een echte impliciete
Newtonweigering. Het oorspronkelijke terugzetten van `h/theta/gwl/pond` alleen
herstelt niet alle worteluitvoer. Science54 onderzoekt daarom de microscopische
wortel- en zuurstofroute afzonderlijk; de Feddes-kwalificatie wordt daarvoor
niet uitgebreid. Een convergentievector met één extra element blijkt in de
ongewijzigde bron een nul-invariant te hebben, geen aangetoonde warmtefout.

## Open systeemgrenzen

Een volledige energiekwalificatie voor heel SWAP blijft open. Het hierboven
bewezen controlevolume omvat geen algemene gewaswarmtevoorraad, vijvervoorraad,
bodemvriesenthalpie, reactiewarmte of onbekende actieve externe donoren. Hiervoor
zijn eerst expliciete voorraden, poorten, referenties en eigenaars nodig, gevolgd
door lokale en volledige-balansproeven. Deze bijdragen als nul behandelen om
sluiting te verkrijgen is niet toegestaan. Universele particuliere water/gewas-
rollback en historische wetenschappelijke gelijkwaardigheid blijven eveneens
`NOT_QUALIFIED`.

`SWTILL=1` met `SWBOTB=9` blijft uitgesloten, ook uit negatieve controles.
