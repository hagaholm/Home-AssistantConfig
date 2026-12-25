# SRS – Belysning

**System Requirements Specification** för belysningsdelen av Home Assistant-konfigurationen.

| | |
|---|---|
| Version | 0.2 (utkast) |
| Datum | 2026-12-24 |
| Grundas på | [FRS.md](FRS.md) v0.2 |
| Verifieras av | [TEST_L0.md](TEST_L0.md) · [TEST_L1.md](TEST_L1.md) |
| Konfiguration | branch `b12`, efter commit `b6439945` (ändringarna 2026-12-24) |

## 1. Syfte

SRS beskriver **hur** konfigurationen uppfyller kraven i FRS: filer, entiteter, parametrar och beslutsregler. Avvikelser mellan FRS och nuvarande konfiguration finns i avsnitt 11.

## 2. Arkitektur

Alla åtta områden följer samma mönster (se även [docs/LIGHTS_PACKAGES_STRATEGY_REPORT.md](../LIGHTS_PACKAGES_STRATEGY_REPORT.md)):

```
 Indata (hemstatus, lux, närvaro, tid, julläge)
          │  ändras
          ▼
 Resolver-automation ──(om automatik på)──► *_set_correct_mode (skript)
                                              │ räknar önskat läge
                                              │ ändrar bara om det skiljer sig
                                              ▼
                                   input_select (läget)  ◄── manuellt val i UI
                                              │  ändras
                                              ▼
                              Lägesautomation (state machine)
                                              │
                                              ▼
                                  Scenskript ──► lampor
```

- **Resolver**: lyssnar på indata och anropar `*_set_correct_mode`. Har automatikflaggan som villkor.
- **`*_set_correct_mode`**: enda stället där önskat läge räknas fram (för Inne ligger beräkningen i `sensor.light_inside_desired_option`). Skriver till `input_select` bara när önskat läge är giltigt och skiljer sig från aktuellt, vilket förhindrar loopar.
- **Lägesautomation**: lyssnar på `input_select` och kör scenskriptet för det nya läget. Körs både vid automatiska och manuella ändringar. Läge `restart`, så att en ny ändring avbryter den pågående körningen och det senaste läget alltid vinner (SRS-L-GE-07).
- **Scenskript**: tänder och släcker lamporna. Kök, fasad, trädgård, spabad, uterum, TV-ljus, Andreas rum och `inside_lights_off` går via `script.reliable_power_command`, som gör omförsök och kontrollerar lampornas faktiska läge (SRS-L-GE-06). Övriga scenskript (innebelysningens scener, badrum, hall) anropar lamporna direkt (AVV-L-14).

### 2.1 Filer

| Område | Helpers | Automationer | Skript |
|---|---|---|---|
| Inne | [helpers/inside.yaml](../../packages/lights/helpers/inside.yaml) | [inside.yaml](../../packages/lights/inside.yaml) | [scripts/lights/inside.yaml](../../packages/scripts/lights/inside.yaml) |
| Kök | [helpers/kitchen.yaml](../../packages/lights/helpers/kitchen.yaml) | [kitchen.yaml](../../packages/lights/kitchen.yaml) | [scripts/lights/kitchen.yaml](../../packages/scripts/lights/kitchen.yaml) |
| Badrum | [helpers/bathroom.yaml](../../packages/lights/helpers/bathroom.yaml) | [bathroom.yaml](../../packages/lights/bathroom.yaml) | [scripts/lights/bathroom.yaml](../../packages/scripts/lights/bathroom.yaml) |
| Hall | [helpers/hall.yaml](../../packages/lights/helpers/hall.yaml) | [hall.yaml](../../packages/lights/hall.yaml) | [scripts/lights/hall.yaml](../../packages/scripts/lights/hall.yaml) |
| Trädgård | [helpers/garden.yaml](../../packages/lights/helpers/garden.yaml) | [garden.yaml](../../packages/lights/garden.yaml) | [scripts/lights/garden.yaml](../../packages/scripts/lights/garden.yaml) |
| Uterum | [helpers/outdoor_room.yaml](../../packages/lights/helpers/outdoor_room.yaml) | [outdoor_room.yaml](../../packages/lights/outdoor_room.yaml) | [scripts/lights/outdoor_room.yaml](../../packages/scripts/lights/outdoor_room.yaml) |
| Spabad | [helpers/spabad.yaml](../../packages/lights/helpers/spabad.yaml) | [spabad.yaml](../../packages/lights/spabad.yaml) | [scripts/lights/spabad.yaml](../../packages/scripts/lights/spabad.yaml) |
| Fasad | [helpers/facade.yaml](../../packages/lights/helpers/facade.yaml) | [facade.yaml](../../packages/lights/facade.yaml) | [scripts/lights/facade.yaml](../../packages/scripts/lights/facade.yaml) |

