# SRS – System och diagnostik

| | |
|---|---|
| Version | 0.1 (utkast) |
| Datum | 2026-11-30 |
| Grundas på | [FRS.md](FRS.md) |
| Konfiguration | branch `b11`, commit `412039d1` |

## 1. Laddning av konfigurationen (FRS-S-KO-01)

| Del | Källa |
|---|---|
| Paket | `homeassistant: packages: !include packages.yaml`; varje paket listas explicit |
| Automationer | `automation: !include_dir_merge_list automations/` (i dag `oral_b_low_battery_flash.yaml`) plus paketen |
| Sensorer | `sensor: !include_dir_merge_list sensor` (`sensor.yaml`: Tellstick-givare, `mold_indicator` "Fukt badrumsfönster", `min_max` "Inne medel", statistik; `trafikverket.yaml`) |
| Grupper | `group: !include_dir_merge_named group` (`group.track_for_home_devices`) |
| Skript | `script: !include_dir_merge_named script` (tom) |
| Loggning | `logging/recorder.yaml`, `logbook.yaml`, `logger.yaml` |
| Dashboards (YAML) | `lovelace-standard` (`ui-lovelace.yaml`), `lovelace-camera`, `lovelace-automation-v2` (`ui-automations-v2.yaml`), `lovelace-climate`, `lovelace-lights`, `lovelace-debug` |

`ui-automation.yaml` och `ui-ventilation.yaml` finns i repot men är inte registrerade (AVV-S-08).

## 2. Filer

| Fil | Innehåll |
|---|---|
| [packages/system/diagnostics.yaml](../../packages/system/diagnostics.yaml) | Färskhet, givarhälsa, nätverkshälsa, automationsavvikelser, systemhälsa, temperatur- och offline-sammanfattning |
| [packages/system/diagnostic_controls.yaml](../../packages/system/diagnostic_controls.yaml) | `input_boolean.monitor_*` |
| [packages/system/sensor_reading_missing.yaml](../../packages/system/sensor_reading_missing.yaml) | Larm för uteblivna avläsningar |
| [packages/sensors/template_sensors/template_sensor_reading_missing.yaml](../../packages/sensors/template_sensors/template_sensor_reading_missing.yaml) | "senast uppdaterad"-sensorer |
| [packages/system/system_info.yaml](../../packages/system/system_info.yaml) | Versioner, start/stopp, uppdatering, ny enhet |
| [packages/sensors/template_sensors/template_system_info.yaml](../../packages/sensors/template_sensors/template_system_info.yaml) | Online/Offline per enhet |
| [packages/alerts/devices_offline.yaml](../../packages/alerts/devices_offline.yaml) | Raspberry Pi offline |
| [packages/sensors/command_line_sensors.yaml](../../packages/sensors/command_line_sensors.yaml) | CPU-temperaturer |
| [packages/system/ui_generator.yaml](../../packages/system/ui_generator.yaml) | UI-generering |
| [ui-debug.yaml](../../ui-debug.yaml) | `/lovelace-debug` |

## 3. Övervakningsbrytare (FRS-S-GI-03)

`input_boolean.monitor_<namn>` för givare (`monitor_sensor_*`), noder (`monitor_node_*`), lampor (`monitor_light_*`), ESPHome och automationsavvikelser. **På = övervakas.** Brytarna har ingen `initial` och behåller sitt värde vid omstart; en ny brytare är av tills den slås på.

## 4. Givare

### SRS-S-GI-01 Färskhet (FRS-S-GI-01)

`sensor.diagnostics_sensor_freshness` (triggad vid start och var 5:e minut). För 24 givare (frys, kyl, badrum, tvättstuga, värmepump, hall, garage, förråd, friggebod, ute friggebod, uterum, ljusstyrka ute, rå, kök, hall, vardagsrum) med övervakning på: Varning om givaren saknas, saknar värde eller `last_reported` är äldre än 3600 s. `binary_sensor.diskmaskin_lackage` kontrolleras för tillgänglighet. Attribut: `stale_sensors`, `muted_sensors`.

`sensor.diagnostics_sensors_health`: Fel om färskhetssensorn saknar värde, Varning om den är Varning, annars OK.

### SRS-S-GI-02 Uteblivna avläsningar (FRS-S-GI-02)

En automation per givare (frys, kyl, badrum, tvättstuga, värmepump, vardagsrum, hall, garage, förråd, friggebod, ute friggebod) via blueprinten `hagaholm/avlasning_saknas.yaml`, var 5:e minut: har de fysiska källgivarna inte rapporterat (`last_reported`) eller saknat värde i över 7200 s slås `input_boolean.<givare>_reading_missing_alarm` på och en notis skickas. Flaggan slås av med en notis när värdena är tillbaka.

## 5. Nätverk (FRS-S-NA-01 – 03)

`sensor.<enhet>` i `template_system_info.yaml` = Online om spåraren är `home`, annars Offline.

`sensor.diagnostics_network_health`: Fel om någon övervakad kamera (5, 6, 8, 9, 10) är Offline/okänd; Varning om NAS, Harmony, Pi 1-Wire, Pi Lux eller Pi Flightradar24 är det; annars OK. `active_issues` och `muted_devices` listar detaljer.

"Raspberry Pi offline larm" (`1735304100009`): notis när `device_tracker.raspberry_pi_b_1_wire`, `_3b_lux` eller `_flightradar24` blir not_home. `sensor.diagnostics_offline_alerts` visar Offline-larm om någon av dem är not_home.

## 6. Automationsavvikelser (FRS-S-AU-01)

