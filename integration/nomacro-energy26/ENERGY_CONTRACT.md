# Energy26 — expliciete vloeibare export uit de staande gewasvoorraad

Status: lokale kwalificatie in uitvoering; nog geen canonical admission. Functionele
werking, begrensde wetenschappelijke kwalificatie en algemene historische
gelijkwaardigheid blijven afzonderlijke oordelen. Het laatste oordeel blijft
NOT_QUALIFIED. SWTILL=1 met SWBOTB=9 is uitgesloten, ook als modelcontrole.

## Controlevolume en grootheden

Het volume omvat de vaste bodem, vloeibaar bodemwater, droge porielucht, de
massaloze huid/bladkoppeling en de vloeibare onderscheppingsvoorraad van het
staande gewas. Referentietemperatuur is 0 °C. Voelbare energie is in J/cm²,
watervoorraad in cm, temperatuur in °C. De gebruikte binaire real64-constanten
worden onafhankelijk gelezen: watercapaciteit 4.18, luchtcapaciteit 0.001212.
Bodemenergie is de som van laagdikte maal volumetrische capaciteit maal
temperatuur. Gewaswaterenergie is 4.18*S*T. De bladkoppeling bezit geen
verzonnen warmtecapaciteit van droog gewasweefsel.

Per geaccepteerde stap worden bodemcel-, kolom-, huid-, wortel-, blad- en totale
balans onafhankelijk met 100 decimale cijfers herberekend. Bekende termen zijn
werkelijk geobserveerde bruto vloeistof- en gastransporten met hun donorwarmte,
ondergrensgeleiding/convectie, atmosferische straling en voelbare warmte, netto
regenwarmte, verdamping/transpiratie en afstroming. Interne geleiding en
worteltransport moeten bij de totale balans wegvallen; interne termen worden
niet nogmaals als externe warmte geboekt. De uitgaande dampenergie volgt de
bestaande expliciete dampenthalpie 2501 + 1.819*T. Een waterboekhoudlabel
`IINTC` bepaalt op zichzelf geen thermische fase.

## Capaciteitsverlies en oogst

De zevende verplichte forcingregel LIQUID_EXPORT kiest uitdrukkelijk vloeibare
export uit dit controlevolume. Bij werkelijk waargenomen verlies L en de laatst
geaccepteerde watertemperatuur T0 geldt Qexport=4.18*L*T0. Deze term wordt uit
bronverlies en temperatuur berekend, nooit uit een sluitresidu. De afzonderlijke
gebeurtenisbalans is 4.18*(S1-S0)*T0 + Qexport. T verandert niet door deze
homogene vloeibare export. Dit is geen latent verlies en geen model voor
depositie in bodem/strooisel, warmte van gewasweefsel, sneeuw of chemie.

De oorspronkelijke routines blijven eigenaar van het water. Capaciteitsdaling
wordt pas thermisch bevestigd na de echte integral(4). Oogst registreert verlies
voordat de oorspronkelijke reset_crop de voorraad daadwerkelijk wist. Daarom
blijft de warmtegebeurtenis pending tot deze reset is waargenomen. Gecombineerd
bladverlies en oogst telt het water eenmaal. Tussentijdse warmteproeven en native
opslag worden geweigerd. Nulverlies is een volledige no-op. Onbekende fase,
verouderde proef, onverwachte voorraadwijziging en ontbrekend verliesbewijs
worden geweigerd; parameters of warmte worden niet aangevuld om te sluiten.

De periodebalans gebruikt onafhankelijke begin/eindvoorraden en de som van alle
werkelijke externe termen, inclusief de afzonderlijk waargenomen exporten.
Bodem-/gewasvoorraden moeten exact aansluiten tussen stappen en gebeurtenissen;
materiaalcoëfficiënten en geometrie blijven in deze proeven constant. De vaste
stap- en periodegrens is 1e-9 J/cm²; er wordt niet achteraf verruimd.

## Native identiteit en herstel

Het fysieke E24-formaat S5FW2401 blijft letterlijk: onderscheppingsvoorraad op
byte28, geaccepteerde watertemperatuur in de laatste8 bytes. Formaatgelijkheid
is geen modelgelijkheid. De volledige binding bevat apart model26, fase,
forcinghash, actuele inputs en werkelijke buildhash. E24/E26 mengen wordt
geweigerd. Een geslaagde read bindt de werkelijk gedecodeerde voorraad direct,
vóór gewas/capaciteitsreconstructie; een write valideert eigendom vóór openen.

De nieuwe pending/geaccepteerde warmte-eigenaar heeft een canonieke semantische
snapshot van204 bytes. Dat is geen claim over iedere private B1- of gewasbyte.
Het gesloten E25-bewijs blijft behouden: acht private B1-werkvectoren veranderen
na een geweigerde proef; strikte byteherstelling daarvan is FALSE. Hun bewezen
write-before-use en de daadwerkelijke schone/herhaalde/vergiftigde controles
onderbouwen begrensde numerieke retry-onafhankelijkheid. Het oorspronkelijke
B1-object blijft ongewijzigd. Een numerieke B1-correctie wordt alleen ingevoerd
als een onafhankelijke energiebalans of een echte afhankelijkheidsproef een
fout aantoont. Algemene private gewas-/waterrollback blijft ongekwalificeerd.

## Behoud en grenzen

E24-bodem/huid/bladfysica en oorspronkelijke compilerobjecten worden letterlijk
hergebruikt; oude wetenschappelijke owners blijven aan hun eigen echte bron
gebonden. Nieuwe wrappers en lezers hebben eigen bronidentiteiten. De nieuwe
vierdaagse kalender/LAI/meteorologie is een expliciet vervaardigde controle,
geen gemeten veldreeks of nieuwe historische kalibratie. Kale bodem na oogst
mag naar een later kalendergewas wijzen; alle nulvoorraad-, nulwortel- en
onafhankelijke kale-bodembalansen blijven verplicht. De inactieve SW_INTER-labels
hot3/cold0 worden als verschillend bewaard; fysieke suffixen en volledige
result.end/macro.bin-bestanden moeten per host/variant exact overeenkomen.

Eén lokale host/variant is geen Windows/Ubuntu O0/O2-kwalificatie. Canonical
promotie vereist nieuwe native bron-/artefactbewaring, onafhankelijke lezers,
samengesteld actueel admissioncontract en echte canonical postimagecontrole.
