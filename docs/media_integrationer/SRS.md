# SRS – Media, integrationer och notiser

| | |
|---|---|
| Version | 0.1 (utkast) |
| Datum | 2026-11-30 |
| Grundas på | [FRS.md](FRS.md) |
| Konfiguration | branch `b11`, commit `412039d1` |

## 1. Filer

| Fil | Innehåll |
|---|---|
| [packages/media/harmony_hub.yaml](../../packages/media/harmony_hub.yaml) | Harmony-skript, subbas, start av media, volymgräns, TV-bänk vid rörelse |
| [packages/sensors/template_sensors/template_harmony_hub.yaml](../../packages/sensors/template_sensors/template_harmony_hub.yaml) | `sensor.harmony_current`, `sensor.yamaha_volym` |
| [packages/wiim/wiim.yaml](../../packages/wiim/wiim.yaml) | WiiM-skript |
| [packages/media/google.yaml](../../packages/media/google.yaml) | Godnatt via `switch.ha_godnatt` |
| [packages/notifications/doorbell.yaml](../../packages/notifications/doorbell.yaml) | Ringklockor |
| [automations/oral_b_low_battery_flash.yaml](../../automations/oral_b_low_battery_flash.yaml) | Oral-B |
| [packages/integrations/volvo.yaml](../../packages/integrations/volvo.yaml) | Bilen startar/stannar |
| [packages/integrations/zwift.yaml](../../packages/integrations/zwift.yaml) | Apple TV i förrådet |
| [packages/integrations/rest_command.yaml](../../packages/integrations/rest_command.yaml) | Flacksta |
| [packages/integrations/mqtt.yaml](../../packages/integrations/mqtt.yaml) | MQTT-givare |
| [packages/integrations/media_player.yaml](../../packages/integrations/media_player.yaml) | Yamaha (adress från `secrets.yaml`) |
| [packages/integrations/tellstick.yaml](../../packages/integrations/tellstick.yaml), [tts.yaml](../../packages/integrations/tts.yaml) | Tellstick, talsyntes |

## 2. Media

### SRS-M-ME-01 Harmony-aktiviteter (FRS-M-ME-01)

| Skript | Aktivitet |
|---|---|
| `harmony_off` | `-1`, sedan `remote.turn_off` efter 5 s |
| `harmony_tv` | 31360159 (Watch TV) |
| `harmony_radio` | 31360209 (Listen to Radio) |
| `harmony_chromecast` | 31360285 |
| `harmony_spotify` | 31360307 |
| `harmony_chromecast_ultra` | 42811819 |
| `harmony_chromecast_ultra_listen` | 42812128 |

### SRS-M-ME-02 Start från avstängt (FRS-M-ME-02)

Sex automationer "Sätt på mediaspelare vid <aktivitet>": när `remote.harmony_hub` byter från PowerOff till aktiviteten och `switch.vardagsrum_stereobank` är av → stereobank och TV på, vänta 10 s (TV) eller 5 s, starta aktiviteten igen. Radio kör också `script.wiim_play_p3` (`https://edge1.sr.se/p3-aac-320`).

### SRS-M-ME-03 Subbas (FRS-M-ME-03)

| Automation | Villkor | Åtgärd |
|---|---|---|
| Stäng av subbas vid PowerOff | Aktivitet PowerOff, subbas på | Av |
| Sätt på subbas vid PowerOn | Aktivitet är någon av de sex | På |
| Sätt på subbas vid hög volym | `sensor.yamaha_volume_level` > 0,59, receiver på | På |
| Stäng av subbas vid låg volym | < 0,59, receiver på | Av |

### SRS-M-ME-04 Volymgräns (FRS-M-ME-04)

När `current_activity` ändras före 09:00 till en aktivitet: vänta upp till 30 s på att receivern är på; sätt volym 0,45 om den är högre. Stoppar med fel om receivern inte startar.

### SRS-M-ME-05 TV-bänk vid rörelse (FRS-M-ME-05)

`binary_sensor.lumi_lumi_sensor_motion_aq2_motion_4` → on och stereobank eller TV av → båda på. Inga villkor på tid eller hemstatus (AVV-M-02).

## 3. Ringklocka (FRS-M-RK-01 – 03)

"Ringklocka hantering" (`1735304100001`, `queued`, max 5):

| Trigger | Åtgärd |
|---|---|
| `switch.ringklocka_tvattstuga` → on | Switchen av; vänta 5 s; om spårning home: vitrinskåpet blinkar 2 gånger; bild från `camera.camera_10` till `/media/{Day,Night,Away}/` beroende på Hemma/Sover/Borta; notis med bild; vänta 10 s |
| `switch.ringklocka_hall` → on | Samma med `camera.camera_2` |
| Spårning → not_home | `switch.ringklocka` av |
| Spårning → home | `switch.ringklocka` på |