| Gemensamt | Innehåll |
|---|---|
| [packages/sensors/ljusstyrka_thresholds.yaml](../../packages/sensors/ljusstyrka_thresholds.yaml) | Ljusgränser och flaggorna `kitchen_light_on`, `morning_light_on`, `daylight_on`, `awaylight_on` |
| [packages/sensors/template_sensors/template_ljusstyrka.yaml](../../packages/sensors/template_sensors/template_ljusstyrka.yaml) | `sensor.ljusstyrka` (utegivare utan strålkastarpåverkan) |
| [packages/lights/restore_all.yaml](../../packages/lights/restore_all.yaml) | `script.lights_set_correct_modes` |
| [packages/scripts/lights/reliable.yaml](../../packages/scripts/lights/reliable.yaml) | `script.reliable_power_command` och `script.reliable_power_worker` (SRS-L-GE-06) |
| [packages/lights/scenes.yaml](../../packages/lights/scenes.yaml) | Scenerna Standard och Jul (sätter `input_boolean.christmas_light`) |
| [packages/lights/light_groups_standard.yaml](../../packages/lights/light_groups_standard.yaml), [light_groups_seasonal.yaml](../../packages/lights/light_groups_seasonal.yaml) | Ljusgrupper per scenario, rum och område |
| [packages/lights/light_entities.yaml](../../packages/lights/light_entities.yaml) | Lampentiteter som definieras i YAML |
| [packages/lights/debug.yaml](../../packages/lights/debug.yaml) | `sensor.lights_debug_<område>` och `sensor.diagnostics_lights_health` |
| [packages/automations/input_select_light_control.yaml](../../packages/automations/input_select_light_control.yaml) | Media av vid Sover |
| [custom_templates/time_windows.jinja](../../custom_templates/time_windows.jinja), [home_status.jinja](../../custom_templates/home_status.jinja) | Makron för tidsfönster och tid sedan hemstatus ändrades |
| [ui-lights.yaml](../../ui-lights.yaml) | Belysningsdashboarden (`/lovelace-lights`) |

### 2.2 Externa gränssnitt

| Entitet | Används av |
|---|---|
| `input_select.home_status` (Borta/Hemma/Sover) | Alla områden |
| `group.track_for_home_devices` | Trädgård, Uterum, Spabad |
| `sensor.ljusstyrka_measured` (MQTT, TSL2591) | Källa till `sensor.ljusstyrka` |
| `sensor.kokets_ljusniva` | Ljusflaggor (inne), Badrum |
| `binary_sensor.kok_narvaro` | Inne (Natt) |
| `binary_sensor.presence_sensor_fp2_9a29_presence_sensor_1/2/3` | Kök (hela köket, bänk, diskbänk) |
| `binary_sensor.vallhorn_badrum` | Badrum |
| `binary_sensor.cam8/cam9/cam10_person_occupancy` | Fasad |
| `binary_sensor.workday_tomorrow` | Spabad |
| `sensor.uterum_temperatur` | Uterum |
| `switch.fjarrkontroll_hall` | Hall |
| `light.stralkastare_husgavel`, `light.kamera5_stralkastare`, `light.kamera6_stralkastare` | Frysning av `sensor.ljusstyrka` |
| `remote.harmony_hub`, `switch.vardagsrum_stereobank/_tv/_subbas` | Media av vid Sover |

## 3. Ljusnivåer

### SRS-L-LUX-01 Utegivare utan strålkastare (FRS-L-LUX-03)

`sensor.ljusstyrka` = `sensor.ljusstyrka_measured` avrundat. När någon av de tre strålkastarna är på, eller har ändrats de senaste 10 s, behålls i stället föregående värde. Sensorn är otillgänglig när mätvärdet saknas.

### SRS-L-LUX-02 Ljusflaggor (FRS-L-LUX-01, FRS-L-LUX-02)

