# SRS – Klimat och ventilation

**System Requirements Specification** för klimat- och ventilationsdelen av Home Assistant-konfigurationen.

| | |
|---|---|
| Version | 0.1 (utkast) |
| Datum | 2026-12-05 |
| Grundas på | [FRS.md](FRS.md) v0.1 |
| Verifieras av | [TEST_L0.md](TEST_L0.md) · [TEST_L1.md](TEST_L1.md) |
| Konfiguration | branch `b11`, commit `412039d1` + ändringar i `ui-climate.yaml` |

## 1. Syfte

SRS beskriver **hur** konfigurationen uppfyller kraven i FRS: vilka filer, entiteter, parametrar och regler som gör jobbet. Varje SRS-krav hänvisar till ett eller flera FRS-krav och till testfallen som verifierar det. Avvikelser mellan FRS och nuvarande konfiguration finns i avsnitt 9.

## 2. Systemöversikt

```
 Givare (Zigbee/433/1-wire/HomeKit)        Gränssnitt
   temperatur, RH, ute, FTX-temp     ui-climate.yaml (/lovelace-climate)
              │                                   ▲
              ▼                                   │
 ┌──────────────────────────── Home Assistant ────┴───────────────┐
 │ packages.yaml ─► packages/climate/*      packages/ventilation/* │
 │                  packages/alerts/temperature.yaml               │
 │                                                                 │
 │ Template-sensorer ◄─ custom_templates/*.jinja (makron)          │
 │ Blueprint: klimatstyrning_plugg.yaml (Förråd, Garage, Friggebod)│
 │ Egen logik: FTX                                                 │
 └──────────────┬──────────────────────────────┬───────────────────┘
                ▼                              ▼
   Smartpluggar / Shelly-relä           notify.mobile_app_*
```

### 2.1 Filer

| Fil | Innehåll |
|---|---|
| [packages/climate/forrad.yaml](../../packages/climate/forrad.yaml) | Förråd: helpers, template-sensorer, energi, styrning (blueprint), larm, mögelvarning |
| [packages/climate/garage.yaml](../../packages/climate/garage.yaml) | Garage: som Förråd, plus daggpunkt och kondensmarginal |
| [packages/climate/friggebod.yaml](../../packages/climate/friggebod.yaml) | Friggebod: som Förråd (blueprint, larm, mögelvarning), plus byggnadsfysik |
| [packages/climate/husvagn.yaml](../../packages/climate/husvagn.yaml), [uterum.yaml](../../packages/climate/uterum.yaml), [ute.yaml](../../packages/climate/ute.yaml) | Övervakning: absolut fukt, mögelrisk, mögelvarning |
| [packages/climate/mold_risk_rooms.yaml](../../packages/climate/mold_risk_rooms.yaml) | Mögelrisk för Badrum, Tvättstuga och Vind |
| [packages/climate/diagnostics.yaml](../../packages/climate/diagnostics.yaml) | Diagnossensorer per zon och samlad hälsa |
| [packages/ventilation/ventilation_system.yaml](../../packages/ventilation/ventilation_system.yaml) | FTX: timers, parametrar, forcering, larm, sommaravstängning, skript |
| [packages/ventilation/fan.yaml](../../packages/ventilation/fan.yaml) | Skripten `fan_normal` och `fan_forced` |
| [packages/ventilation/diagnostics.yaml](../../packages/ventilation/diagnostics.yaml) | Diagnossensor för FTX |
| [packages/sensors/template_sensors/template_ventilation_system.yaml](../../packages/sensors/template_sensors/template_ventilation_system.yaml) | FTX-verkningsgrad |
| [packages/alerts/temperature.yaml](../../packages/alerts/temperature.yaml) | Temperaturlarm: frys, kyl, uterum, ackumulatortank |
| [blueprints/automation/hagaholm/klimatstyrning_plugg.yaml](../../blueprints/automation/hagaholm/klimatstyrning_plugg.yaml) | Gemensam styrning via smartplugg |
| [custom_templates/](../../custom_templates/) | `absolute_humidity.jinja`, `dew_point.jinja`, `mold_risk.jinja` |
| [ui-climate.yaml](../../ui-climate.yaml) | Klimatdashboarden |

### 2.2 Externa gränssnitt

Entiteter som klimatpaketen läser eller styr men som definieras någon annanstans (integrationer eller andra paket).

