# SRS – Frigate och kameror

| | |
|---|---|
| Version | 0.1 (utkast) |
| Datum | 2026-11-30 |
| Grundas på | [FRS.md](FRS.md) |
| Konfiguration | branch `b11`, commit `412039d1` |

## 1. Filer

| Fil | Innehåll |
|---|---|
| [frigate_sensors.yaml](../../packages/frigate/frigate_sensors.yaml) | Summasensorer och på/av-sensorer |
| [frigate_person_detected.yaml](../../packages/frigate/frigate_person_detected.yaml) | Personnotiser, strålkastare, radio, blink |
| [frigate_animal_detected.yaml](../../packages/frigate/frigate_animal_detected.yaml) | Djurnotis, strålkastare, radio, testautomationer, återställningsskript, debugsensor |
| [frigate_intruder_alarm.yaml](../../packages/frigate/frigate_intruder_alarm.yaml) | Sirener, räknare, failsafe |
| [frigate_alerts_when_away.yaml](../../packages/frigate/frigate_alerts_when_away.yaml), [nollstall_frigate_alerts_when_away.yaml](../../packages/frigate/nollstall_frigate_alerts_when_away.yaml) | Räkning av Frigate-larm |
| [frigate_face_detection.yaml](../../packages/frigate/frigate_face_detection.yaml) | MQTT-sensorer för ansikten |
| [frigate_media.yaml](../../packages/frigate/frigate_media.yaml) | Radering av media och databas |
| [diagnostics.yaml](../../packages/frigate/diagnostics.yaml) | Diagnossensorer |
| [frigate_detection_score.yaml](../../packages/frigate/frigate_detection_score.yaml) | Poängsensorer per kamera från MQTT `frigate/events` |
| [frigate_health.yaml](../../packages/frigate/frigate_health.yaml) | Hälsoövervakning: REST-sensorer mot Frigates `/api/stats`, hälsosensorer, sju notisautomationer |
| [ui-camera.yaml](../../ui-camera.yaml) | `/lovelace-camera` |

## 2. Gränssnitt

| Entitet | Källa |
|---|---|
| `sensor.cam{5,6,8,9,10}_{person,all,bear,cat,dog,horse,sheep}_count`, `binary_sensor.cam{8,9,10,5,6}_person_occupancy` | Frigate-integrationen |
| MQTT `frigate/reviews`, `frigate/tracked_object_update` | Frigate |
| `camera.kamera5_snapshots_clear`, `camera.kamera6_snapshots_clear`, `camera.kamera{8,9,10}_hog_klarhet` | Ögonblicksbilder |
| `light.stralkastare_husgavel`, `light.kamera{5,6,8,9,10}_stralkastare` | Strålkastare |
| `siren.kamera{5,6,8,9,10}_siren`, `number.kamera{5,6,8,9,10}_volym` | Reolink |
| `switch.tradack_radio` | Radio på altanen |
| `counter.frigate_alerts_sover`, `counter.frigate_alerts_nar_ingen_ar_hemma`, `input_button.nollstall_frigate_alerts_nar_ingen_ar_hemma` | Skapade i gränssnittet, inte i YAML |
| `input_select.home_status`, `sensor.ljusstyrka`, `input_number.ljusstyrka_40` | Närvaro, belysning |
| `notify.mobile_app_sm_a528b` | Notiser |

## 3. Detektering

### SRS-K-DE-01 Summor (FRS-K-DE-01, FRS-K-DE-02)

| Sensor | Summa av |
|---|---|
| `sensor.cams_all_count` | cam5, 6, 8, 9, 10 `all_count` |
| `sensor.cams_all_backside_count` | cam5, 6, 8 |
| `sensor.cams_all_frontside_count` | cam9, 10 |
| `sensor.cams_person_count` / `_backside_` / `_backside_north_` / `_frontside_` | personer: alla / 5+6+8 / 5+6 / 9+10 |
| `sensor.cam<N>_animal_count` | björn + katt + hund + häst + får |
| `sensor.cams_animal_count` / `_backside_` / `_frontside_` | djur: alla / 5+6+8 / 9+10 |