Fyra flaggor slås på när ljuset går under en tändgräns och av när det går över en släckgräns. Varje flagga styrs av två par automationer, ett för köksgivaren (måste ha passerat gränsen i 2 min, ignorerar `unknown`/`unavailable`) och ett för utegivaren (direkt). Den senaste passeringen avgör.

| Flagga | Kök tänd / släck (lx) | Ute tänd / släck (lx) |
|---|---|---|
| `input_boolean.kitchen_light_on` | `inside_kitchen_light_on` 320 / `inside_kitchen_light_off` 400 | `kitchen_light_on` 3000 / `kitchen_light_off` 3500 |
| `input_boolean.morning_light_on` | `inside_morning_light_on` 100 / `inside_morning_light_off` 150 | `morning_light_on` 2000 / `morning_light_off` 2500 |
| `input_boolean.daylight_on` | `inside_daylight_on` 150 / `inside_daylight_off` 200 | `daylight_on` 2000 / `daylight_off` 2500 |
| `input_boolean.awaylight_on` | `inside_awaylight_on` 30 / `inside_awaylight_off` 60 | `awaylight_on` 200 / `awaylight_off` 250 |

Alla gränser är `input_number.<namn>` med `initial:` och återställs vid omstart.

### SRS-L-LUX-03 Fasta luxgränser för utebelysning

| Entitet | Standard | Används av |
|---|---|---|
| `input_number.ljusstyrka_5` | 5 | Spabad (mörkt) |
| `input_number.ljusstyrka_40` | 40 | Trädgård, Fasad (mörkt) |
| `input_number.ljusstyrka_60` | 60 | Trädgård, Fasad (ljust) |
| `input_number.ljusstyrka_150` | 150 | Uterum, rumsbelysning (mörkt) |
| `input_number.ljusstyrka_200` | 200 | Uterum, fönster (mörkt/ljust) |

## 4. Inne

### SRS-L-IN-01 Önskat läge (FRS-L-IN-01–08)

`sensor.light_inside_desired_option`. Första regeln som stämmer gäller. Tidsfönster räknas med `in_time_range` (start ingår, slut ingår inte; fönster över midnatt hanteras).

| Nr | Villkor | Läge |
|---|---|---|
| 1 | Borta och `awaylight_on` och 08:00–22:00 och Borta sedan minst 60 s | Borta |
| 2 | Sover och `binary_sensor.kok_narvaro` på och `daylight_on` | Natt |
| 3 | Sover | Släckt |
| 4 | Hemma och `morning_light_on` och 05:00–09:00 | Morgon |
| 5 | Paus på och Hemma och 09:00–05:00 och `daylight_on` | (aktuellt läge) |
| 6 | Hemma och `daylight_on` och 09:00–05:00 | Dag |
| 7 | Hemma och `christmas_light` och 09:00–05:00 | Fönster |
| 8 | Annars | Släckt |

Paus = `input_boolean.inside_pause_day_window_transition`.

### SRS-L-IN-02 Resolver och skrivregel (FRS-L-IN-07, FRS-L-ALL-03)

"Innebelysning resolver" körs vid start och när den önskade sensorn ändras, om `input_boolean.lights_auto_inne` är på. `script.inside_set_correct_mode` skriver önskat läge till `input_select.light_inside` om det är giltigt, skiljer sig från aktuellt, och **inte** när aktuellt läge är Kväll och hemstatus är Hemma.

### SRS-L-IN-03 Lägen och scenskript (FRS-L-ALL-01, FRS-L-ALL-09)

| Läge | Skript | Julvariant |
|---|---|---|
| Släckt | `inside_lights_off` | – |
| Morgon | `morning_lights_on` | `morning_lights_christmas_on` |
| Förmiddag, Dag | `daylights_on` | `daylights_christmas_on` |
| Kväll | `eveninglights_on` | `eveninglights_christmas_on` |
| Natt | `night_light` (kök, hall, vardagsrum på 1 %, kökets lilla fönster 40 %) | `night_light_christmas_on` |
| Borta | `away_lights_on` | `away_lights_christmas_on` |
| Fönster | `window_lights_on` | – |
| Arbete | `cleaning_lights_on` | – |

Skripten med julvariant väljer `*_christmas_on` eller `*_default_on` utifrån `input_boolean.christmas_light`. `daylights_on`, `daylights_on_morning` och `eveninglights_on` sätter också `input_select.home_status` till Hemma (AVV-L-01).