| Entitet | Typ | Används av |
|---|---|---|
| `sensor.forrad_temperature`, `sensor.forrad_luftfuktighet` | Givare | Förråd |
| `sensor.garage_temperature`, `sensor.garage_humidity` | Givare | Garage |
| `sensor.friggebod_temperatur`, `sensor.friggebod_luftfuktighet` | Givare | Friggebod |
| `sensor.husvagn_temperature`, `sensor.husvagn_humidity` | Givare | Husvagn |
| `sensor.uterum_temperatur`, `sensor.uterum_luftfuktighet` | Givare | Uterum |
| `switch.uterum_varmeflakt` | Strömbrytare (IKEA-plugg via HomeKit) | Endast manuell styrning från fliken Uterum. Inga automationer eller skript får styra den |
| `sensor.ute`, `sensor.ute_friggebod_humidity` | Givare | Ute, reserv för blueprint, FTX |
| `sensor.badrum_temperatur`, `sensor.badrum_luftfuktighet` | Givare | Mögelrisk badrum, FTX |
| `sensor.tvattstuga_temperature`, `sensor.tvattstuga_humidity` | Givare | Mögelrisk tvättstuga |
| `sensor.vinden_temperature`, `sensor.vinden_luftfuktighet` | Givare | Mögelrisk vind |
| `sensor.fukt_badrumsfonster` | `mold_indicator` i `sensor/sensor.yaml` (badrum + ute) | FTX-forcering |
| `sensor.vardagsrum_luftfuktighet` | Givare | FTX "hela huset fuktigt" |
| `sensor.tilluft`, `sensor.franluft`, `sensor.uteluft` | Givare (1-wire) | FTX-larm, verkningsgrad |
| `sensor.esphome_web_37a3e8_temperatur`, `_luftfuktighet` | Givare (ESPHome BME680 i utgående luft) | FTX utgående luft, luftkvalitet |
| `sensor.inne_medel` | `min_max` (medel av hall, vardagsrum, sovrum, Louise, Andreas) i `sensor/sensor.yaml` | FTX sommaravstängning |
| `sensor.frys_temperature`, `sensor.kyl_temperature`, `sensor.varmepump_temperature` | Givare | Temperaturlarm |
| `sensor.apple_tv` | Mediaspelare/sensor | Paus i Förråd |
| `group.track_for_home_devices` | Grupp | FTX: hemma/borta |
| `switch.forrad_elvarme`, `switch.garage_avfuktare`, `switch.friggebod_elvarme` | Smartplugg | Ställdon |
| `switch.shelly1_c45bbe77099d` | Shelly-relä | FTX normal (av) / forcerad (på) |
| `switch.ventilationsaggregat` | Relä | FTX-aggregat på/av |
| `notify.mobile_app_sm_a528b` | Notistjänst | Alla larm |

## 3. Gemensamma beräkningar

### SRS-BER-01 Mögelrisk (FRS-ALL-02)

För temperatur *T* (°C) och relativ fukt *RH* (%):

- Om *T* ≤ 0: risk = 0.
- Tröskel = 85 − 0,5·*T*, begränsad till 75–95 %.
- Om *RH* ≤ tröskel: risk = 0, annars risk = (*RH* − tröskel) / (100 − tröskel) · 100, begränsad till 0–100 och avrundad till heltal.
- Om *T* eller *RH* saknas: inget värde (sensorn blir otillgänglig).

Makrot finns i `custom_templates/mold_risk.jinja`. Badrum, Tvättstuga och Vind använder makrot; övriga zoner har samma formel inskriven i sensorn (se AVV-06).

### SRS-BER-02 Absolut fukt (FRS-OV-01, FRS-FR-02)

Magnus–Tetens: AH = 6,112 · e^(17,67·T / (T + 243,5)) · RH · 2,1674 / (273,15 + T), i g/m³ med 2 decimaler. Makro: `absolute_humidity.jinja`.

### SRS-BER-03 Daggpunkt och temperatur för mål-RH (FRS-GA-06)

Magnus med a = 17,67, b = 243,5. Daggpunkt: g = ln(RH/100) + a·T/(b + T), Td = b·g / (a − g). Temperatur för mål-RH: samma formel med ln(RH/RH_mål). Båda avrundas till 1 decimal och ger inget värde när RH ≤ 0. Makro: `dew_point.jinja`. Kondensmarginal i garaget = temperatur − daggpunkt.

