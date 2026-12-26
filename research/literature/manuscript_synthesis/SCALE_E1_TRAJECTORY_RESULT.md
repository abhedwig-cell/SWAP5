# SCALE E1 · eerste kolomproef met voorgeschreven onderrand

> De volgende [vergelijking met één effectieve kolom](SCALE_E1_EFFECTIVE_RESULT.md) liet zien dat de oorspronkelijke steunfixture bij constante opgelegde drukhoogte toch uitstroom gaf. Gebruik de uitkomsten hieronder als historische technische controle. De gecorrigeerde vergelijking gebruikt consistente knooppuntafstanden en bevat nulproeven.

De LOW05-A-controle en de technische SCALE-proef slaagden lokaal met GNU Fortran 14.2.0 op Debian 13, x86-64, op O0 en O2. De 137 afhankelijkheden uit het gepubliceerde LOW05-A-resultaat zijn gereconstrueerd en aan hun SHA-256-waarden getoetst. De twee uitgevoerde drivers compileerden een deelverzameling uit die bronbasis. De gebruikte [bronrevisie](https://github.com/abhedwig-cell/SWAP5/commit/85fca2c965b38d15bb3a2157d07fef00146e9aca) is de eerder gekwalificeerde LOW05-A-versie. Op de canonieke onderzoeksbasis weken 48 van de 137 bestanden af. Deze lokale uitkomst geldt voor de gereconstrueerde versie.

## Opzet en uitkomst

Vier compartimenten van samen 3 cm volgen de geometrie van de bestaande LOW05-A-test. De beginprofielen zijn hydrostatisch opgezet met een onderranddrukhoogte van −75 cm. Tijdens de aanvraag van 0,5 dag gebruikt de applicatie −74 cm aan de onderrand volgens de bestaande DATE5/HBOT5-implementatie. Voor alle armen is de opgelegde bovenrandflux nul. Wortelopname en actieve drainage zijn uitgeschakeld. B01 en B03 gebruiken de eerder vastgelegde constitutieve waarden met KSATEXM uitgeschakeld.

| Kolom | Geaccepteerde deelstappen | Netto opname via onderrand (cm) | Toename waterberging (cm) | Massaresidu (cm) |
|---|---:|---:|---:|---:|
| B01 | 42 | 0,0041503792 | 0,0041503792 | 0 |
| B03 | 42 | 0,0029552956 | 0,0029552956 | 0 |
| B01 herhaald na B03 | 42 | 0,0041503792 | 0,0041503792 | 0 |
| 50/50 oppervlaktegemiddelde | | 0,0035528374 | 0,0035528374 | 0 |

De onderrandopname is afgeleid uit de volledige waterboekhouding, omdat alle overige externe waterfluxen uitgeschakeld zijn. De neutrale nulfluxboekhouding, de netto-uitwisseling en de bergingsverandering sluiten binnen de bestaande grens van 1e-12 cm. De B01-herhaling levert dezelfde waarden tot op bitniveau. Ook de rekenkundige weging van twee identieke B01-uitkomsten is exact. De gepubliceerde markers en numerieke regels zijn gelijk op O0 en O2. De onaangepaste voortgangscontrole reproduceerde 43 geaccepteerde deelstappen en 348 retries.

De volgorde van de trajectuitkomsten verschilt van de rangorde van K bij −75 cm. Eén lokale K-waarde volstaat dus niet om in deze proef de geïntegreerde opname te voorspellen. De bijdrage van de afzonderlijke constitutieve eigenschappen is hier niet geïsoleerd. De proef bevat één opgelegd venster, zonder onverstoorde tijdscontrole of roosterverfijning. De 50/50-uitkomst is een weging van twee afzonderlijke trajecten. Voor E1 ontbreekt nog de onafhankelijke toets met een effectieve kolom.

## Reproductie

Neem de bronrevisie hierboven en werk in een tijdelijke checkout. Kopieer in `tests/fmig431` de [LOW05-A-driver](https://github.com/abhedwig-cell/SWAP5/blob/85fca2c965b38d15bb3a2157d07fef00146e9aca/tests/fmig431/test_low05a_progress.f90) naar `scale_e1_trajectory.f90` en de [LOW05-A-runner](https://github.com/abhedwig-cell/SWAP5/blob/85fca2c965b38d15bb3a2157d07fef00146e9aca/tests/fmig431/run_low05a_qualification.py) naar `run_scale_e1_research.py`. Pas [de proefpatch](SCALE_E1_TRAJECTORY.patch) vanuit die map toe met `patch -p1`. De patch wijzigt de kopieën. Start vanuit de repositoryhoofdmap:

```bash
LOW05A_TESTED_SHA=85fca2c965b38d15bb3a2157d07fef00146e9aca LOW05A_RESULT=scale_research_result.json \
  python tests/fmig431/run_scale_e1_research.py
```

Stel waar nodig `FC` in op het lokale gfortran-programma. De runner behoudt de oorspronkelijke broncontrole en voert alleen de ongewijzigde LOW05-A-voortgangscontrole en de toegevoegde SCALE-proef uit. De linker meldde een uitvoerbare stack voor de bestaande serialized Reference-module. Gfortran meldde tijdelijke arrays in de bestaande bootstrap. Beide waarschuwingen traden op zonder testuitval. Zie de [machineleesbare uitvoer](SCALE_E1_TRAJECTORY_RESULT.json) voor de exacte bronhashes, markers en waarden.

Patch-SHA-256: `ba79bd05e0a592712928859184e57b89fa0f27aecbf222d7b37ce69ecd795f87`.
