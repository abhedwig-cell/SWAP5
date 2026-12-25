# SCALE E1 · controle van de Reference-provider

Op 26 december 2026 lokaal uitgevoerd met GNU Fortran 14.2.0 op Debian 13, x86-64. De twee vroegere bronberekeningen zijn vergeleken met de daadwerkelijk gecompileerde Reference-provider voor B01 en B03. Drukhoogten zijn opgegeven in cm, θ in m³/m³ en K in cm/d. `KSATEXM` was uitgeschakeld. De provider is aangeroepen via zijn eigen initialiseerder, binding en `evaluate`.

## Bron- en uitvoeridentiteit

De twee productieblobs zijn teruggehaald op commit `a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5` en lokaal gecontroleerd met `git hash-object`.

| Bron | Git-blob-ID |
|---|---|
| `src/solver/mod_soil_water_solver_contract.f90` | `45962ec08275ea362e5ae699172c6907b0e6cf76` |
| `src/solver/mod_b110_default_mvg_provider.f90` | `38143d9e85556dcc3e3b8e00e0992bd658004759` |
| `SCALE_E1_PROVIDER_CHECK.f90` | SHA-256 `6f72a3399d94b723e234a5bceb12fef4d9bcae5c9185477ca23451d96ad8f294` |
| Uitvoer in beide builds | SHA-256 `c050475bbf01a3ec23c959b397fa7091f5676d9118109197430def60ad003960` |

Compileer in twee aparte mappen met respectievelijk `-O0` en `-O2`. Geef de twee gekopieerde productiebronnen aan de compiler in de volgorde uit de tabel, gevolgd door [de driver](SCALE_E1_PROVIDER_CHECK.f90). Gebruik verder `-ffree-line-length-none -fcheck=all` en vergelijk de stdout-bestanden. De driver toetst eindigheid en gebruikt absolute controledrempels van 1e-13 voor θ en 1e-12 cm/d voor K. Deze drempels horen uitsluitend bij de puntcontrole.

## Uitvoer

In beide builds is het maximale absolute verschil met de vooraf berekende punten nul op de weergegeven precisie. De stdout-bestanden waren byte-identiek. De waarden bevestigen de omkering in de rangorde van K tussen −75 en −25 cm. Het bewijs geldt voor tien onverzadigde punten per materiaal, op deze host en met de beschreven provideropties. Een kolomtraject, de koppeling met DATE5/HBOT5 en de waterbalans van E1 vereisen afzonderlijke controles.

```text
MAX 1   0.0000000000000000E+00   0.0000000000000000E+00
1  -3.0000000000000000E+02   1.2137594595562044E-01   2.0520079707799961E-03
1  -1.5000000000000000E+02   1.8282991502386245E-01   3.2090174212689955E-02
1  -1.0000000000000000E+02   2.2929563172665593E-01   1.4278414960301081E-01
1  -7.5000000000000000E+01   2.6512656046920158E-01   3.7618227381029096E-01
1  -7.4000000000000000E+01   2.6681579686584989E-01   3.9266874357156062E-01
1  -7.3750000000000000E+01   2.6724160776262107E-01   3.9692396640773958E-01
1  -5.0000000000000000E+01   3.1476014724130597E-01   1.2341919199960665E+00
1  -2.5000000000000000E+01   3.7941869815855711E-01   5.2965176741546784E+00
1  -1.0000000000000000E+01   4.1592139557019475E-01   1.4211734214498799E+01
1  -1.0000000000000000E+00   4.2727044246861645E-01   2.7585757281003737E+01
MAX 2   0.0000000000000000E+00   0.0000000000000000E+00
2  -3.0000000000000000E+02   2.1142947893964029E-01   1.8232581449573688E-02
2  -1.5000000000000000E+02   2.7746231241278396E-01   1.2310957613257896E-01
2  -1.0000000000000000E+02   3.1789699176897479E-01   3.3380574137134644E-01
2  -7.5000000000000000E+01   3.4486422046375015E-01   6.2757879168619690E-01
2  -7.4000000000000000E+01   3.4605861658539777E-01   6.4521086197997779E-01
2  -7.3750000000000000E+01   3.4635867859551506E-01   6.4971717116616090E-01
2  -5.0000000000000000E+01   3.7753876418514032E-01   1.3469257874578531E+00
2  -2.5000000000000000E+01   4.1459691803039300E-01   3.5152326458368730E+00
2  -1.0000000000000000E+01   4.3493124844624381E-01   7.3967866580350545E+00
2  -1.0000000000000000E+00   4.4253518735298158E-01   1.4775885987416457E+01
```