### SRS-BER-04 Energi och kostnad (FRS-ALL-10)

Pluggarna mäter inte effekt. Effekt = inställd märkeffekt när pluggen är på, annars 0. Förråd, Garage och Friggebod integrerar effekten (Riemann, vänster, max 5 min mellan punkter) till kWh. Kostnad = kWh · elpris. Dygns- och månadsvärden kommer från `utility_meter`.

| Parameter | Entitet | Standard |
|---|---|---|
| Elementeffekt Förråd | `input_number.forrad_element_effekt` | 750 W |
| Avfuktareffekt Garage | `input_number.garage_avfuktare_effekt` | 400 W |
| Elementeffekt Friggebod | `input_number.friggebod_element_effekt` | 750 W |
| Elpris Förråd, Garage och Friggebod | `input_number.forrad_elpris` | 1,5 SEK/kWh |

## 4. Styrning via blueprint (Förråd, Garage och Friggebod)

### SRS-BP-01 Utlösare och förutsättning (FRS-ALL-07, FRS-ALL-08)

Blueprinten körs var 5:e minut, vid start av Home Assistant och när rumsgivarna, automatikbrytaren eller någon gräns ändras. Den gör ingenting när automatikbrytaren är av. Läge `queued`, högst 3 i kö.

### SRS-BP-02 Beslutsordning (FRS-FO-01–05, FRS-GA-01–03, FRS-GA-05, FRS-KV-01)

Första regel som stämmer avgör önskat läge. *t* = rumstemperatur, *rh* = rumsfukt, *ute* = utetemperatur.

| Nr | Villkor | Läge | Statusorsak |
|---|---|---|---|
| 1 | *t* saknas och (*ute* saknas eller *ute* < reservgräns) | PÅ | Givarfel: frostskydd |
| 1b | *t* saknas och *ute* ≥ reservgräns | AV | Givarfel: ute över reservgräns |
| 2 | *t* < min | PÅ | Frostskydd: under min |
| 3 | Paus aktiv | AV | Pausad |
| 4 | *t* ≥ max | AV | Maxtemp nådd |
| 5 | *rh* > RH-start | PÅ | Torkar: RH över start |
| 6 | Pluggen på och *t* < min + hysteres | PÅ | Värmer upp till min + hysteres |
| 7 | Pluggen på och *rh* > RH-stopp | PÅ | Torkar ner till RH-stopp |
| 8 | *rh* saknas | AV | Fuktgivare saknas, bara frostskydd |
| 9 | Annars | AV | Inom mål |

En givare räknas som saknad när dess tillstånd inte är ett tal (`unknown`, `unavailable` osv.).

### SRS-BP-03 Minsta på- och av-tid (FRS-FO-06, FRS-GA-04)

Pluggen slås inte på om den har varit av kortare tid än minsta av-tid, och slås inte av om den har varit på kortare tid än minsta på-tid. Tiden räknas från pluggens senaste tillståndsändring. Spärren gäller även frostskydd.

### SRS-BP-04 Statustext (FRS-ALL-09)

Blueprinten skriver `PÅ - <orsak>` eller `AV - <orsak>` till zonens `input_text`, med tillägget `(väntar på minsta av-tid)` eller `(väntar på minsta på-tid)` när SRS-BP-03 spärrar. Texten skrivs bara när den ändras och kortas till 255 tecken. Orsaken innehåller gränser men inte mätvärden.

### SRS-BP-05 Felhantering

Anrop till pluggen görs med `continue_on_error`, så att en otillgänglig plugg inte stoppar uppdateringen av statustexten.

### SRS-BP-06 Parametrar per zon