`sensor.diagnostics_automation_drift`: Avaktiverad om `monitor_automation_drift` är av. Annars räknas alla automationer som är av och saknar etiketten `medvetet_av` (makrot `automation_drift()` i `custom_templates/diagnostik.jinja`). Automationer med `diagnostik_ignorera` räknas inte. Märkta automationer som är på listas i `unexpectedly_on` som info. Rester i registret (unavailable, restored) räknas i `orphaned_count` men inte som avvikelse. Tillstånd `OK` eller `Avvikelse (n)`.

## 7. Systemhälsa (FRS-S-HA-01)

`sensor.diagnostics_system_health` samlar problem från `diagnostics_climate_health`, `diagnostics_lights_health`, `diagnostics_network_health`, `diagnostics_sensors_health`, färskhet, automationsavvikelser, belysningens `reality_status`, klimatzonerna och ventilationen. Varning om något finns; annars "Uppdatering tillgänglig" om `binary_sensor.updater` är på; annars OK. Attribut: `reason`, `active_issues`, `active_reading_alarms`, versioner.

## 8. Versioner och notiser (FRS-S-VE-01, FRS-S-VE-02)

| Del | Beteende |
|---|---|
| `sensor.current_ha_version` | `command_line`: hämtar senaste version från PyPI med Python |
| `sensor.installed_version` | `command_line`: läser `/config/.HA_VERSION` |
| Hassbian startad / stoppad | Notis vid start/stopp (förväntas vara av) |
| Hassbian uppdatering | `binary_sensor.updater` off → on: notis med versioner (AVV-S-02) |
| Ny enhet hittad | Händelsen `device_tracker_new_device`: notis med värdnamn |

## 9. Övrigt

| Del | Beteende |
|---|---|
| `sensor.acpitz_0_temperature`, `_1_`, `sensor.cpu_temperature` | `/sys/class/thermal/thermal_zone{0,1,2}/temp` / 1000, var 60:e s; standardvärde 85 vid fel (AVV-S-07) |
| `script.regenerate_ui_dashboards` | Kör `extra/ha_export_registry.py`, sedan `extra/generate_ui_dashboards.py`; notis om resultatet |
| `sensor.diagnostics_temperature_alerts` | Larmvillkor uppfyllt om någon av förråd, friggebod, frys, kyl, uterum, ackumulatortank är utanför sitt intervall |

## 10. Kända avvikelser

| ID | Avvikelse | Krav | Förslag |
|---|---|---|---|
| AVV-S-01 | Åtgärdad 2026-12-05: notis skickas, och flaggan slås av när givaren är tillbaka. | FRS-S-GI-02 | – |
| AVV-S-02 | `binary_sensor.updater` finns inte i nuvarande Home Assistant (ersatt av `update.*`-entiteter). "Hassbian uppdatering" utlöses aldrig, och dess meddelande använder `{{ sensor.installed_version }}`, som inte är en giltig mall. Systemhälsan visar därför aldrig "Uppdatering tillgänglig". | FRS-S-VE-01 | Använd `update.home_assistant_core_update`. |
| AVV-S-03 | `sensor.diagnostics_temperature_alerts` använder gamla gränser för förrådet (under 4 eller över 11 °C när ute under 5 °C). Förrådets larm följer nu min − 3 och max + 4 (klimat SRS-LA-01). | FRS-S-TL-01, FRS-S-KV-02 | Läs gränserna från förrådets `input_number`. (Friggebodens gränser läses från `input_number` sedan 2026-12-05.) |
| AVV-S-04 | Nätverkshälsans "Raspberry Pi Flightradar24" läser `device_tracker.raspberry_flightradar24`, medan offline-larmet läser `device_tracker.raspberry_pi_flightradar24`. Minst en av dem finns troligen inte. | FRS-S-NA-01 | Kontrollera med L0-S-04 och använd samma. |
| AVV-S-05 | Statussensorerna för telefoner använder andra spårare än `person.yaml`: Louise `louises_a52s` (person: `louises_a54`), Andreas `ee_34_12_e0_64_4e` (person: `62_57_81_af_f2_a1`), Margareta `galaxy_a71` (person: `mobil_margareta`), Herbert `42_88_c9_e7_5e_3d`. | FRS-S-NA-03 | Uppdatera till samma spårare som personerna. |
| AVV-S-06 | `extra/generate_ui_dashboards.py` finns inte i repot. `script.regenerate_ui_dashboards` misslyckas alltid i andra steget. | FRS-S-UI-01 | Lägg till skriptet eller ta bort UI-generatorn. |
| AVV-S-07 | CPU-temperaturerna använder `int(85)` som standardvärde, så ett läsfel visas som 85 °C. `round(1)` följt av `int` tar dessutom bort decimalen. | FRS-S-TE-01 | Använd `float(none)` och `availability`. |
| AVV-S-08 | `ui-automation.yaml` och `ui-ventilation.yaml` är inte registrerade som dashboards men refererar till entiteter och skript som underhålls. | FRS-S-KO-01 | Beslut i FS-03. |
| AVV-S-09 | Automationsavvikelser räknar alla automationer som är av, även de som skapats i gränssnittet och de som stänger av sig själva efter körning (`bilen_startar`, `bilen_stannar`). | FRS-S-AU-01 | Lägg till dem i listan över förväntat av. |
| AVV-S-10 | "Hassbian" i alias och notiser är ett gammalt namn; installationen är inte längre Hassbian. | – | Byt alias vid tillfälle (behåll `id`). |
| AVV-S-11 | `packages/car.yaml` (grupper och en gammal template-sensor för Volvo XC60 `ykg498`) laddas inte i `packages.yaml` och använder den äldre `platform: template`-syntaxen. Den nuvarande bilen styrs av `packages/integrations/volvo.yaml`. | FRS-S-KO-01 | Ta bort filen eller flytta den till ett arkiv. |