### SRS-L-IN-04 TV-ljusläge (FRS-L-IN-09)

När `input_boolean.tv_light_mode` slås på körs `tv_light_look_at_tv` (vardagsrummets skänk, vagn och fönster 30 %, hallbyrå 25 %). När den slås av och hemstatus är Hemma körs `inside_apply_current_scene`, som kör scenskriptet för aktuellt läge. När hemstatus går från Hemma till Borta eller Sover slås `tv_light_mode` av och TV-lamporna släcks med `tv_light_off` ("TV-ljusläge av när inte Hemma"). Då återställs ingen scen, eftersom dag- och kvällsskripten skulle sätta hemstatus till Hemma igen; ljuset styrs i stället av resolvern.

## 5. Kök

### SRS-L-KO-01 Användarläge (FRS-L-KO-01, FRS-L-KO-07)

`input_select.kitchen_light_mode` (Automatisk/På/Av). "Köksbelysning lägesstyrning" körs vid ändring och vid start:

| Läge | Åtgärd |
|---|---|
| Automatisk | `lights_auto_kok` på, kör `kitchen_set_correct_mode` |
| På | `lights_auto_kok` av, `light_kitchen` = 100 % |
| Av | `lights_auto_kok` av, `light_kitchen` = Släckt |

I läge Av sätter lägesautomationen tillbaka `light_kitchen` till Släckt om någon väljer en annan nivå.

### SRS-L-KO-02 Önskad nivå (FRS-L-KO-02–05)

`script.kitchen_set_correct_mode`. Zon 1 = hela köket, zon 2/3 = bänk/diskbänk.

| Nr | Villkor | Nivå |
|---|---|---|
| 1 | Zon 1, 2 och 3 tomma | Släckt |
| 2 | Sover | 25% |
| 3 | Hemma eller Borta, `kitchen_light_on`, zon 2 eller 3 | 100% |
| 4 | Hemma eller Borta, `morning_light_on`, aktuell nivå Släckt | 50% |
| 5 | Annars | (aktuell nivå) |

| Nivå | Bänk | Diskbänk | Vitrinskåp |
|---|---|---|---|
| 100% | 90 % | 90 % | 100 % |
| 50% | 50 % | 50 % | 80 % |
| 25% | 10 % | 10 % | 25 % |

Regel 1 räknar alla tre zonerna eftersom FP2 ofta rapporterar zon 2/3 ett par tiondels sekunder före zon 1. Med bara zon 1 släckte en zon 2/3-trigger under väntetiden ljuset direkt, och zon 1 tände det igen 0,1 s senare (AVV-L-12). `sensor.lights_debug_kitchen` räknar på samma sätt (attributet `presence_any`).

### SRS-L-KO-03 Resolver (FRS-L-KO-06)

"Köksbelysning resolver" (läge `restart`) kräver `lights_auto_kok` på och användarläge Automatisk. Utlöses vid start, ändrad hemstatus, ändrade ljusflaggor (`kitchen_light_on`, `morning_light_on`), när zon 1–3 blir på, när zon 1 har varit tom i 30 s (`delay_30s`) och i 1 min (`delay_1min`).

| Utlösare | Villkor | Åtgärd |
|---|---|---|
| `delay_30s` | Nivå 25% | `kitchen_set_correct_mode` |
| `delay_1min` | Nivå varken 25% eller Släckt | `kitchen_set_correct_mode` |
| Övriga (standardgren) | – | `kitchen_set_correct_mode` |

`delay_30s` med nivå 50 % eller 100 % gör inget (AVV-L-02, rättad 2026-12-20).

Lägesautomationen "Köksbelysning" har läge `restart` (SRS-L-GE-07).

## 6. Badrum

### SRS-L-BA-01 Önskat läge (FRS-L-BA-01–04)

`script.bathroom_set_correct_mode`. Mörkt = `sensor.kokets_ljusniva` < 100, ljust = > 150. Rörelse = `binary_sensor.vallhorn_badrum`.

| Nr | Villkor | Läge | `light.fonster_spott` |
|---|---|---|---|
| 1 | Borta | Släckt | av |
| 2 | Ljust | Släckt | av |
| 3 | Sover och rörelse och mörkt | Natt närvaro | 2 % |
| 4 | Sover | Släckt | av |
| 5 | Hemma och mörkt och rörelse | Dag närvaro | 80 % |
| 6 | Hemma och mörkt | Dag | 20 % |
| 7 | Annars | (aktuellt) | – |