| Parameter | Förråd | Garage | Friggebod |
|---|---|---|---|
| Min temp (`input_number.<zon>_min_temp`) | 8 °C (3–15) | 3 °C (0–12) | 2 °C (0–12) |
| Max temp (`input_number.<zon>_max_temp`) | 15 °C (8–25) | 15 °C (5–25) | 14 °C (5–25) |
| RH start (`input_number.<zon>_rh_till`) | 65 % (40–90) | 58 % (40–85) | 68 % (40–90) |
| RH stopp (`input_number.<zon>_rh_fran`) | 58 % (35–85) | 50 % (35–80) | 62 % (35–85) |
| Hysteres | 1,5 °C | 1,0 °C | 1,0 °C |
| Minsta på-tid | 15 min | 20 min | 15 min |
| Minsta av-tid | 5 min | 10 min | 5 min |
| Reservgräns ute | 3 °C | 0 °C | 2 °C |
| Paus | `sensor.apple_tv` = `Online` | – | – |
| Automatik | `input_boolean.forrad_varme_auto` | `input_boolean.garage_varme_auto` | `input_boolean.friggebod_varme_auto` |
| Plugg | `switch.forrad_elvarme` | `switch.garage_avfuktare` | `switch.friggebod_elvarme` |
| Status | `input_text.forrad_klimat_status` | `input_text.garage_klimat_status` | `input_text.friggebod_klimat_status` |

Gränserna har `initial:` och återställs därför till standardvärdet vid omstart av Home Assistant.

## 5. Larm för styrda zoner

### SRS-LA-01 Förråd – klimatlarm (FRS-FO-07)

Automation `forrad_klimatlarm`, läge `queued`. Notis till tjänsten i `input_text.forrad_notification_target` med rubrik, text, temperatur, RH, ute och statustext.

| Trigger-id | Villkor | Varaktighet |
|---|---|---|
| `lag_temp` | *t* < min − 3 | 15 min |
| `varme_racker_inte` | Pluggen på och *t* < min − 1 | 3 h |
| `hog_temp` | *t* > max + 4 och *ute* < 10 | 30 min |
| `hog_fukt` | *rh* > RH-start + 10 | 3 h |

### SRS-LA-02 Garage – klimatlarm (FRS-GA-07)

Automation `garage_klimatlarm`, samma uppbyggnad som SRS-LA-01.

| Trigger-id | Villkor | Varaktighet |
|---|---|---|
| `lag_temp` | *t* < min − 3 | 30 min |
| `hog_fukt` | *rh* > RH-start + 10 | 3 h |
| `avfuktare_torkar_inte` | Pluggen på och *rh* > RH-start | 6 h |
| `hog_temp` | *t* > max + 4 och *ute* < 10 | 30 min |

Saknat värde ersätts så att larmet inte utlöses (t.ex. `float(99)` för låg temperatur).

### SRS-LA-03 Mögelvarning (FRS-ALL-03)

En automation per zon (`forrad_`, `garage_`, `friggebod_`, `husvagn_`, `uterum_mogelvarning`) med trigger `numeric_state` på `sensor.<zon>_mogelrisk` över 50 i 6 h. Notis till zonens `input_text.<zon>_notification_target`. Ger en notis per gång gränsen passeras (FRS-KV-02).

## 6. Friggebod

### SRS-FR-01 Styrlogik (FRS-FR-01–04, FRS-FR-07)

Automation `friggebod_klimatstyrning` använder blueprinten enligt avsnitt 4 med parametrarna i SRS-BP-06. Elpriset delas med Förråd och Garage. Daglig maxtid, `counter.friggebod_varme_tid`, `timer.friggebod_min_runtime` och jämförelsen med absolut fukt ute är borttagna (2026-12-05).

Motiv för gränserna: textilier tål kyla men inte ihållande hög fukt. Min 2 °C och max 14 °C håller kostnaden nere; RH 68/62 % ligger under gränsen för mögeltillväxt (ca 70–75 %). Vid milt och fuktigt väder kan max 14 °C nås innan RH är under målet.

### SRS-FR-02 Drifttid och energi (FRS-ALL-10)

`history_stats` ger `sensor.friggebod_varmetid_idag`; energin integreras enligt SRS-BER-04.

### SRS-FR-03 Larm (FRS-FR-05)

Automation `friggebod_klimatlarm`, läge `queued`, notis till `input_text.friggebod_notification_target`.

| Trigger-id | Villkor | Varaktighet |
|---|---|---|
| `lag_temp` | *t* < min − 3 | 30 min |
| `varme_racker_inte` | Pluggen på och *t* < min − 1 | 3 h |
| `hog_temp` | *t* > max + 4 och *ute* < 10 | 30 min |
| `hog_fukt` | *rh* > RH-start + 8 | 6 h |

## 7. Ventilation (FTX)

### SRS-VE-01 Ställdon

