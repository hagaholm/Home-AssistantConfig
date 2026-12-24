# Krav och test

Kravspecifikationer och testbeskrivningar per delsystem.

| Dokument | Innehåll |
|---|---|
| FRS | Vad delsystemet ska göra (funktionella krav) |
| SRS | Hur konfigurationen uppfyller kraven, och kända avvikelser |
| TEST_L0 | Statisk och logisk verifiering, påverkar inte anläggningen |
| TEST_L1 | Funktionell verifiering i drift mot riktiga enheter |

| Delsystem | FRS | SRS | L0 | L1 | Senast uppdaterad |
|---|---|---|---|---|---|
| Klimat och ventilation | [FRS](klimat_ventilation/FRS.md) | [SRS](klimat_ventilation/SRS.md) | [L0](klimat_ventilation/TEST_L0.md) | [L1](klimat_ventilation/TEST_L1.md) | 2026-12-05 |
| Belysning | [FRS](belysning/FRS.md) | [SRS](belysning/SRS.md) | [L0](belysning/TEST_L0.md) | [L1](belysning/TEST_L1.md) | 2026-12-24 |
| Frigate och kameror | [FRS](frigate_kameror/FRS.md) | [SRS](frigate_kameror/SRS.md) | [L0](frigate_kameror/TEST_L0.md) | [L1](frigate_kameror/TEST_L1.md) | 2026-11-30 |
| Närvaro och hemstatus | [FRS](narvaro/FRS.md) | [SRS](narvaro/SRS.md) | [L0](narvaro/TEST_L0.md) | [L1](narvaro/TEST_L1.md) | 2026-12-24 |
| System och diagnostik | [FRS](system_diagnostik/FRS.md) | [SRS](system_diagnostik/SRS.md) | [L0](system_diagnostik/TEST_L0.md) | [L1](system_diagnostik/TEST_L1.md) | 2026-11-30 |
| Media, integrationer och notiser | [FRS](media_integrationer/FRS.md) | [SRS](media_integrationer/SRS.md) | [L0](media_integrationer/TEST_L0.md) | [L1](media_integrationer/TEST_L1.md) | 2026-11-30 |

Hela `packages/` täcks nu av något delsystem. Systemdokumentet beskriver hur allt laddas.

## Viktigaste avvikelserna

| Prioritet | ID | Kort |
|---|---|---|
| 1 | [AVV-N-01](narvaro/SRS.md#7-kända-avvikelser) | TV, stereo och subbas stängs av 15 s efter varje hemkomst och varje rörelse i köket |
| 1 | [AVV-L-01](belysning/SRS.md#11-kända-avvikelser) | Ljuslägena Dag, Förmiddag och Kväll sätter hemstatus till Hemma |
| 1 | [AVV-N-02](narvaro/SRS.md#7-kända-avvikelser) | Tillfällig närvaro via ansikte fungerar bara till första lyckade hemkomst |
| 2 | [AVV-N-03](narvaro/SRS.md#7-kända-avvikelser) | Borta sätts av två grupper med olika medlemmar |
| 2 | [AVV-L-03](belysning/SRS.md#11-kända-avvikelser) | Utegivare som saknar värde räknas som mörker |
| 2 | [AVV-M-01](media_integrationer/SRS.md#6-kända-avvikelser) | Zwift slår på garagets avfuktare och styr förrådet vid sidan av blueprinten |
| 2 | [AVV-L-02](belysning/SRS.md#11-kända-avvikelser) | Köket släcks efter 30 s i stället för 1 min |
| 2 | [AVV-L-14](belysning/SRS.md#11-kända-avvikelser) | Inneljusets scenskript samt badrum och hall skickar fortfarande direkt till DIRIGERA, utan omförsök |
| 3 | [AVV-S-02](system_diagnostik/SRS.md#10-kända-avvikelser) | Uppdateringsnotisen använder en entitet som inte finns längre |
| 3 | [AVV-K-01](frigate_kameror/SRS.md#9-kända-avvikelser) | Kameradiagnostikens regeltexter stämmer inte med automationerna |

## Arbetssätt

1. Ändra kraven i FRS när beteendet ska ändras, och beskriv lösningen i SRS.
2. Kör L0 innan ändringen tas i drift.
3. Kör L1 i drift för de krav som berörs.
4. Fyll i testprotokollet i respektive TEST-dokument.
5. Kända avvikelser (AVV) står i SRS tills de är åtgärdade eller godkända.