Resolvern körs vid start, ändrad hemstatus, rörelse på, rörelse av i 60 s och när köksljuset passerar 100 eller 150 lx, om `lights_auto_badrum` är på.

## 7. Hall

### SRS-L-HA-01 Nivå från lampan (FRS-L-HA-02, FRS-L-HA-04)

`script.hall_set_correct_mode` räknar nivån från `light.funktion_hall_tak`:

| Villkor | Nivå |
|---|---|
| Hemstatus inte Hemma | Släckt |
| Lampan inte på | Släckt |
| Ljusstyrka okänd | 100% |
| ≤ 5 % | 1% |
| ≤ 25 % | 10% |
| ≤ 75 % | 50% |
| Annars | 100% |

"Halltak resolver" kör skriptet vid start, ändrad hemstatus och ändrad lampa, om `lights_auto_halltak` är på. "Hall släck belysning" kör skriptet när hemstatus blir något annat än Hemma, utan att kontrollera automatikflaggan (AVV-L-04).

Lägesautomationen sätter lampan till exakt vald nivå. En manuellt dimmad lampa hamnar därför på närmaste nivå (AVV-L-05).

### SRS-L-HA-02 Fjärrkontroll (FRS-L-HA-03)

`switch.fjarrkontroll_hall` på ger `light_hall` = 100 %, av ger Släckt.

## 8. Utebelysning

### SRS-L-TR-01 Trädgård (FRS-L-TR-01–04)

`script.garden_set_correct_mode`. Mörkt = `sensor.ljusstyrka` < `ljusstyrka_40`, ljust = > `ljusstyrka_60`. "Spårning" = `group.track_for_home_devices`.

| Nr | Villkor | Läge |
|---|---|---|
| 1 | Sover | Släckt |
| 2 | Ljust | Släckt |
| 3 | Spårning home och 21–06 | Släckt |
| 4 | Mörkt och 05–12 och Hemma | Tänd |
| 5 | Mörkt och 12–05 och spårning home och Hemma | Tänd |
| 6 | Mörkt och 12–05 och spårning not_home | Tänd |
| 7 | Annars | (aktuellt) |

Tänd = `switch.tradgard`, `switch.tradack_belysning`, `switch.friggebod_fonster` och `light.friggebod_ute_2` på. Resolvern körs vid start, ändrad hemstatus, ändrad spårning och när luxen passerar 40 eller 60.

### SRS-L-UT-01 Uterum (FRS-L-UT-01–04)

`script.uterum_set_correct_mode` räknar två delbeslut:

**Rumsbelysning** (`light.uterum_led`, `light.uterum_fotogenlampa`): av vid Sover, när spårningen inte är home eller vid under 17 °C; på mellan 12:00 och 21:45 när lux < `ljusstyrka_150` och över 18 °C; annars som nu.

**Fönster** (`light.uterum_fonster`, 80 %): av vid Sover och vid Borta utanför 08–22; som nu vid Borta kortare än 60 s; på när lux < `ljusstyrka_200`; av när lux > `ljusstyrka_200`; annars som lampan är.

**Julbelysning** (`input_boolean.christmas_light` på): fönsterreglerna ovan gäller inte. Läget blir Tänd eller Släckt, så fönstret är tänt bara tillsammans med rumsbelysningen. Resolvern körs även när flaggan ändras. Synkautomationen tolkar ett ensamt tänt fönster som Släckt, inte Fönsterbelysning. Tänds fönstret manuellt när läget redan är Släckt förblir det tänt tills läget ändras.

Läge: Tänd om rumsbelysningen ska vara på, annars Fönsterbelysning om fönstret ska vara på, annars Släckt. Resolvern körs vid start, ändrad hemstatus, Borta i 1 min, ändrad spårning, temperatur över 18 eller under 17, luxpassager, ändrade gränser och 08:00 och 22:00.

"Uterumsbelysning synka läge med lamporna" uppdaterar läget när någon lampa har varit på eller av i 3 s, men tidigast 30 s efter senaste lägesbytet. LED och fotogenlampa går via Tellstick, som sänder ett kommando i taget, så lägena släpar efter; utan väntan tolkas eftersläpningen som en manuell ändring och lamporna börjar blinka. Om lamporna visar Tänd och någon av de tre är släckt körs båda tändskripten så att alla tre lampor är på.