`switch.shelly1_c45bbe77099d`: av = normal, på = forcerad. Skripten `fan_normal` och `fan_forced` (läge `restart`) gör ingenting om reläet är otillgängligt. `switch.ventilationsaggregat` slår av och på hela aggregatet via skripten `ventilation_turn_off_loop` och `ventilation_turn_on_loop`, som skickar kommandot 7 gånger med 5 s mellanrum.

### SRS-VE-02 Forcering (FRS-VE-01–03)

Båda utlöses av tillståndsändring på `sensor.fukt_badrumsfonster` och kräver att reläet är av, att både gammalt och nytt värde är tal och att *ute* > `ventilation_outdoor_temp_min_force`.

| Automation | Extra villkor | Åtgärd |
|---|---|---|
| Forcerad Snabbt ökande fukt | nytt − gammalt ≥ `ventilation_rh_delta_fast` | `fan_forced` |
| Forcerad Badrumsfönster hög fukt | *rh* > `ventilation_rh_force_on` och nytt − gammalt ≥ `ventilation_rh_delta_high` | `fan_forced` |

### SRS-VE-03 Återgång till normal (FRS-VE-04)

| Automation | Utlösare | Villkor |
|---|---|---|
| Normal Badrumsfönster låg fukt | Ändring på `sensor.fukt_badrumsfonster` | Relä på och *rh* < `ventilation_rh_force_off` |
| Normal vid stabiliserad fukt | `timer.timer_humidity_bathroom` klar | Relä på och *rh* inom stabilitetsfönstret |
| Normal Hög fukt i huset | Var 5:e minut | Relä på, badrum − diff ≤ vardagsrum, båda givarna uppdaterade inom `ventilation_sensor_fresh_seconds` |
| Normal efter maxtid | `timer.timer_humidity_bathroom_max_time` klar | Relä på |

Stabilitetstimern startas om vid varje ändring av `sensor.badrum_luftfuktighet` när `sensor.fukt_badrumsfonster` är inom fönstret (se AVV-08). Maxtimern startas när reläet går till på. Båda timrarna avbryts när reläet går från på till av.

### SRS-VE-04 Parametrar (FRS-VE-05)

| Entitet | Standard | Intervall |
|---|---|---|
| `input_number.ventilation_rh_force_on` | 70 % | 40–95 |
| `input_number.ventilation_rh_force_off` | 69 % | 40–95 |
| `input_number.ventilation_rh_stable_min` | 70 % | 40–95 |
| `input_number.ventilation_rh_stable_max` | 90 % | 40–99 |
| `input_number.ventilation_rh_delta_fast` | 4 % | 1–20 |
| `input_number.ventilation_rh_delta_high` | 2 % | 1–20 |
| `input_number.ventilation_outdoor_temp_min_force` | −8 °C | −30–20 |
| `input_number.ventilation_max_runtime_minutes` | 90 min | 10–240 |
| `input_number.ventilation_stable_minutes` | 20 min | 5–60 |
| `input_number.ventilation_house_humidity_diff` | 8 % | 0–20 |
| `input_number.ventilation_sensor_fresh_seconds` | 600 s | 60–3600 |

Skriptet `ventilation_tuning_reset_defaults` sätter alla till standardvärdet.

### SRS-VE-05 Relä tillbaka (FRS-VE-06)

"Turn off max speed when available again": när reläet går från `unavailable` till på och maxtimern inte är aktiv körs `fan_normal`.

### SRS-VE-06 Sommaravstängning (FRS-VE-07)

Fyra automationer, en per villkor som utlösare, med övriga tre som villkor: borta, *ute* > 24, `sensor.fukt_badrumsfonster` < 60, `sensor.inne_medel` > 23, och aggregatet på. Åtgärd: `ventilation_turn_off_loop`.

Fyra automationer startar aggregatet (om det är av): hemkomst, *ute* under 23, RH badrum över 60, inne under 23. Åtgärd: `ventilation_turn_on_loop`.

### SRS-VE-07 Larm (FRS-VE-08)

| Automation | Utlösare | Villkor | Flagga |
|---|---|---|---|
| Badrumsfönster hög fukt larm | Relä → på | Borta | `input_boolean.high_humidity_bathroom_away` |
| Låg temp frånluft | `sensor.franluft` < 17 | Aggregat på | `input_boolean.low_temp_franluft` |
| Hög temp frånluft | `sensor.franluft` > 35 | Aggregat på | `input_boolean.high_temp_franluft` |
| Låg temp tilluft | `sensor.tilluft` < 12 | Aggregat på | `input_boolean.low_temp_tilluft` |
| Hög temp tilluft | `sensor.tilluft` > 35 | Aggregat på | `input_boolean.high_temp_tilluft` |