Jobba hemifrån har en egen blinkning vid ringklocka (närvaro SRS 5).

## 4. Övriga notiser

| Automation | Beteende |
|---|---|
| Oral-B low battery bathroom light alert | `sensor.io_series_6_7_8d94_battery` under 12/8/4: `light.tak_spottar` växlas 2 gånger (en blinkning). `..._583e_battery`: 4 gånger (två blinkningar). `queued`, max 10 |
| Bilen startar / Bilen stannar | `binary_sensor.aku93m_engine` on/off: notis, sedan stänger automationen av sig själv |

## 5. Integrationer

### SRS-M-ZW-01 Zwift (FRS-M-ZW-01)

| Automation | Utlösare | Åtgärd |
|---|---|---|
| Apple Tv i förråd startad | `sensor.apple_tv` → Online | `switch.forrad_elvarme` av, `switch.garage_avfuktare` på |
| Apple Tv i förråd stoppad | → Offline | Vänta 15 min; om `garage_varme_auto` av: avfuktaren av |

Förrådets blueprint har en egen paus på `sensor.apple_tv` (klimat SRS-BP-02).

### SRS-M-FL-01 Flacksta (FRS-M-FL-01)

`rest_command.send_hagaholm_ambient_temperature` och `_lux` gör POST till flacksta.com med JSON `{api_key, type, value}`; nyckeln kommer från `!secret flacksta_api_key`. Automationerna körs vid ändring och start, hoppar över saknade värden och om senaste sändning (`input_datetime.flacksta_ambient_*_last_sent`) var mindre än 60 s sedan, och väntar sedan 60 s (`single`, så ändringar under väntan tappas).

### SRS-M-MQ-01 MQTT (FRS-M-MQ-01)

Ämnen under `hassbian/`: `tsl2591/{lux_calibrated,lux_5,infrared,visible,full_spectrum}`, `lux_server/cpu_temp`, `1wire/{ute,vinden,uterum,sovrum,uteluft,avluft,tilluft,franluft}`. `lux_calibrated` blir `sensor.ljusstyrka_measured`, källan till `sensor.ljusstyrka` (belysning SRS-L-LUX-01). `1wire/ute` blir `sensor.ute`.

### SRS-M-TE-01 Tellstick, talsyntes, Yamaha

Tellstick: värd `core-tellstick`, portar 50800/50801, 3 upprepningar; plattformarna `switch`, `cover` och givarna i `sensor/sensor.yaml`. Talsyntes: `google_translate`. Yamaha: plattform `yamaha` med adress från `secrets.yaml`.

## 6. Kända avvikelser

| ID | Avvikelse | Krav | Förslag |
|---|---|---|---|
| AVV-M-01 | "Apple Tv i förråd startad" slår av förrådets element utanför blueprinten (dubbel styrning) och slår på garagets avfuktare, som garagets blueprint sedan måste låta gå minst 20 min. | FRS-M-KV-01 | Ta bort båda åtgärderna; blueprinten pausar förrådet. Se klimat AVV-11 och FM-01. |
| AVV-M-02 | Rörelse vid TV-bänken slår på TV-bänkens ström och TV:n dygnet runt och även när ingen är hemma. Samtidigt stänger närvarologiken av dem 15 s efter rörelse i köket (närvaro AVV-N-01). | FRS-M-KV-03 | Lägg till villkor på hemstatus Hemma. Beslut i FM-02. |
| AVV-M-03 | Hallens ringklocka tar bild från `camera.camera_2`, som kan vara en gammal kamera (nuvarande heter `camera.kamera*`). | FRS-M-RK-01 | Kontrollera med L0-M-03. |
| AVV-M-04 | Bilnotiserna stänger av sig själva efter första gången och räknas som avvikelse i systemdiagnostiken. | FRS-M-VO-01 | Beslut i FM-03. |
| AVV-M-05 | `sensor.yamaha_volym` har enheten % men värdet 0–1. | – | Multiplicera med 100 eller ta bort enheten. |
| AVV-M-06 | Flacksta-automationerna tappar ändringar under 60 s-väntan, så det senaste värdet skickas inte alltid. | FRS-M-FL-01 | Använd `mode: restart` med väntan före sändning, eller ett tidsmönster. |
| AVV-M-07 | MQTT-ämnena heter fortfarande `hassbian/...`. Fungerar, men namnet är missvisande. | – | Behåll; dokumenterat här. |