### SRS-L-SP-01 Spabad (FRS-L-SP-01–02)

`script.spabad_set_correct_mode` (`input_select.light_outside`):

| Nr | Villkor | Läge |
|---|---|---|
| 1 | Sover | Släckt |
| 2 | Spårning inte home | Släckt |
| 3 | Efter 22:00 och arbetsdag i morgon | Släckt |
| 4 | 12:00–21:45 och lux < `ljusstyrka_5` och inte arbetsdag i morgon | Tänd |
| 5 | Annars | (aktuellt) |

Tänd = `light.spabad_v/m/h` på 40 %. Resolvern körs vid start, lux under 5, 22:00, Sover, ändrad spårning och ändrad arbetsdagssensor.

### SRS-L-FA-01 Fasad (FRS-L-FA-01–04)

`script.facade_set_correct_mode`. Ljust = lux > `ljusstyrka_60`, mörkt = lux < `ljusstyrka_40`, inte för ljust = lux < `ljusstyrka_60`. Person = cam8, cam9 eller cam10.

| Nr | Villkor | Läge |
|---|---|---|
| 1 | Ljust | Släckt |
| 2 | Person och inte för ljust | Person upptäckt |
| 3 | Sover och inte för ljust | Natt |
| 4 | Mörkt | Morgon/Kväll |
| 5 | Aktuellt läge är Person upptäckt och ingen person | Morgon/Kväll |
| 6 | Annars | (aktuellt) |

| Läge | Friggebod | Förråd | Tvättstuga | Entré |
|---|---|---|---|---|
| Morgon/Kväll | 60 % | 60 % | 80 % | 100 % |
| Natt | av | 45 % | 65 % | av |
| Person upptäckt | fullt (`fasadbelysning_max`) | | | |
| Släckt | av | av | av | av |

Resolvern körs vid start, lux över 60 eller under 40 i 2 min, ändrad hemstatus, person på och person borta i 30 s.

## 9. Gemensamt

### SRS-L-GE-01 Automatikflaggor (FRS-L-ALL-02, FRS-L-ALL-04)

| Område | Flagga | Läge (`input_select`) |
|---|---|---|
| Inne | `lights_auto_inne` | `light_inside` |
| Kök | `lights_auto_kok` (via `kitchen_light_mode`) | `light_kitchen` |
| Badrum | `lights_auto_badrum` | `light_bathroom` |
| Hall | `lights_auto_halltak` | `light_hall` |
| Trädgård | `lights_auto_tradgard` | `light_garden` |
| Uterum | `lights_auto_uterum` | `light_uterum` |
| Spabad | `lights_auto_spabad` | `light_outside` |
| Fasad | `lights_auto_fasad` | `facade_lights` |

Flaggorna (utom köket) har `initial: on`. Varje resolver har en starttrigger.

### SRS-L-GE-02 Återställ alla (FRS-L-ALL-05)

`script.lights_set_correct_modes` startar alla åtta `*_set_correct_mode`. Skripten körs oavsett automatikflagga.

### SRS-L-GE-03 Diagnostik (FRS-L-ALL-07)

`sensor.lights_debug_<område>` visar önskat och aktuellt läge, vilka villkor som är sanna och attributet `reality_status`. `sensor.diagnostics_lights_health` blir `Fel` när en övervakad lampa (utan avstängd övervakning, `input_boolean.monitor_light_*`) eller en debugsensor är otillgänglig, `Varning` när någon `reality_status` innehåller "Avvikelse:", annars `OK`.

### SRS-L-GE-04 Media av vid Sover (FRS-L-ALL-10)

När hemstatus blir Sover: `remote.harmony_hub` av, 15 s paus, sedan stereo, TV och subbas av.

### SRS-L-GE-05 Dashboard (FRS-L-ALL-01)

`ui-lights.yaml` laddas som `lovelace-lights`. Flikar: Översikt, Rum & Grupper, Automationer, Skript & Scener, Diagnostik & Varför.

### SRS-L-GE-06 Tillförlitliga ljuskommandon (FRS-L-KV-02, FRS-L-KV-05)

De flesta lampor går via DIRIGERA (`homekit_controller`). När bryggan tillfälligt tappar anslutningen ger anropet `AccessoryDisconnectedError`. Det är ett oväntat fel, så `continue_on_error` fångar det inte och hela skriptet avbryts.

