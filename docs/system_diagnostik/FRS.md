# FRS – System och diagnostik

| | |
|---|---|
| Version | 0.1 (utkast) |
| Datum | 2026-11-30 |
| Relaterade dokument | [SRS.md](SRS.md) · [TEST_L0.md](TEST_L0.md) · [TEST_L1.md](TEST_L1.md) |

## 1. Omfattning

**Ingår:** samlad systemhälsa, givarnas färskhet, larm för uteblivna avläsningar, nätverks- och enhetsstatus, offline-larm för Raspberry Pi, avvikelser i automationernas på/av-läge, versioner och uppdateringar, start- och stoppnotiser, notis om ny enhet, CPU-temperaturer, UI-generering, övervakningsbrytare och diagnostikdashboarden (`ui-debug.yaml`). Hur konfigurationen laddas (`configuration.yaml`, `packages.yaml`, dashboards).

**Ingår inte:** delsystemens egna diagnossensorer (beskrivs i respektive delsystem), men de vägs in i systemhälsan.

## 2. Funktionella krav

| ID | Krav | Prio |
|---|---|---|
| FRS-S-HA-01 | En samlad systemhälsa ska visa OK, Varning eller "Uppdatering tillgänglig", med en lista över aktiva problem från klimat, ventilation, belysning, nätverk, givare och automationer. | M |
| FRS-S-GI-01 | Givare som saknar värde eller inte har rapporterat på 60 minuter ska listas. Läckagesensorn under diskmaskinen ska kontrolleras. | M |
| FRS-S-GI-02 | En givare som inte har uppdaterats på 2 timmar ska ge ett larm som ägaren märker. Larmet ska försvinna när givaren rapporterar igen. | M |
| FRS-S-GI-03 | Varje övervakad givare, lampa och enhet ska kunna tas bort från övervakningen med en brytare. | B |
| FRS-S-NA-01 | Kamerorna ska räknas som kritiska och NAS, Harmony och Raspberry Pi-enheterna som sekundära. Nätverkshälsan ska bli Fel när en kritisk enhet är offline och Varning när en sekundär är det. | M |
| FRS-S-NA-02 | När en Raspberry Pi går offline ska ägaren få en notis. | B |
| FRS-S-NA-03 | Online/offline ska visas för nätverksenheter, telefoner och datorer. | K |
| FRS-S-AU-01 | Automationer som är av fast de ska vara på, eller på fast de ska vara av, ska listas. Övervakningen ska kunna stängas av. | B |
| FRS-S-VE-01 | Installerad och senaste version av Home Assistant ska visas, och ägaren ska få veta när en uppdatering finns. | B |
| FRS-S-VE-02 | Ägaren ska få en notis när Home Assistant startar och stoppar, och när en ny enhet dyker upp i nätverket. | K |
| FRS-S-TE-01 | Värdens CPU-temperaturer ska visas. | K |
| FRS-S-UI-01 | Dashboards ska kunna genereras om utifrån entitetsregistret med ett skript. | K |
| FRS-S-UI-02 | Diagnostikdashboarden ska ha en flik per område (översikt, nätverk, givare, belysning, klimat, ventilation, säkerhet, närvaro, larm, integrationer). | B |
| FRS-S-TL-01 | En sammanfattning ska visa om någon temperatur ligger utanför sitt larmintervall, med samma gränser som larmen. | B |
| FRS-S-KO-01 | All YAML-konfiguration ska laddas från `configuration.yaml`; paket listas i `packages.yaml`. Dashboards som inte är registrerade ska inte finnas kvar som om de vore aktiva. | B |

## 3. Kvalitetskrav

| ID | Krav |
|---|---|
| FRS-S-KV-01 | Diagnostiken får bara läsa, aldrig styra. |
| FRS-S-KV-02 | Diagnostikens regeltexter och gränser ska stämma med automationerna de beskriver. |
| FRS-S-KV-03 | Inga hemligheter i konfigurationen; de ska ligga i `secrets.yaml`. |

## 4. Öppna frågor

| ID | Fråga |
|---|---|
| FS-01 | Avgjord 2026-12-05: ja, larmen för uteblivna avläsningar skickar notis. |
| FS-02 | Ska Raspberry Pi-larmet också meddela när enheten är online igen? |
| FS-03 | Ska de äldre dashboardfilerna `ui-automation.yaml` och `ui-ventilation.yaml` tas bort eller registreras? |