Varje summa har `binary_sensor.<namn>_active` = summa > 0. Saknade värden räknas som 0.

### SRS-K-DE-02 Ansikten (FRS-K-DE-03)

MQTT-sensorerna `sensor.frigate_face_name/camera/score/timestamp` läser `frigate/tracked_object_update` när `type == 'face'`, annars `unknown`. Alltså visar de `unknown` så fort ett annat objekt uppdateras (AVV-K-08).

## 4. Notiser

### SRS-K-NO-01 Direkt (FRS-K-NO-01, FRS-K-NO-02)

"Person Detection Notify Immediate" (`81119011564368`, `single`): `binary_sensor.cams_person_active` → on, och (Sover) eller (Borta och cam5 eller cam6 har en person). Bild från första kamera med person i ordningen cam5, 6, 10, 8, 9, sparas som `/media/Away/person_<cam>_latest.jpg`.

### SRS-K-NO-02 Fördröjd (FRS-K-NO-03)

"Person Detection Notify Delayed" (`81119011564369`, `parallel`, max 5): samma utlösare; Borta och inga personer på cam5/cam6. Tar bild direkt (cam10, 8, 9), väntar 3 min, kontrollerar igen och skickar notis med tiden för detekteringen.

### SRS-K-NO-03 Djur (FRS-K-NO-04)

"Animal Detection Notify" (`81119011564329`): `binary_sensor.cams_animal_backside_active` → on och (20–08 eller Borta eller lux < 10). Bild från cam5, 6 eller 8. Meddelande per kamera med djurslag och lux.

### SRS-K-NO-04 Larmräkning (FRS-K-NO-05)

MQTT `frigate/reviews` med `severity: alert` (ny, eller uppgraderad till alert). Sover: `counter.frigate_alerts_sover` +1. Borta: vänta 3 min, fortfarande Borta: `counter.frigate_alerts_nar_ingen_ar_hemma` +1. Knappen nollställer båda.

## 5. Strålkastare och radio

| Automation | Utlösare | Tänd | Släck |
|---|---|---|---|
| Person Motion Light Control (`1416857464124`) | Person bak norr, mörker 2 min | Person + lux < `ljusstyrka_40`, efter 2 s: kamera 5 och 6; husgavel om Borta/Sover | 10 s utan person: alla tre |
| Cam9 Person Spotlight Low Light | cam9 person, mörker, start | Person + lux < 40 | 10 s utan person |
| Cam8 / Cam10 Person Spotlight Borta Sover | person, mörker, hemstatus, start | Person + lux < 40 + Borta/Sover | 10 s utan person, eller hemstatus inte Borta/Sover |
| Animal Motion Light Control (`1416857464346`) | Djur bak | Djur + (20–08 eller lux < 10), efter 2 s: husgavel, kamera 5, 6, 8 | 15 s utan djur |
| Animal Motion Radio Control Backside (`1416857464463`) | Djur bak | Djur + lux < 10, efter 10 s fortfarande djur | 20 s utan djur |
| Person Motion Radio Control Backside (`1416857464123`) | Person bak norr | Person + lux < 10, efter 2 s | 20 s utan person. `initial_state: false` |
| Turn Off Deck Light After 10 Minutes | Djur bak på i 10 min | – | Radion av |
| Test Motion Light/Radio Control | Valfri detektering bak | Utan villkor | 10 s / 30 s. Ska vara avstängda |
| Blink Light Person Detected | Person (alla) | Blinkar sovrum, hall, vardagsrum 6 gånger | Stänger sedan av sig själv |

`script.reset_animal_detection` stänger av djurautomationerna, släcker radio och strålkastare, väntar 30 s och slår på de automationer som var på.

## 6. Inbrottslarm