| Skript | Läge | Gör |
|---|---|---|
| `reliable_power_worker` | `parallel` | Gör ett anrop (`command`, `targets`, `payload`). Startas fristående med `script.turn_on`, så ett fel stoppar bara den körningen. |
| `reliable_power_command` | `parallel` | Startar arbetaren, väntar upp till 8 s på att alla mål (ljusgrupper expanderas) har rätt läge och gör om vid behov, som standard 4 försök. Misslyckas det: varning i loggen (`custom.reliable_power_command`) och en notis ("Ljus svarade inte"). Kastar aldrig fel själv. |

Fält: `command` (`light.turn_on/off`, `switch.turn_on/off`), `targets` (entitet eller lista), `data` (valfritt), `attempts` (valfritt).

- Kontrollen gäller bara av/på. En ändrad ljusstyrka på en lampa som redan är tänd kontrolleras inte.
- Mål som är `unavailable` eller `unknown` räknas inte (de kan inte styras ändå).
- Anroparen väntar på `reliable_power_command`. Stoppas eller startas anroparen om avbryts också omförsöken, så en gammal släckning kan inte slåss med en ny tändning.
- Skript med flera kommandon kör dem i ett `parallel`-block.

### SRS-L-GE-07 Lägen för automationer och skript (FRS-L-KV-04)

| Typ | Läge | Varför |
|---|---|---|
| Lägesautomationer (alla åtta områden) | `restart` | Med `single` slängdes en ändring som kom medan föregående körning pågick ("Already running"), och lamporna blev kvar i det gamla läget (AVV-L-12). |
| Innebelysning resolver, Köksbelysning resolver | `restart` | Senaste indata ska avgöra. |
| Scenskript som går via `reliable_power_command`, `inside_lights_off` | `restart` | Ett nytt anrop ersätter det pågående. `inside_lights_off` anropas både av lägesautomationen och av godnatt. |

## 10. Icke-funktionella krav

| ID | Krav | FRS |
|---|---|---|
| SRS-L-NF-01 | Varje belysningsfil ska laddas från `packages.yaml`. | – |
| SRS-L-NF-02 | Bara `*_set_correct_mode` (och för Inne den önskade sensorn) får räkna fram ett automatiskt läge. | FRS-L-ALL-03 |
| SRS-L-NF-03 | `*_set_correct_mode` skriver bara när önskat läge är giltigt och skiljer sig från aktuellt. | FRS-L-KV-01 |
| SRS-L-NF-04 | Scenskript med flera lampor går via `script.reliable_power_command`, så att en otillgänglig lampa eller en frånkopplad brygga inte stoppar resten. Undantag: AVV-L-14. | FRS-L-KV-02, FRS-L-KV-05 |
| SRS-L-NF-05 | Luxvärden läses med `float(none)` och jämförs bara när de är tal. | FRS-L-ALL-08 |
| SRS-L-NF-06 | Befintliga `id:` och entitets-ID ändras inte (se [docs/automations.md](../automations.md)). | – |
| SRS-L-NF-07 | Lägesautomationer har läge `restart` (SRS-L-GE-07). | FRS-L-KV-04 |

## 11. Kända avvikelser

