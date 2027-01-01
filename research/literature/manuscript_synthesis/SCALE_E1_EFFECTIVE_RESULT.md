# SCALE E1 · effectieve kolom bij twee opgelegde drukhoogten

De eerste vergelijking gebruikt de gereconstrueerde LOW05-A-revisie `85fca2c965b38d15bb3a2157d07fef00146e9aca`. Op hetzelfde viercellenrooster en met nulflux aan de bovenrand zijn B01, B03 en één effectieve kolom afzonderlijk gesimuleerd. Elk venster duurt een halve dag. Per beginstand zijn een nulproef en een stijging van de opgelegde onderranddrukhoogte met 1 cm uitgevoerd.

## Effectieve materiaalcurve

De effectieve kolom krijgt het 50/50-gemiddelde van θr, θs en KSATFIT. α, λ en n zijn binnen vooraf gekozen grenzen gefit aan het 50/50-gemiddelde van de vochtgehalten en de doorlatendheden bij zeven drukhoogten van −90 tot −60 cm. De fit weegt verschillen in vochtgehalte in eenheden van 0,01 en logverhoudingen van K in eenheden van 0,1. De respectieve maximale fitafwijkingen zijn 0,000243 m³/m³ en 0,294%. Er zijn geen trajectuitkomsten gebruikt voor de fit. Het venster vanaf −25 cm ligt buiten dit fitbereik. [Fitscript](SCALE_E1_EFFECTIVE_FIT.py)

## Geometriecontrole en resultaten

Met de oorspronkelijke steunfixture gaf de nulproef netto-uitstroom. De interne afstanden in die fixture waren allemaal 1 cm, terwijl de afstanden uit de opgegeven knooppunthoogten 0,50, 0,75 en 1,00 cm bedragen. Een eerste poging om alleen de invoer te corrigeren werd geweigerd. De getypeerde binding vereist dat de invoer overeenkomt met de afstanden uit het steunrooster. In de uitgevoerde correctie gelden de fysiek consistente afstanden in beide. Deze aanpassing betreft uitsluitend de tijdelijke testfixture. De proef uit het [eerdere trajectverslag](https://github.com/abhedwig-cell/SWAP5/blob/0cccb07a518a94f54437bd5ec96c23be06156b8d/research/literature/manuscript_synthesis/SCALE_E1_TRAJECTORY_RESULT.md) gebruikte de oorspronkelijke afstanden.

| Ondergrens in 0,5 dag | Expliciet B01/B03 50/50 (mm) | Effectieve kolom (mm) | Effectief minus expliciet (mm) | Relatief |
|---|---:|---:|---:|---:|
| −75 → −75 cm | 0 | 0 | 0 | |
| −75 → −74 cm | 0,042546 | 0,042185 | −0,000361 | −0,85% |
| −25 → −25 cm | 0 | 0 | 0 | |
| −25 → −24 cm | 0,062883 | 0,062373 | −0,000510 | −0,81% |

Positief is netto opname via de onderrand. Het massaresidu was nul in alle twaalf kolomberekeningen. De numerieke regels en markers kwamen exact overeen tussen O0 en O2. De tijdstapinstellingen zijn overgenomen uit de bestaande LOW05-A-proef. Een eerste uitvoering van de aangepaste runner meldde pas na beide geslaagde builds een ontbrekende voortgangsteller uit de buiten deze variant gelaten LOW05-A-controle. De tellervergelijking is in de uiteindelijke runner alleen van toepassing als die tellers aanwezig zijn.

De effectieve kolom volgt de geïntegreerde opname dicht in deze twee vensters. Bij −25 cm begon de effectieve kolom met een circa 0,037 mm lagere totale waterberging dan het 50/50-profiel. Dat is een afzonderlijke afwijking die in het verschil in opname over een halve dag weinig zichtbaar is. De proef bevat één rooster, één fit en twee korte drukstappen. Zonder verfijning is de bijdrage van de tijd- en ruimtefout aan het verschil in opname onbekend. ET, omkering van fluxrichting en tweezijdige grondwaterterugkoppeling vallen buiten deze proef.

## Reproductie

Volg het eerdere trajectverslag tot de twee onderzoekskopieën in `tests/fmig431` zijn aangemaakt. Kopieer daarvan `scale_e1_trajectory.f90` naar `scale_e1_effective_geometry.f90` en `run_scale_e1_research.py` naar `run_scale_e1_effective_geometry.py`. Pas vanuit de tijdelijke repositoryhoofdmap de [proefpatch](SCALE_E1_EFFECTIVE.patch) toe met `patch -p1`. De patch bevat de bevroren fitwaarden en de gewijzigde afstanden in de tijdelijke FSI04-steunfixture. Draai `python tests/fmig431/run_scale_e1_effective_geometry.py` met dezelfde compiler- en omgevingsopties als de eerdere trajectproef. [Uitvoer en bronhashes](SCALE_E1_EFFECTIVE_RESULT.json)

De [verfijningsproef](SCALE_E1_REFINEMENT_RESULT.md) reproduceerde deze opnames bij de oorspronkelijke instellingen. Strengere tijdscriteria en fijnere roosters leverden geen aanvullende vergelijking op waarin alle drie kolommen voltooiden.