### SRS-K-IN-01 Siren (FRS-K-IN-01–03)

| Kamera | Utlösare | Villkor | Siren | Volym |
|---|---|---|---|---|
| cam5, cam6 | `binary_sensor.cam<N>_person_occupancy` → on | Sover/Borta, räknare < 2, > 20 s sedan förra | 5 s | 80 |
| cam9 | samma | samma | 2 s | 20 |

Volymen sätts först, sedan siren på, paus, siren av, volym 0, räknare +1, senaste tid sparas, notis. Räknarna `counter.intruder_alarm_cam<N>_daily_count` nollställs 00:00 och har `initial: 0`.

### SRS-K-IN-02 Failsafe (FRS-K-IN-04, FRS-K-KV-01)

Om siren är på i 6 s (cam9: 4 s): siren av, volym 0, notis.

### SRS-K-IN-03 Start (FRS-K-IN-05)

Vid start: alla fem sirener av, sedan alla volymer 0.

### SRS-K-IN-04 Återanslutning (FRS-K-IN-06)

Automationen `cam_siren_reset_on_reconnect`: när `siren.kamera{5,6,8,9,10}_siren` eller `number.kamera{5,6,8,9,10}_volym` går från unavailable väntas tills båda är tillgängliga (max 30 s), sedan siren av och volym 0.

## 7. Media (FRS-K-ME-01)

`script.delete_frigate_media_files`: stoppa tillägget `ccab4aaf_frigate`, `rm -rf` av `/media/frigate/{clips,exports,recordings}/*`, ta bort `/config/frigate.db*`, starta tillägget. Ingen bekräftelse i skriptet.

### SRS-K-DE-03 Detekteringspoäng (FRS-K-DE-04)

Triggerbaserade mallsensorer i `frigate_detection_score.yaml` lyssnar på `frigate/events`. `sensor.frigate_score_camX_person` och `sensor.frigate_score_camX_animal` (X = 5, 6, 8, 9, 10) får `after.score × 100` (avrundat) vid new/update för rätt kamera och etikett, 0 vid `end`, och behåller annars sitt värde (start 0). Djur: björn, fågel, katt, ko, hund, häst, får. Graferna ligger i `ui-camera.yaml`, flik Media & Statistik. Poängen är Frigates modellpoäng, inte en sannolikhet.

## 8. Diagnostik (FRS-K-DI-01)

| Sensor | Tillstånd |
|---|---|
| `sensor.diagnostics_frigate_security` | Person upptäckt / Djur upptäckt / Ingen aktiv detektering |
| `sensor.diagnostics_backside_floodlights` | Tänd / Delvis otillgänglig / Släckt |
| `sensor.diagnostics_frontside_floodlights` | samma för kamera 9 och 10 |
| `sensor.diagnostics_intruder_alarm` | Aktivt larm / Beredd (bara cam5 och cam6) |
| `sensor.frigate_debug_animal_backside` | Radio och strålkastare med regler |

## 8b. Hälsoövervakning (FRS-K-HA-01–06)

**Källor.** REST-sensorerna hämtar `http://192.168.1.9:5000/api/stats` var 60:e sekund (`timeout` 10 s). Integrationen visar inte `connection_quality`, stalls och omkopplingar, därför hämtas de direkt. fps, hoppade bildrutor, inferenstid och status kommer från Frigate-integrationens entiteter.

| Entitet | Innehåll |
|---|---|
| `sensor.frigate_camX_connection_quality` | excellent / fair / poor / unusable (X = 5, 6, 8, 9, 10) |
| `sensor.frigate_camX_stalls_last_hour`, `..._reconnects_last_hour` | antal senaste timmen |
| `sensor.frigate_uptime_seconds`, `sensor.frigate_recordings_free_percent` | uppetid och ledigt utrymme |
| `sensor.frigate_health_camX` | **Fel**: fps otillgänglig eller under 3, eller kvalitet unusable. **Varning**: kvalitet poor, `skipped_fps` över 0 eller fler än 3 stalls/omkopplingar. Annars OK |
| `sensor.diagnostics_frigate_health` | **Fel**: status otillgänglig eller någon kamera Fel. **Varning**: någon kamera Varning, inferenstid över 25 ms eller under 10 % ledigt utrymme. Annars OK |

