# C — Toelatingsregels en native state

GUARD_INVENTORY.json inventariseert alle1.425 Python-raiseplaatsen in de186
app/hybrid_water-bestanden op de pin. Dit zijn niet1.425 actieve configuratie-
guards: binding-, finite-, hash-, schema- en foutpropagatiechecks tellen mee.
De onderstaande bronplaatsen zijn inhoudelijk geclassificeerd; de volledige
inventaris is geen automatische natuurkundige classificatie.

| Actuele bron en guard | Classificatie/reden | Besluit |
|---|---|---|
| experimental_project.py:318 microscopic root + frost | Historische procesbeperking | Behouden |
| experimental_project.py:320 microscopic uptake + extra compensation | Historische procesbeperking | Behouden |
| experimental_project.py:322 Gash/simple crop | Historische implementatievoorwaarde | Behouden; niet vervangen door algemene moduleclaim |
| experimental_project.py:324 detailed weather/rain + interception1/2 | Historische forcing/interceptievoorwaarde | Behouden tot oorspronkelijke vergelijking/ondersteuning aantoonbaar verandert |
| experimental_project.py:328 salinity zonder solute | Werkelijk ontbrekende fysieke leverancier | Behouden |
| experimental_project.py:330 physical oxygen zonder numerical heat | Werkelijk vereiste temperatuurtoestand/interface | Behouden; losse water-/crop-A volstaan niet |
| experimental_project.py:332 hydraulic model3 + oxygen2 | Expliciet niet geïmplementeerd | Niet als fysisch onmogelijk herlabelen; ownercontract nodig |
| active_tillage43.py:describe domein SWTILL/SWSOLU/SWHYST/SWSNOW/SWFROST/SWSOPHY | Begrensde state/cache/numerieke interactie | Behouden; table/hysteresis vraagt eigen invalidatie/parametercontract |
| active_tillage43.py:describe KSATEXM en analytical model1 | Oorspronkelijke tillage-inputbeperking plus begrensde constitutieve correctie | Geen generieke cacheclaim als vrijstelling voor andere hydraulische families |
| active_tillage43.py:describe SWBOTB9 | Expliciete gebruikersscope | Altijd behouden in deze opdracht; niet uitgevoerd |
| active_tillage43.py:original_output vereist | Native-state/implementatiegrens | Kandidaat voor componentcontract, pas overbodig na volledige stateoverdracht |
| experimental_project.py:393 implicit conductivity vereist original-output | Native-trial/implementatiegrens | Zelfde toekomstige componentinterface; huidige guard behouden |
| experimental_project.py:417–428 wetting/irrigation/frost time policy | Niet-gekwalificeerde numerieke/eventinteractie | Geen vrijheid uit alleen fysisch geldige combinatie afleiden |
| daily_host.py:build numerieke tillage/RIA-polish require_project | Geldig onder een specifiek gekwalificeerd trial/massacontract | Niet verruimen; fysica en solverbeleid in evidence apart binden |
| daily_coupling.py:validate_bundle source/object/input comparisons | Provenance/trustgrens | Behouden; generiek dependencybewijs kan herhaalde campagne vervangen, niet checks overslaan |
| daily_host.py:verify_checkpoint/active_tillage.validate_candidate | Schema/input/content en fysieke stateconsistentie | Behouden; opzettelijke corruptie in eigen proeven geweigerd |

## Welke guards kunnen door algemene interfaces verdwijnen?

Concrete kandidaten zijn de eisen aan uitvoerbestandsvorm als drager van
wetenschappelijke state (original_output), hardcoded dispatch tussen uitvoer-
kalender/native combinaties, en dubbele bronreceptvergelijking voor ongewijzigde
procesdelen. Voorwaarden: zelfstandig versioneerbare process-stateparts,
één owner per deel, identieke oude readers blijven bestaan, exacte actieve
state en eventhistory, onafhankelijke mutatie-/rollback-/coldtests en expliciete
owneradmission. Er is **geen** guard gevonden die nu zonder aanvullend bewijs
veilig kan worden verwijderd. De gesloten historical original_tillage_checkpoint
route mag niet worden verward met de actuele active_tillage43/48/53/54-route.

## Native-architectuur

CODEC_INVENTORY.json vindt150 verschillende literal schema/native-achtige tags
in Python. Dat is geen telling van150 fysieke toestandstypen, noch van150
bereikbare publieke routes. Onderliggende verschillen hebben vier oorzaken:

* **Werkelijk andere state:** water versus CML/CMSY versus AGE; snow/hysteresis/
  aquifer; vóór/na tillage-event verschillend gedefinieerd privégeheugen.
* **Procesmodus:** implicit hydraulic state, active thermal caches, crop/WOFOST
  historie; die mogen niet in één ongetypeerde blob verdwijnen.
* **Historische input/uitvoer:** daily/hourly weather, inline/named boundary,
  outputkalender en gepubliceerde oorspronkelijke END-state.
* **Versie/verpakking:** tillage S5TLP043/048, weather53/54 en CDE/correction-
  namespaces. Een nieuwe magic bewijst op zichzelf geen nieuwe fysica.

De actuele tillage48-carrier bevat wel echte compositie: outer S5TLP048,
S5TC4301-envelope, S5TSJ048 gekoppelde hydraulische state en geneste private
before-/post-eventstate met eigen binding/CRC/length. Dit is beter dan losse
globale dumps, maar de globale schema-dispatch en combinatieguard blijven.
Backward compatibility vereist behoud van oude reader/schema-identiteit;
nooit een oud checkpoint een nieuwe source/binding geven.

Een algemene registry voor onafhankelijke parts is een mogelijke vervolgcorrectie,
geen in deze audit gekwalificeerde productieverbetering. De actuele overlap met
coefficient57/AGE-native werk en macro SCIENCE03 maakt een parallelle herschrijving
van gedeelde readers bovendien onjuist. Alleen geïsoleerde onderzoekstools zijn
hier gewijzigd; geen schema of admission-guard.