Varje larm sätter sin flagga och skickar en notis till `notify.mobile_app_sm_a528b`. "Sätt larm för vent" sätter `input_boolean.alarm_ventilation` när någon flagga går till på. Flaggorna har `initial: off`.

### SRS-VE-08 Verkningsgrad (FRS-VE-09)

`sensor.ftx_verkningsgrad` = (tilluft − uteluft) / (frånluft − uteluft) · 100, 1 decimal. Visar 0 när en givare saknas eller nämnaren är 0.

### SRS-VE-09 Utgående luft (FRS-VE-10)

`packages/ventilation/exhaust_air.yaml`. Källa är BME680 (`esphome-web-37a3e8`), flyttad 2026-12-05 från badrummet till utgående luft före värmeväxlaren (frånluft).

| Entitet | Beräkning |
|---|---|
| `sensor.ventilation_utgaende_temperatur`, `_luftfuktighet` | Givarvärdet. Temperaturen har attributet `diff_mot_franluft` |
| `sensor.ventilation_utgaende_absolut_fukt` | 6,112·e^(17,67·T/(T+243,5))·RH·2,1674/(273,15+T) g/m³ |
| `sensor.ventilation_fukttillskott` | Absolut fukt utgående − absolut fukt ute (`sensor.ute`, `sensor.ute_friggebod_humidity`) |

### SRS-VE-10 Luftkvalitet (FRS-VE-11, FRS-VE-12)

| Entitet | Beräkning |
|---|---|
| `sensor.ventilation_luftvarde_momentant` | ln(gasresistans) + 0,04·RH. Högre = renare |
| `sensor.ventilation_luftvarde_medel_15_min` | Medel 15 min |
| `sensor.ventilation_luftvarde_logg` | 15-minutersmedlet var 5:e minut, bara när aggregatet är på |
| `sensor.ventilation_luftvarde_normalt`, `_spridning` | Medel och standardavvikelse för loggen över 7 dygn |
| `sensor.ventilation_luftkvalitet` | 100·e^(medel 15 min − normalt) %. Kräver `age_coverage_ratio` ≥ 0,3. Attribut `avvikelse_sigma` (spridning minst 0,05) och `bedomning` (≥115 renare, ≥85 normalt, ≥65 sämre, annars mycket sämre) |
| `binary_sensor.ventilation_luftkvalitet_avvikelse` | Aggregat på, `avvikelse_sigma` ≤ −`input_number.ventilation_luft_avvikelse_sigma` (3) och kvalitet ≤ 100 − `input_number.ventilation_luft_avvikelse_procent` (25). 15 min på- och avfördröjning |

Automationen "Ventilation luftkvalitet larm" notifierar `notify.mobile_app_sm_a528b` när avvikelsen går från av till på, högst en gång per 3 h. Avvikelsen ger även `Varning` i `sensor.diagnostics_ventilation`. Förbättringar larmar inte.

### SRS-VE-11 Reservstyrning från frånluften (FRS-VE-13)

Fil: `packages/ventilation/reserve_control.yaml`. Frånluften är blandad luft från hela huset, så RH når inte badrumströskeln. Därför styrs reserven av *absolut* fukt (g/m³).

| Entitet | Funktion |
|---|---|
| `binary_sensor.ventilation_reservstyrning` | På när `sensor.fukt_badrumsfonster` inte är ett tal och `sensor.ventilation_utgaende_absolut_fukt` har värde. 10 min på- och 1 min avfördröjning. Ger `Varning` i `sensor.diagnostics_ventilation` |
| `sensor.ventilation_absolut_fukt_forandring_5_min` | Statistik `change` över 5 min av absolut fukt |
| `input_number.ventilation_reserv_stigning` (1,0), `_hysteres` (0,5), `_baslinje` (internt) | Gränser och sparad nivå före stigningen |
| `input_boolean.ventilation_reserv_forcerad` | Reservstyrningen har själv forcerat |

