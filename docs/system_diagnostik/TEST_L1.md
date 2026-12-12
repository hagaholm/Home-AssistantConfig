# L1-test – System och diagnostik

**Funktionell verifiering i drift.**

| | |
|---|---|
| Version | 0.1 (utkast) |
| Datum | 2026-11-30 |
| Verifierar | [SRS.md](SRS.md) och [FRS.md](FRS.md) |

## Testfall

| Test | Krav | Steg | Förväntat |
|---|---|---|---|
| L1-S-01 | SRS-S-GI-01 · FRS-S-GI-01 | Ta ur batteriet ur en övervakad givare (t.ex. friggebod) i drygt 60 min | Givaren står i `stale_sensors`; `diagnostics_sensors_health` och systemhälsan = Varning. Sätt tillbaka: försvinner inom 5 min |
| L1-S-02 | FRS-S-GI-03 | Slå av `input_boolean.monitor_sensor_friggebod_temperatur` under L1-S-01 | Givaren flyttas till `muted_sensors`; hälsan OK |
| L1-S-03 | SRS-S-GI-02 · FRS-S-GI-02 | Fortsätt L1-S-01 till över 2 h | `input_boolean.friggebod_reading_missing_alarm` på. Notis skickas. När givaren är tillbaka: flaggan av inom 5 min och en ny notis |
| L1-S-04 | SRS 5 · FRS-S-NA-01 | Dra ur nätverkskabeln till en kamera i några minuter | Nätverkshälsan = Fel med kameran i `active_issues` |
| L1-S-05 | FRS-S-NA-02 | Stäng av en Raspberry Pi | Notis "Raspberry Pi ... - Offline" när spåraren blir not_home; `diagnostics_offline_alerts` = Offline-larm |
| L1-S-06 | SRS 6 · FRS-S-AU-01 | Stäng av en vanlig automation | `diagnostics_automation_drift` = Avvikelse (1) och automationen står i `unexpectedly_off`. Slå på igen |
| L1-S-07 | FRS-S-VE-01 | Läs versionssensorerna när en uppdatering finns | `sensor.current_ha_version` > `sensor.installed_version`. Notis och "Uppdatering tillgänglig" kommer inte (AVV-S-02) |
| L1-S-08 | FRS-S-VE-02 | Starta om HA med "Hassbian startad/stoppad" påslagna | Notiser vid stopp och start. Stäng av dem igen |
| L1-S-09 | FRS-S-TE-01 | Läs CPU-temperaturerna | Rimliga värden (inte 85, AVV-S-07) |
| L1-S-10 | FRS-S-UI-01 | Kör `script.regenerate_ui_dashboards` | Notis om resultatet. Med nuvarande repo: "Generator Failed" (AVV-S-06) |
| L1-S-11 | FRS-S-UI-02 | Öppna `/lovelace-debug`, alla flikar | Inga fel eller otillgängliga kort |

## Efter testet

- [ ] Övervakningsbrytare och automationer har sina tidigare lägen.
- [ ] Avläsningslarm som sattes under testet är avslagna manuellt.

## Testprotokoll

| Test | Utfall | Kommentar |
|---|---|---|
| L1-S-01 – 11 | | |

Branch/commit: ______ Datum: ______ Utförd av: ______
