# SRS – Närvaro och hemstatus

| | |
|---|---|
| Version | 0.2 (utkast) |
| Datum | 2026-12-24 |
| Grundas på | [FRS.md](FRS.md) |
| Konfiguration | branch `b12`, efter commit `b6439945` (ändringarna 2026-12-24) |

## 1. Filer

| Fil | Innehåll |
|---|---|
| [packages/helpers/input_selects.yaml](../../packages/helpers/input_selects.yaml) | `input_select.home_status` (Borta, Hemma, Sover), utan `initial` |
| [packages/presence/home_away.yaml](../../packages/presence/home_away.yaml) | "Hem borta status styrning" (`1735304100003`) |
| [packages/presence/person.yaml](../../packages/presence/person.yaml) | Personer och `group.persons` |
| [group/group.yaml](../../group/group.yaml) | `group.track_for_home_devices` |
| [packages/scripts/godnatt.yaml](../../packages/scripts/godnatt.yaml) | Godnatt-skripten |
| [packages/media/google.yaml](../../packages/media/google.yaml) | Godnatt via `switch.ha_godnatt` (röstassistent) |
| [packages/frigate/frigate_temp_presence.yaml](../../packages/frigate/frigate_temp_presence.yaml) | Tillfällig närvaro |
| [packages/helpers/input_booleans.yaml](../../packages/helpers/input_booleans.yaml), [input_datetimes.yaml](../../packages/helpers/input_datetimes.yaml) | `input_boolean.frigate_temp_presence`, `input_datetime.frigate_temp_presence_timeout` |
| [packages/presence/working_at_home.yaml](../../packages/presence/working_at_home.yaml) | Jobba hemifrån |
| [packages/presence/diagnostics.yaml](../../packages/presence/diagnostics.yaml) | `sensor.diagnostics_presence` |
| [custom_templates/home_status.jinja](../../custom_templates/home_status.jinja) | Tid sedan hemstatus ändrades |

## 2. Personer och grupper (FRS-N-HS-01, FRS-N-HS-02)

| Person | Spårare | `group.persons` | `group.track_for_home_devices` |
|---|---|---|---|
| Micke | `device_tracker.mikaels_a52s` | ja | ja |
| Annelie | `device_tracker.annelies_galaxy_a71` | ja | ja |
| Louise | `device_tracker.louises_a54` | ja | ja |
| Andreas | `device_tracker.62_57_81_af_f2_a1` | ja | ja |
| Herbert | `device_tracker.mobil_herbert`, `_2` | ja | nej |
| Margareta | `device_tracker.mobil_margareta` | ja | nej |
| Erik | `device_tracker.mobil_erik` | nej | ja |

En grupp är `home` när minst en medlem är hemma.

## 3. Hemstatus

### SRS-N-HS-01 Styrning (FRS-N-HS-01–03, FRS-N-HS-06)

Automation "Hem borta status styrning", `queued`, max 5.

| Trigger-id | Utlösare | Villkor | Åtgärd |
|---|---|---|---|
| `activate_away` | `group.track_for_home_devices` eller `group.persons` → not_home | – | Borta, Harmony av |
| `activate_home_on` | någon av grupperna → home | – | Hemma |
| `activate_home_on_motion` | `binary_sensor.kok_narvaro` → on | spårning home, 05–21, Sover | Hemma |

Efter valet körs **alltid**, för alla utlösare: vänta 15 s, stäng av `switch.vardagsrum_stereobank`, `_tv` och `_subbas` (AVV-N-01).

### SRS-N-HS-02 Godnatt (FRS-N-HS-04, FRS-N-HS-05, FRS-N-HS-09)

| Skript | Fördröjning | Extra |
|---|---|---|
| `goodnight`, `goodnight_all` | – | – |
| `goodnight_10_min`, `goodnight_all_10_min` | 10 min före allt | – |
| `goodnight_all_tv_10_min` | – | Harmony av efter 10 min |
| `button_goodnight` | – | Kör `goodnight_all` |

Alla: hemstatus Sover; `uterum_goodnight_off`; `light_inside`, `light_kitchen`, `light_garden`, `light_outside` = Släckt; `facade_lights` = Natt; därefter, parallellt, scenskripten för släckning (`inside_lights_off`, `kitchen_light_off`, `tradgards_belysning_off`, `outside_light_off`) och `fasadbelysning_night` som failsafe. Släckskripten går via `script.reliable_power_command` och gör omförsök om DIRIGERA tillfälligt är frånkopplad (belysning SRS-L-GE-06).

Sist startas `script.goodnight_verify` fristående (läge `restart`, blockerar inte godnatt). Efter 15 s släcker den, med omförsök, det som fortfarande är tänt i de zoner vars select står på Släckt: inne (`light.scenario_inne_dag`, `light.scenario_inne_dag_jul`), köket, trädgården och spabadet. En zon som resolvern redan har tänt igen med rätta, t.ex. köket på 25 % när någon går in där, lämnas orörd. Bakgrund: belysning AVV-L-13.

"Godnatt" (`6728860851847`): när `switch.ha_godnatt` slås på (röstassistent) körs `goodnight_all`, och efter 5 s slås switchen av.