- **Start:** förändring 5 min > `ventilation_reserv_stigning`, reservläge på, reläet av, *ute* > `ventilation_outdoor_temp_min_force`. Baslinjen sätts till absolut fukt − förändringen. Åtgärd: `script.fan_forced`.
- **Stopp:** absolut fukt ≤ baslinje + `ventilation_reserv_hysteres` i 3 min, flaggan på och reläet på. Åtgärd: `script.fan_normal`. Maxtiden gäller via "Startar max timer Badrum".
- **Nollställning:** flaggan släpps när reläet går till av eller reservläget går av.
- Kan inte skilja badrummet från andra fuktkällor (matlagning).


## 8. Övrigt

### SRS-TL-01 Temperaturlarm (FRS-TL-01–04)

| Automation | Givare | Nivåer | Varaktighet |
|---|---|---|---|
| Frys temperaturlarm | `sensor.frys_temperature` | > −15 (larm), > −13 (varning), < −25 (låg) | 10 min |
| Kyl temperaturlarm | `sensor.kyl_temperature` | > 10, < 3 | 10 min |
| Uterum larm hög temp | `sensor.uterum_temperatur` | > 35 | 10 min |
| Ackumulatortank temperaturlarm | `sensor.varmepump_temperature` | < 20, > 55 | 10 min |

Alla har läge `single` och kontrollerar att givaren har värde. Notis till `notify.mobile_app_sm_a528b` med en nivåtext (Mild/Hög/Mycket hög).

### SRS-DI-01 Diagnostik (FRS-ALL-06)

`sensor.diagnostics_climate_<zon>` för Förråd, Friggebod, Garage, Husvagn, Uterum och Ute:

- `Data saknas` om temperatur, RH eller mögelrisk inte är tal.
- `Varning` om mögelrisken är över 50 (Ute: `Info`).
- `Värmer` (Förråd, Friggebod) eller `Avfuktar` (Garage) när pluggen är på.
- Annars `OK`.

Attributen `reason` och `missing_inputs` förklarar läget i klartext. `sensor.diagnostics_climate_health` blir `Fel` om någon zon saknar data, `Varning` om någon zon har varning, annars `OK`, med listan `active_issues`. `sensor.diagnostics_ventilation` blir `Data saknas`, `Varning` (någon larmflagga på), `Forcerad` eller `Normal`.

### SRS-UI-01 Dashboard (FRS-ALL-01)

`ui-climate.yaml` laddas som `lovelace-climate` från `configuration.yaml`. Flikar: Översikt, Badrum & Ventilation, Tvättstuga, Vind, Förråd, Garage, Friggebod, Uterum, Husvagn, Ute. Mögelriskrutorna på Översikt navigerar till respektive flik (`/lovelace-climate/<path>`).

### SRS-GI-01 Givarbortfall (FRS-ALL-05)

**Notis:** `packages/system/sensor_reading_missing.yaml` använder blueprinten `hagaholm/avlasning_saknas.yaml` för 11 givare, var 5:e minut. Saknas = entiteten finns inte, har saknat värde i över 2 h, eller ingen entitet från givaren har rapporterat (`last_reported`) på 2 h. Då slås `input_boolean.<givare>_reading_missing_alarm` på och en notis skickas. När värdena är tillbaka slås flaggan av med en ny notis. Förråd, Garage och Friggebod notifierar till zonens `input_text`.

**Styrning:** Blueprinten för klimatstyrning får zonens fysiska källgivare (`source_entities`). Har ingen av dem rapporterat på 2 h räknas temperatur och fukt som saknade (SRS-BP-02 regel 1, 1b, 8). Förrådets reservgivare `sensor.forrad_backup_temperature` håller temperaturen giltig, men inte fukten.

## 9. Icke-funktionella krav

| ID | Krav | FRS |
|---|---|---|
| SRS-NF-01 | Varje klimat- och ventilationspaket ska laddas från `packages.yaml`. En ny fil gör ingenting förrän den läggs till där. | – |
| SRS-NF-02 | Konfigurationen ska passera Home Assistants konfigurationskontroll utan fel. | FRS-KV-04 |
| SRS-NF-03 | Automation-ID:n ska vara unika och får inte ändras när en fil delas upp eller flyttas. | – |
| SRS-NF-04 | Template-sensorer ska ha en `availability`-mall när de räknar på givarvärden, så att ett saknat värde inte blir 0. | FRS-ALL-05 |
| SRS-NF-05 | Inga hemligheter i paketen. Notismottagare får anges som tjänstenamn. | FRS-KV-03 |
| SRS-NF-06 | Gemensamma formler ska ligga i makron i `custom_templates/`. | FRS-ALL-02 |
| SRS-NF-07 | Nya ID:n och alias följer [docs/automations.md](../automations.md). | – |