| ID | Avvikelse | Krav | Förslag |
|---|---|---|---|
| AVV-L-01 | `daylights_on`, `daylights_on_morning` och `eveninglights_on` sätter hemstatus till Hemma. Att välja Dag, Förmiddag eller Kväll (även via knappen "Dagbelysning" eller när TV-ljusläget stängs av) ändrar därför hemstatus, vilket påverkar kamerornas larm och all annan belysning. | FRS-L-ALL-11 | Beslut i FL-01. Annars: ta bort raden ur skripten. |
| AVV-L-02 | **Rättad 2026-12-20** (egen gren för `delay_30s`; verifiera med L1 i TEST_L1). När köket blir tomt släcks 50 % och 100 % redan efter 30 s, inte efter 1 min. `delay_30s` med nivå 50/100 % matchar ingen gren och faller till standardgrenen, som kör `kitchen_set_correct_mode`. | FRS-L-KO-06 | Lägg till en gren för `delay_30s` som inte gör något när nivån inte är 25 %. |
| AVV-L-03 | **Rättad 2026-12-20** (tändtriggarna kräver numeriskt värde; verifiera med L1 i TEST_L1). Automationerna för utegivaren läser `sensor.ljusstyrka` med `int(0)`. När givaren blir otillgänglig räknas det som 0 lx och tändflaggorna slås på (köks-, morgon-, dag- och bortaljus). | FRS-L-ALL-08 | Kontrollera att värdet är ett tal, som köksgivarens automationer gör. |
| AVV-L-04 | "Hall släck belysning" kör `hall_set_correct_mode` utan att kontrollera `lights_auto_halltak`. Resolvern triggar dessutom redan på samma ändring. | FRS-L-ALL-02 | Ta bort automationen, eller lägg till villkoret. |
| AVV-L-05 | En manuellt dimmad halltaklampa ställs om till närmaste fasta nivå. | FRS-L-HA-04 | Bekräfta att det är önskat. |
| AVV-L-06 | **Rättad 2026-12-05** (ny regel 5 i SRS-L-FA-01, verifiera med L1-L-FA-03). Fasaden låg kvar i fullt ljus (Person upptäckt) efter att personen försvunnit om luxen var mellan 40 och 60. Bekräftad i drift samma dag före rättningen. | FRS-L-FA-02 | – |
| AVV-L-07 | "Facade Light option migration" hanterar lägena Tänd, Normal och Max, som inte finns bland alternativen längre. | – | Ta bort automationen. |
| AVV-L-08 | **Rättad 2026-12-20** (tändning kräver `off`, ny variabel `free_tomorrow`; släckningen efter 22:00 är oförändrad och kräver fortfarande `on`; verifiera med L1). Om `binary_sensor.workday_tomorrow` saknar värde räknas det som "inte arbetsdag", så spabadet kan tändas och lysa efter 22:00. | FRS-L-SP-02 | Kräv att sensorn har värdet `off` för att tända. |
| AVV-L-09 | Ljusflaggorna styrs av två givare, och den som senast passerade en gräns avgör. När köket är mörkt men det är ljust ute (eller tvärtom) kan flaggan hamna i ett läge som bara den ena givaren stödjer. | FRS-L-LUX-02 | Bestäm vilken givare som har företräde, eller kräv att båda är överens för att släcka. |
| AVV-L-10 | Automatikflaggorna har `initial: on`. En manuellt avstängd automatik slås på igen vid omstart. | FRS-L-ALL-02 | Beslut i FL-05. |
| AVV-L-11 | Gränsernas tillåtna intervall gör det möjligt att sätta en tändgräns över släckgränsen (t.ex. `inside_daylight_on` upp till 200, `inside_daylight_off` ner till 150). | FRS-L-LUX-01 | Täcks av L0-test; justera intervallen. |
| AVV-L-12 | **Rättad 2026-12-24** (regel 1 räknar zon 1–3, lägesautomationerna har `restart`; verifiera med L1-L-KO-04 och L1-L-GE-10). Köket visade 100 % fast lamporna var släckta. 2026-12-23 17:48:40: zon 3 blev på 0,09 s före zon 1, resolvern satte Släckt och sedan 100 %. "Köksbelysning" (`single`) höll på att släcka och slängde ändringen till 100 % ("Already running"). Lamporna förblev släckta tills läget ändrades manuellt 17 min senare. | FRS-L-KO-02, FRS-L-KV-04 | – |
| AVV-L-13 | **Rättad 2026-12-24** (SRS-L-GE-06; verifiera med L1-L-GE-09). Godnatt 2026-12-23 23:39 lämnade vardagsrum, hall, Louises rum, kökets fönster och julbelysningen tända. DIRIGERA var tillfälligt frånkopplad, `inside_lights_off` avbröts i första steget, och godnatts andra anrop slängdes (`single`). | FRS-L-KV-02, FRS-L-KV-05 | – |
| AVV-L-14 | Innebelysningens scenskript (Morgon, Dag, Kväll, Natt, Borta, Fönster, Arbete och julvarianterna) samt badrummets och hallens skript anropar lamporna direkt. Om DIRIGERA tappar anslutningen avbryts resten av scenen, och scenen kan bli halvtänd. På kvällen fångas det av `goodnight_verify` (närvaro SRS-N-HS-02). | FRS-L-KV-02, FRS-L-KV-05 | Låt scenskripten gå via `reliable_power_command`. |