När hemstatus blir Sover stänger "Media av vid Sover" (belysning SRS-L-GE-04) av Harmony, stereo, TV och subbas efter 15 s.

### SRS-N-HS-03 Andra som skriver hemstatus (FRS-N-HS-08)

| Var | Värde |
|---|---|
| Belysning: `daylights_on`, `daylights_on_morning`, `eveninglights_on` | Hemma (belysning AVV-L-01) |
| Tillfällig närvaro | Hemma / Borta (SRS-N-TP-01) |

## 4. Tillfällig närvaro

### SRS-N-TP-01 Aktivering (FRS-N-TP-01)

"Frigate Face Detection Triggers Temporary Presence" (`queued`, max 10). MQTT `frigate/tracked_object_update` med `type == 'face'`, hemstatus Borta, kamera cam8/9/10, namn (eller `sub_label`) micke eller annelie och score ≥ 0,95.

1. `counter.frigate_temp_presence_confirmation` +1.
2. Om `input_boolean.frigate_temp_presence` redan är på: logga och nollställ räknaren.
3. Annars, om räknaren ≥ 2: spara detekteringen i `input_text.frigate_temp_presence_detection`, logga, hemstatus Hemma, flaggan på, timeout = nu + 5 min, notis "Hemkomst Detekterad", nollställ räknaren.

### SRS-N-TP-02 Återgång (FRS-N-TP-02)

"Frigate Temporary Presence Timeout Revert" varje minut: flaggan på, timeout passerad och `group.track_for_home_devices` not_home → hemstatus Borta, flaggan av, räknaren 0, timeout 2000-01-01, notis.

Om en telefon har anslutit när timeouten passeras görs ingenting, och flaggan förblir på (AVV-N-02).

## 5. Jobba hemifrån (FRS-N-JH-01, FRS-N-JH-02)

Villkor för alla: `input_boolean.working_at_home` på och `binary_sensor.workday_today` på.

| Automation | Utlösare | Åtgärd |
|---|---|---|
| Tänd skrivbordsbelysning | `sensor.mickes_work_laptop` → Online | `light.louise_skrivbord` på |
| Tänd övrig belysning i rummet | samma | `light.louise_fonster`, `light.louise_golvlampa` på |
| Släck skrivbordsbelysning | → Offline | `light.louise_skrivbord` av |
| Blinka med lyset vid jobba hemifrån | `input_boolean.camera_light_control` på, ringklocka tvättstuga eller hall på; datorn Online | `script.flash_light` (skrivbord och vitrinskåp växlas 4 gånger) |

Automationerna saknar `id` (AVV-N-05).

## 6. Diagnostik (FRS-N-DI-01)

`sensor.diagnostics_presence` = hemstatus, med `reason` (tillfällig närvaro, Borta, Sover, någon hemma), grupperna, köksnärvaro och tillfällig närvaros timeout och räknare.

## 7. Kända avvikelser

| ID | Avvikelse | Krav | Förslag |
|---|---|---|---|
| AVV-N-01 | Stegen "vänta 15 s, stäng av stereo, TV och subbas" ligger efter `choose` och körs för **varje** utlösare: hemkomst och varje gång `binary_sensor.kok_narvaro` slår på, även när inga villkor är uppfyllda. Att gå in i köket stänger alltså av TV:n efter 15 s. | FRS-N-KV-01 | Flytta stegen in i grenen för Borta. Beslut i FN-02. |
| AVV-N-02 | `input_boolean.frigate_temp_presence` slås bara av vid timeout utan wifi. När telefonen hinner ansluta förblir flaggan på, och nästa gång någon kommer hem behandlas det som "redan aktivt" utan att hemstatus ändras. Funktionen fungerar alltså bara till första lyckade hemkomst. | FRS-N-TP-03 | Slå av flaggan när timeouten passeras oavsett wifi, eller när spårningen blir home. |
| AVV-N-03 | Borta sätts när **endera** gruppen blir not_home. De har olika medlemmar: när bara Herbert eller Margareta är hemma blir `track_for_home_devices` not_home och hemstatus Borta; när bara Erik är hemma kan `persons` göra detsamma. | FRS-N-HS-01, FRS-N-KV-02 | Beslut i FN-01; använd en grupp. |
| AVV-N-04 | `goodnight_all_tv_10_min` ska vänta 10 min med Harmony, men Sover stänger redan av media efter 15 s. | FRS-N-HS-04 | Undanta fördröjningen eller ta bort skriptet. |
| AVV-N-05 | Jobba hemifrån-automationerna saknar `id` och kan inte redigeras eller spåras i gränssnittet. | – | Lägg till `id`. |
| AVV-N-06 | Bekräftelseräknaren för ansikten nollställs inte om bara en detektering kommer. En enstaka detektering dagar senare räcker då för att sätta Hemma. | FRS-N-TP-01 | Kräv två detekteringar inom t.ex. 2 min. |
| AVV-N-07 | Statussensorerna i `template_system_info.yaml` använder andra spårare än `person.yaml` för Louise (`louises_a52s`), Andreas och Margareta. | FRS-N-DI-01 | Se [System AVV-S-05](../system_diagnostik/SRS.md). |