## 10. Kända avvikelser

Skillnader mellan FRS och nuvarande konfiguration. De ska åtgärdas eller godkännas som undantag.

| ID | Avvikelse | Krav | Förslag |
|---|---|---|---|
| AVV-01 | Åtgärdad 2026-12-05: notis vid bortfall och återkomst, och styrningen använder inte värden från en källa som slutat rapportera. Se SRS-GI-01. | FRS-ALL-05 | – |
| AVV-02 | Åtgärdad 2026-12-05: det gamla temperaturlarmet (19/23 °C) är ersatt av `friggebod_klimatlarm`. | FRS-FR-05 | – |
| AVV-03 | Notismottagaren är hårdkodad i ventilation och temperaturlarm. Husvagnens och uterummets gränser är fasta i YAML. | FRS-ALL-04 | Använd `input_text`/`input_number` som i Förråd och Garage. |
| AVV-04 | Aliaset "Vent on (Ute <22°C, Off)" stämmer inte med tröskeln 23. | FRS-VE-07 | Rätta aliaset. ID:t behålls. |
| AVV-05 | `packages/ventilation/ventilation_tuning.yaml` laddas inte i `packages.yaml`. | – | Beslut i F-04. |
| AVV-06 | Mögelrisken är inskriven i sex sensorer (Förråd, Garage, Friggebod, Husvagn, Uterum, Ute) i stället för att använda `mold_risk.jinja`. Formeln är i dag densamma. Sensorerna har `device_class: humidity`, vilket är fel enhetstyp för ett riskindex. | FRS-ALL-02, SRS-NF-06 | Använd makrot och ta bort `device_class`. |
| AVV-07 | Ventilationens larmflaggor nollställs bara manuellt eller vid omstart. En omstart raderar alltså ett aktivt larm. | FRS-VE-08 | Beslut i F-02. |
| AVV-08 | Stabilitetstimern startas av `sensor.badrum_luftfuktighet` men villkoret läser `sensor.fukt_badrumsfonster`. Den senare är en `mold_indicator` i `sensor/sensor.yaml` (beräknad fukt vid fönstret från badrummets temperatur och fukt och `sensor.ute`, kalibrering 1,25), så de hänger ihop men har olika nivåer. Gränserna 70–90 % gäller fönstervärdet. | FRS-VE-04 | Bekräfta att det är avsiktligt och skriv det i automationens kommentar. |
| AVV-09 | Larmen för frånluft och tilluft utlöses bara när gränsen passeras. Om värdet redan är utanför gränsen vid omstart kommer inget larm. | FRS-VE-08 | Lägg till en starttrigger eller använd template-trigger. |
| AVV-10 | Flera template-sensorer i Förråd och Garage saknar `unique_id` och går därför inte att ändra i gränssnittet. | – | Lägg till `unique_id` (ändrar inte entitets-ID). |
| AVV-11 | Automationen "Apple Tv i förråd startad" (`packages/integrations/zwift.yaml`) slår av förrådets element och **slår på garagets avfuktare** direkt, vid sidan av blueprinten. Förrådets paus sköts redan av blueprinten, och avfuktaren slås på oavsett garagets behov (minsta på-tid 20 min innan blueprinten kan slå av). | FRS-FO-04, FRS-GA-02 | Ta bort åtgärderna och låt blueprinten styra. Se [media/SRS AVV-M-01](../media_integrationer/SRS.md). |
| AVV-12 | Luftkvaliteten är ett relativt mått från en BME680 utan BSEC. Fuktkompensationen (0,04 per %RH) är schablonmässig, givaren driver under de första dygnen och en långsam försämring över veckor blir efter hand "normal". 1-wire-larmen för frånluft påverkas inte. | FRS-VE-11, FRS-VE-12 | Följ upp efter två veckor (L1-VE-13); justera känsligheten. Byt till BSEC om måttet inte räcker. |
| AVV-13 | ESPHome-noden räknar IAQ som ln(gasresistans) + 0,04·RH (ca 10–20) men klassar värdet på skalan 0–500, så klassningen blir alltid "Excellent". Den visas därför inte längre i klimatdashboarden. | – | Ta bort klassningen eller byt till BSEC. |
