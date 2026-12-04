# G — Migratie, release en drie afzonderlijke oordelen

## 1. Architectuur/compositionaliteit: BEGRENSD AANGETOOND; NIET ALGEMEEN BEWEZEN

Ja, de twee onderzochte bestaande combinaties draaien zonder nieuwe combinatie-
specifieke fysische productiecode: tillage/hydraulica/drainage35dagen en
crop/root/numerieke warmte/water gedurende1096dagen, op O0/O2 met exacte cold
state en buitenste afwijzingscontroles. De noodzakelijke density/cachetransfer
is in de huidige correctie daadwerkelijk aanwezig.

Nee, daaruit volgt geen universeel composeerbaar moduleplatform. De private
donor gebruikt historische gedeelde globals, callvolgorde, dagsemantiek en
configuratiespecifieke state/admission-dispatch. Afzonderlijke modules kunnen
dus niet zonder interface-/shared-ownerbewijs tot willekeurige nieuwe combinaties
worden gecertificeerd. De typed kernel lost acceptatie en buitenste ownership
reëel op, maar encapsuleert niet zelfstandig alle donorprocesstate.

## 2. Voortgang migratie: DOORGAAN MET GERICHTE BIJSTURING

De lopende migratie hoeft niet te worden stilgelegd of algemeen herstart.
Voer ontbrekende oorspronkelijke functies verder in haar eigen branch in.
Stuur selectie en kwalificatie bij:

* Begin elk blok bij de werkelijk nieuwe vergelijking, state owner, cache,
  forcing/event of solverinteractie; niet bij het aantal selectorcombinaties.
* Erf ongewijzigde A en bewezen ongewijzigde B met echte dependencyhashes;
  selecteer nieuwe B en beperkte representatieve C. Bewaar negatieve resultaten.
* Houd tillage–hydraulica–drainage–pond en crop–heat–water als gezamenlijke
  interactieregimes. Pairwise alleen is daar onvoldoende.
* Laat alleen inputvorm/default/wrappervarianten zonder nieuwe dynamiek via
  source-/objectcustody en beperkte reader/native-interfacecontrole erven.
  Het zijn geen nieuwe fysische families die opnieuw hele seizoenen vragen.
* Nieuwe hyst/table/tillage-cachekoppeling, AGE/solute-aquifer-bronhistorie,
  frost/snow-eventsluiting en werkelijk nieuwe stressfeedback vereisen juist
  expliciet gezamenlijk state-/mass-/coldbewijs.
* SWTILL1/SWBOTB9 blijft buiten gebruikersscope: geen migratieachterstand.

Historische beperkingen blijven intact. Er is geen concrete guard die nu alleen
op basis van deze proeven mag verdwijnen. Voor generieke stateparts of scheduler-
correcties eerst ownercontract en integratievolgorde met lopend werk vastleggen.
Deze branch wijzigt die gedeelde productieoppervlakken niet.

## 3. Wetenschappelijke release/certificering: GEEN POSITIEF ADVIES

Geen bewijs voor volledige historische functionele dekking of volledige
wetenschappelijke equivalentie. De oorspronkelijke geldige configuratienoemer
is hiermee niet gesloten. Warmte-energie/PDE-equivalentie en ieder intern
donorrollbackpad zijn niet integraal onafhankelijk bewezen. De Hupsel-prefix-
waterafwijking bereikt2.66923e-10cm ondanks geslaagde dagelijkse1e-10guard;
een strengere cumulatieve grens is dus niet gekwalificeerd.

De bestaande vaste RC3 wordt niet veranderd. Productiesource-identiteit is
gecontroleerd; geen nieuwe algemene RC3-sciencekwalificatie wordt geclaimd.
Het onafhankelijke issue1825 blijft een afzonderlijke assurance-authority en
is niet gebruikt als zelfcertificering van deze architectuurtools.

## Reconciliatie en integratiegrens

PR_RECONCILIATION.json reconstrueert28 daadwerkelijke migratie-PR-surfaces
tussen1821 en1849;1825 is het afzonderlijke auditissue. Niet alle merges noemen
hun PR-nummer in de Git-subjectregel, daarom zijn expliciete mergeresultaten
en opgehaalde issuegegevens gebruikt. Snapshotdocs/recovery kunnen nog een
oude 'admission pending'-fase tonen; daadwerkelijke Git-merge en current CI
gaan voor. Canonical bij de eindfetch blijft33000391f7a6: geen opvolger binnen
deze onderzoekssnapshot. De actieve coefficient57- en macroSCIENCE03-branches
zijn andere, niet automatisch meegekwalificeerde oppervlakken.

De researchhulpmiddelen zijn nog niet canoniek toegelaten. Deze levering stelt
een praktisch bewijshergebruikbeleid voor; zij vervangt geen bestaande gate.
Een toekomstige gedeelde wijziging moet opnieuw op de dan actuele canonical
worden gereconcilieerd. Reproduceerbare raw evidence, failures en herstelpad
worden met deze auditbranch en het centrale capsulemanifest bewaard.