**Automationer** (alla via `notify.mobile_app_sm_a528b`, villkor: `input_boolean.frigate_health_alerts` = on):

| ID | Utlöser | Per kamera avstängning |
|---|---|---|
| `frigate_health_camera_fps_low` | `camX_camera_fps` under 3 i 2 min | ja |
| `frigate_health_detector_overload` | inferenstid över 25 ms i 5 min, eller `camX_skipped_fps` över 0 i 5 min | nej |
| `frigate_health_frigate_down` | `sensor.frigate_status` unavailable/unknown i 3 min; återställningsnotis när status är tillbaka i 2 min (bara om `input_boolean.frigate_down_notified` visar att nere-notisen skickats) | nej |
| `frigate_health_restart_count` | räknar `sensor.frigate_status` running → unavailable i `counter.frigate_restarts_today`; en notis när värdet går över 3; nollställs 00:00. Räkningen sker även när huvudbrytaren är av | nej |
| `frigate_health_unstable_link` | stalls eller omkopplingar över 3 per timme | ja |
| `frigate_health_camera_blind` | 09:00: `last_changed` för `camX_person_occupancy` minst 7 dygn gammalt | nej |
| `frigate_health_daily_summary` | 08:00 | nej |

Per kamera avstängning betyder att `input_boolean.monitor_node_kamera_X` måste vara on. `camera_blind` baseras på `last_changed`, som nollställs när Home Assistant startar om, så varningen kan dröja upp till 7 dygn efter en omstart.

## 9. Kända avvikelser

