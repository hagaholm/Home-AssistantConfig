# L1-test – Media, integrationer och notiser

**Funktionell verifiering i drift.**

| | |
|---|---|
| Version | 0.1 (utkast) |
| Datum | 2026-11-30 |
| Verifierar | [SRS.md](SRS.md) och [FRS.md](FRS.md) |

## Testfall

| Test | Krav | Steg | Förväntat |
|---|---|---|---|
| L1-M-01 | SRS-M-ME-02 · FRS-M-ME-02 | Allt avstängt. Starta TV med Harmony-fjärren | Stereobank och TV slås på; efter 10 s startas Watch TV igen; subbas på |
| L1-M-02 | FRS-M-ME-02 | Allt avstängt. Starta radio | Som ovan efter 5 s, och WiiM spelar P3 |
| L1-M-03 | SRS-M-ME-03 · FRS-M-ME-03 | Höj volymen över 60 %, sänk under | Subbas på, sedan av |
| L1-M-04 | FRS-M-ME-03 | Stäng av med Harmony | Subbas av |
| L1-M-05 | SRS-M-ME-04 · FRS-M-ME-04 | Före 09:00, med receiverns volym över 45 %: starta en aktivitet | Volym 45 % |
| L1-M-06 | SRS-M-ME-05 · FRS-M-ME-05 | TV-bänken avstängd. Rör dig vid TV-bänken | Stereobank och TV på (även nattetid, AVV-M-02) |
| L1-M-07 | SRS-M-ME-01 | Kör varje `script.harmony_*` | Rätt aktivitet; `harmony_off` stänger av |
| L1-M-08 | SRS 3 · FRS-M-RK-01, RK-02 | Hemma. Ring på i hallen | Vitrinskåpet blinkar; notis "Ringklocka hall, dag" med bild |
| L1-M-09 | FRS-M-RK-01 | Sover. Ring på i tvättstugan | Notis "..., natt" med bild från kamera 10 |
| L1-M-10 | FRS-M-RK-03 | Alla lämnar huset; kom hem | `switch.ringklocka` av, sedan på |
| L1-M-11 | SRS 4 · FRS-M-OB-01 | Utvecklarverktyg: sätt `sensor.io_series_6_7_583e_battery` från 15 till 11 | Takspottarna blinkar två gånger och har samma läge som före |
| L1-M-12 | FRS-M-VO-01 | Slå på "Bilen startar". Starta bilen | Notis; automationen av efteråt |
| L1-M-13 | SRS-M-ZW-01 · FRS-M-ZW-01 | Starta Zwift i förrådet | Förrådets element av; status `AV - Pausad`. Garagets avfuktare slås på (AVV-M-01) |
| L1-M-14 | SRS-M-FL-01 · FRS-M-FL-01 | Följ automationen "Skicka utetemp till Flacksta" i spårningen när `sensor.ute` ändras | Ett anrop, `last_sent` uppdateras; inget nytt anrop inom 60 s |
| L1-M-15 | FRS-M-MQ-01 | Stäng av Raspberry Pi Lux en stund | `sensor.ljusstyrka_measured` slutar uppdateras (L0-M-04 FEL); `sensor.ljusstyrka` blir otillgänglig. Se belysning AVV-L-03 |
| L1-M-16 | FRS-M-GO-01 | Säg godnatt till röstassistenten | Godnatt körs (närvaro L1-N-08) |

## Efter testet

- [ ] Volym och subbas som före testet.
- [ ] "Bilen startar/stannar" i önskat läge.
- [ ] Oral-B-sensorn har rapporterat ett riktigt värde.

## Testprotokoll

| Test | Utfall | Kommentar |
|---|---|---|
| L1-M-01 – 16 | | |

Branch/commit: ______ Datum: ______ Utförd av: ______