| ID | Avvikelse | Krav | Förslag |
|---|---|---|---|
| AVV-K-01 | Diagnostikens regeltexter stämmer inte med automationerna: de anger lux under 10 för personstrålkastare (verkligt: `ljusstyrka_40`, standard 40), släckning efter 15 s (verkligt 10 s), att cam9 kräver Borta/Sover (verkligt: inget hemstatusvillkor), och att djurradion tänds på "natt eller lux under 10" (verkligt: lux under 10 krävs alltid). | FRS-K-DI-01 | Uppdatera texterna. |
| AVV-K-02 | `sensor.diagnostics_intruder_alarm` övervakar inte cam9:s siren. | FRS-K-DI-01 | Lägg till cam9. |
| AVV-K-03 | `script.reset_animal_detection` och debugsensorn refererar till `automation.animal_motion_radio_on` och `automation.blink_light_when_detcection_cam_5`. Aliasen i YAML ger andra entitets-ID om de inte har döpts om i registret. | FRS-K-LJ-06 | Kontrollera med L0-K-05; rätta ID:n. |
| AVV-K-04 | Räknarna för inbrottslarm har `initial: 0` och nollställs vid omstart, så gränsen 2 per dygn kan kringgås av en omstart. | FRS-K-IN-03 | Ta bort `initial`. Beslut i FK-01. |
| AVV-K-05 | Om testautomationerna är på styr de strålkastare och radio utan villkor och konkurrerar med de riktiga automationerna. | FRS-K-KV-03 | Övervakas av automationsavvikelser i systemdiagnostiken; överväg att ta bort dem. |
| AVV-K-06 | Rubrikerna i person- och djurnotiserna innehåller citattecken som syns i notisen (`"..."` i ett `>`-block). | FRS-K-NO-01 | Ta bort citattecknen. |
| AVV-K-07 | Raderingsskriptet har ingen bekräftelse och kan startas av misstag från gränssnittet. | FRS-K-KV-02 | Lägg till bekräftelse på knappen. |
| AVV-K-10 | `sensor.frigate_status` har inte kontrollerats mot verkligt tillstånd; Frigate-nere-automationen reagerar därför på `unavailable` och `unknown`, inte på ett visst värde. Aliasen för de sju hälsoautomationerna ger entitets-ID:n som `automation.frigate_halsa_...`, vilka dashboarden antar och som ska kontrolleras (L0-K-08). | FRS-K-HA-02 | Kontrollera i Utvecklarverktyg → Tillstånd. |
| AVV-K-08 | Ansiktssensorerna visar `unknown` så fort Frigate skickar en uppdatering för ett annat objekt; senaste ansiktet sparas inte. | FRS-K-DE-03 | Låt sensorerna behålla sitt värde (`this.state`) när `type` inte är `face`. |
| AVV-K-09 | "Blink Light Person Detected" stänger av sig själv efter första körningen och gäller alla kameror oavsett hemstatus. Den står på listan över automationer som ska vara av. | – | Beslut i FK-03. |
| AVV-K-11 | Frigate startar om upprepade gånger, även nattetid (26 avbrott på 15–22 s mellan 2026-12-06 14:50 och 2026-12-07 20:50, bekräftat med nollställd uppetid). `binary_sensor.cam5_motion` visar 17–31 avbrott per dag sedan 2026-11-30 (inkluderar även andra orsaker, t.ex. HA-omstarter), så felet fanns troligen före hälsoövervakningen. Inget HA-anrop föregår omstarterna. Orsaken är inte fastställd. Kvarstår efter uppdatering till 0.18.4 (2026-12-07 21:10): 24 avbrott på 33 timmar, med 1–6 timmar mellan de flesta. Frigate-loggen 2026-12-09 05:40 visar ett stopp i systemet: cam8 ffmpeg avslutades inte på 30 s, över 1 100 varningar om att inspelningscachen inte hinner med för cam9 och cam10. Kamera 9 föll samma natt ihop kl. 03:15 (0 fps, 7 omkopplingar) och Frigate startade om 03:53. Supervisor-loggen 2026-12-08 14:26 – 2026-12-09 06:20 visar att samtliga 9 omstarter föregås av att en USB-enhet kopplas bort och direkt dyker upp igen på `/dev/bus/usb/002` (nytt enhetsnummer), 11–20 s före att Supervisor-watchdogen finner Frigate "failed" (SIGTERM, exit 143) och startar om. Tre USB-omkopplingar (17:39, 19:10, 03:24) gav ingen omstart. Troligaste orsak: Coral USB tappar anslutningen (ström, kabel, port eller störning). Enheten identifierad 2026-12-09: `18d1:9302` (Google, Coral USB Accelerator efter initiering), på `0000:00:14.0` port `usb2/2-2`, alltså direkt på rotporten utan hubb. Själva frånkopplingarna är observerade; att de orsakar omstarterna är en slutsats av tidsmönstret. | – | Byt port/kabel, undvik hubb, flytta bort från Zigbee-/Bluetooth-dongel. Prova `power_mode` lägre än `max` för Coral i Frigates konfiguration. |
| AVV-K-12 | `frigate_health_frigate_down` skickar "Frigate fungerar igen" efter avbrott kortare än 3 minuter, utan att någon nere-notis skickats (26 av 31 hälsonotiser det första dygnet). Villkoret på `last_triggered` kontrollerar inte att nere-notisen gått. | FRS-K-HA-02 | Åtgärdad i koden 2026-12-07 (`input_boolean.frigate_down_notified`). Verifieras med L1-K-HA-03 och L1-K-HA-06. |
| AVV-K-13 | Korta omstarter går obemärkta förbi nere-notisen (tröskel 3 min), och hälsosensorerna växlar till Fel vid varje omstart. | FRS-K-HA-02 | Räknare och samlad notis införda 2026-12-07 (`frigate_health_restart_count`); verifieras med L1-K-HA-06. Hälsosensorerna växlar fortfarande till Fel. |
