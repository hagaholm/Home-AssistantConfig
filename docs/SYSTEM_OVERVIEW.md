# Home Assistant System Overview (Hagaholm)

This document is meant to be a **human-readable, GitHub-visible description** of the Home Assistant system in this repo: what it does, how it is structured, and where to find things.

- Audience: friends, visitors, future-you, and contributors.
- Scope: what’s represented in YAML in this repo (not your full HA UI state or device registries).
- Language: mainly Swedish (with some English where it helps).

> Privacy note
>
> This repo contains configuration patterns and sometimes device/entity names. Keep secrets in `secrets.yaml` (not committed) and be careful with IPs, usernames, camera paths, etc. before making the repo public.

---

## Table of contents

- 1. Quick summary
- 2. How the configuration loads
- 3. Repository layout
- 4. Core “modes”: Home/Away + scenes
- 5. Lighting system (the biggest subsystem)
- 6. Climate & temperature alarms
- 7. Ventilation (FTX)
- 8. Doorbell & camera snapshots
- 9. Media system (Harmony Hub)
- 10. Cameras & Frigate
- 11. System health and maintenance
- 12. Standards & quality gates
- 13. Where to add new features
- 14. Package inventory (index)

---

## 1) Quick summary

This Home Assistant setup is built around a few core goals:

1. **Reliable, predictable lighting** (indoor/outdoor, time-of-day scenes, presence-aware behavior, seasonal switching).
2. **Safety monitoring** (temperature alarms for important areas like fridge/freezer, garage, storage, etc.).
3. **Comfort automation** (ventilation control based on humidity/temperature).
4. **Convenient notifications** (doorbell events, critical alarms, status changes).
5. **Media control** (TV/radio/Chromecast/Spotify via Harmony).
6. **Camera AI events** (Frigate person/animal detection aggregation).

The entire repo uses a **packages-first** architecture so everything related to a topic lives together.

---

## 2) How the configuration loads

The main entrypoint is `configuration.yaml`:

- `homeassistant: packages: !include_dir_named packages` is the primary mechanism.
- Dashboards are YAML-mode dashboards referenced from `configuration.yaml`.
- Legacy include folders are still referenced:
  - `automation: !include_dir_merge_list automations/`
  - `script: !include_dir_merge_named script`

Those legacy folders are kept minimal/empty to avoid duplicate loading after migration to packages.

Key files:
- `configuration.yaml` – base + includes
- `customize.yaml` – entity customization
- `logging/` – recorder/logbook/logger
- `packages/` – the real system

---

## 3) Repository layout

Top level:

- `configuration.yaml` – minimal core config + includes
- `ui-lovelace.yaml`, `ui-camera.yaml`, `ui-automation.yaml`, `ui-ventilation.yaml` – dashboards
- `packages/` – everything grouped by domain/topic
- `automations/` and `script/` – legacy includes (kept minimal)
- `sensor/`, `group/`, `logging/` – smaller include trees
- `esphome/` – ESPHome device configs
- `custom_components/` – custom integrations
- `extra/` – helper scripts and docs (audits, templates)

---

## 4) Core “modes”: Home/Away + scenes

### Home status (central state)

The system uses a helper that acts as a “mode selector” for the household:

- `input_select.home_status` typically has modes like:
  - `Hemma` (active home)
  - `Sover` (home but calm/low activity)
  - `Borta` (away)

Presence detection is done via groups like:

- `group.track_for_home_devices` (device trackers)
- `group.persons` (person entities)

The home/away automation lives in `packages/presence/home_away.yaml` and does:

- Set home status based on group presence
- Allow motion-based “wake up” (e.g., kitchen presence) during daytime
- Turn off media when leaving

This mode is then referenced by many other automations (lighting, doorbell behavior, etc.).

---

## 5) Lighting system (the biggest subsystem)

Lighting is intentionally built as **state machines** + **scene scripts**.

For a concise package-by-package checklist (resolver + `*_set_correct_mode` + state machine + restore participation), see:

- `LIGHTS_PACKAGES_STRATEGY_REPORT.md`

### Key ideas

- Use `input_select` as a “desired scene” (source of truth).
- A resolver automation recalculates the correct option and updates the `input_select` via a `*_set_correct_mode` script.
- A state machine automation listens to `input_select` changes and calls the corresponding “effect” script.
- State machines (and the inside resolver) run in `mode: restart`, so a fast change of the `input_select` cancels the old effect and always ends in the latest mode. With `mode: single` the second change was dropped.
- Scene scripts that switch several lamps call `script.reliable_power_command` (`packages/scripts/lights/reliable.yaml`). It sends the command through a separate worker script, so an error such as a disconnected DIRIGERA does not stop the other lamps. It then waits for the actual on/off state and retries up to 4 times. If a lamp still does not respond, it writes a warning to the log and creates the persistent notification “Ljus svarade inte”.

### Indoor lighting

The core indoor lighting lives in `packages/lights/inside.yaml`.

Highlights:

- `input_select.light_inside` defines indoor lighting scene options (e.g. morning/day/evening/night/away/window).
- “State machine” automation `alias: Innebelysning` calls:
  - `script.morning_lights_on`, `script.daylights_on`, `script.eveninglights_on`, `script.night_light`, `script.away_lights_on`, `script.window_lights_on`, etc.
- Time-of-day automations set the scene based on `input_select.home_status`.

### Seasonal / Christmas mode

A global boolean toggles seasonal light groups:

- `input_boolean.christmas_light`

Dashboards also include conditional cards that show different entities depending on this boolean.

### Other lighting areas

Lighting is further grouped into separate files by area/topic (examples):

- `packages/lights/kitchen.yaml`
- `packages/lights/bathroom.yaml`
- `packages/lights/hall.yaml`
- `packages/lights/facade.yaml`
- `packages/lights/spabad.yaml`
- `packages/lights/garden.yaml`
- `packages/lights/outdoor_room.yaml`

There are also “infrastructure” files:

- `packages/lights/light_entities.yaml` – switch-as-light entities
- `packages/lights/light_groups_standard.yaml` – normal group definitions
- `packages/lights/light_groups_seasonal.yaml` – Christmas variants
- `packages/lights/scenes.yaml` – scene definitions (if used)

There is also a helper restore script for “fix it now” from the UI:

- `packages/lights/restore_all.yaml` – `script.lights_set_correct_modes` calls all `*_set_correct_mode` scripts

---

## 6) Climate & temperature alarms

Temperature monitoring and alerts are an important safety feature.

### Alarm package

Temperature alarms are consolidated into `packages/alerts/temperature.yaml`.

Typical behavior:

- Triggers for high/low temperature thresholds
- “for:” delays to avoid flapping
- Mobile notification via `notify.mobile_app_…`
- Guarded template triggers are used where sensors may be `unknown/unavailable` at startup

Covered zones include examples like:

- Förråd (storage)
- Friggebod
- Frys (freezer)
- Kyl (fridge)
- Uterum

### Climate packages

Some climate logic is in dedicated packages:

- `packages/climate/garage.yaml`
- `packages/climate/friggebod.yaml`
- `packages/climate/mold_risk_rooms.yaml`

These typically coordinate heaters, thresholds, and safe fallback behavior.

The mold-risk package adds percentage indicators for the bathroom, laundry room, and attic. It calculates each indicator from temperature and relative humidity using the shared `custom_templates/mold_risk.jinja` macro, and the values are shown in `ui-climate.yaml`. The percentage is a relative risk indicator, not a probability; the sensors are unavailable when their input readings are invalid.

---

## 7) Ventilation (FTX)

Ventilation control is a full subsystem.

- Main package: `packages/ventilation_system.yaml`
- Supporting scripts: `packages/ventilation/fan.yaml`
- Template sensors: `packages/template_ventilation_system.yaml`

Core behavior:

- Switches between normal and forced ventilation using a Shelly relay:
  - `switch.shelly1_c45bbe77099d`
- Uses humidity (bathroom) + temperature sensors to force high speed when needed
- Includes safety timers:
  - max timer (prevents forced mode forever)
  - stability timer (prevents rapid toggling)
- Diagnostic booleans track alarms and conditions

This is a good example of the repo’s “safety first” pattern: timers + explicit states + redundancy.

---

## 8) Doorbell & camera snapshots

Doorbell automation is in `packages/notifications/doorbell.yaml`.

What it does:

- Listens to doorbell switches (e.g. laundry/hall)
- Blinks a light as a local “chime” when people are home
- Takes camera snapshots to `/media/...` and sends a push notification with the image
- Behavior depends on `input_select.home_status` (day/night/away paths)

This ties together:

- Switches (doorbell input)
- Cameras
- `/media` storage
- Mobile app notifications

---

## 9) Media system (Harmony Hub)

Harmony control is in `packages/harmony_hub.yaml`.

It provides scripts like:

- `script.harmony_tv`
- `script.harmony_radio`
- `script.harmony_chromecast`
- `script.harmony_spotify`
- `script.harmony_off`

Automations also react to activity changes to manage related devices (like the subwoofer power).

Notes:

- Activity IDs are used (reliable, explicit)
- `mode: single` for scripts prevents collisions
- Delays are used to avoid IR conflicts

---

## 10) Cameras & Frigate

Frigate integration is represented via a set of package files under `packages/frigate/`, grouped by concern:

- Sammanställning: `frigate_sensors.yaml` – aggregates counts and creates “any camera active” binary sensors
- Detektion: `frigate_person_detected.yaml`, `frigate_animal_detected.yaml`, `frigate_face_detection.yaml`
- Media/lagring: `frigate_media.yaml`
- Närvaro: `frigate_temp_presence.yaml`
- Larm: `frigate_intruder_alarm.yaml`

The idea is to make “raw camera detections” easier to consume by:

- Creating summary counts (e.g. total persons detected across multiple cameras)
- Creating summary binary_sensors (e.g. any person active)

Some of these packages also include “reaction” automations (e.g. lighting + notifications) built on top of the summary sensors. Person- and animal-detection notifications use camera snapshots. Diagnostics: `sensor.frigate_debug_animal_backside` (see `ui-debug.yaml`) explains why the animal-triggered radio/floodlights are on or off.

These summary sensors can be used by dashboards, notifications, and other automations.

---

## 11) System health and maintenance

System monitoring lives in `packages/system/system_info.yaml`, `packages/system/diagnostics.yaml`, and `packages/system/diagnostic_controls.yaml`.

It includes:

- **Version & system sensors**: installed vs latest HA version, uptime, and update notifications.
- **Diagnostics & Reason engines**:
  - `sensor.diagnostics_system_health` – aggregated health state across all subsystems.
  - `sensor.diagnostics_lights_health` – tracks availability and reality alignment of monitored lights.
  - `sensor.diagnostics_sensor_freshness` & `sensor.diagnostics_sensors_health` – tracks missing/unavailable sensors and temperature/humidity/lux sensors with no report in over 60 minutes. Freshness uses the last reported event (`last_reported`), so an unchanged sensor value can still be fresh.
  - `sensor.diagnostics_network_health` – tracks camera and node availability.
  - `sensor.diagnostics_automation_drift` – verifies all automations match their expected operating state (detects accidentally disabled automations or rogue test scripts).
- **Per-Device Muting / Control**:
  - `input_boolean.monitor_sensor_*`, `input_boolean.monitor_light_*`, and `input_boolean.monitor_node_*` in `packages/system/diagnostic_controls.yaml` allow muting warnings for individual broken, seasonal, or unplugged lamps/devices without breaking the global system health status.

Logging is configured under `logging/`:

- `logging/recorder.yaml`
- `logging/logger.yaml`
- `logging/logbook.yaml`

---

## 12) Standards & quality gates

To keep the repo maintainable, there are a few “project rules”:

- Standards doc: `automations.md`
- Full canonical template: `extra/AUTOMATION_TEMPLATE.md`
- Contributing workflow: `CONTRIBUTING.md`
- Tools index: `extra/README.md`

There is also a repo audit script used to detect common configuration issues:

- `extra/ha_audit.py`

Typical checks include:

- Duplicate automation IDs
- Duplicate helper keys
- Missing/unknown references (best effort)
- Style/header consistency for package files

---

## 13) Where to add new features

Rule of thumb:

- If it’s a “topic” (lights, climate, ventilation, alerts, notifications): create/update a file under `packages/<domain>/`.
- Keep all related helpers + automations + scripts together in the same package file when practical.
- Preserve existing automation `id:` values when refactoring.

Examples:

- New temperature alarm → add to `packages/alerts/temperature.yaml`
- New room lighting behavior → add to `packages/lights/<room>.yaml` or to `packages/lights/inside.yaml` if it’s an indoor-scene feature
- New “push notification” behavior → `packages/notifications/<topic>.yaml`

---

## 14) Package inventory (index)

This is an index of what exists under `packages/`.

It is auto-generated to avoid documentation drift.
If you add/remove package files, refresh it with:

- `py extra/ha_docs_sync.py`

To validate in CI (or before committing) without modifying files:

- `py extra/ha_docs_sync.py --check`

<!-- AUTO:PACKAGE_INVENTORY_START -->

This section is auto-generated from the filesystem.
Run `py extra/ha_docs_sync.py` to refresh it.

### Top-level package files
- [packages/car.yaml](packages/car.yaml)

### Package folders
- **packages/alerts/**
  - [packages/alerts/devices_offline.yaml](packages/alerts/devices_offline.yaml)
  - [packages/alerts/temperature.yaml](packages/alerts/temperature.yaml)
- **packages/automations/**
  - [packages/automations/input_select_light_control.yaml](packages/automations/input_select_light_control.yaml)
- **packages/climate/**
  - [packages/climate/diagnostics.yaml](packages/climate/diagnostics.yaml)
  - [packages/climate/forrad.yaml](packages/climate/forrad.yaml)
  - [packages/climate/friggebod.yaml](packages/climate/friggebod.yaml)
  - [packages/climate/garage.yaml](packages/climate/garage.yaml)
  - [packages/climate/husvagn.yaml](packages/climate/husvagn.yaml)
  - [packages/climate/mold_risk_rooms.yaml](packages/climate/mold_risk_rooms.yaml)
  - [packages/climate/ute.yaml](packages/climate/ute.yaml)
  - [packages/climate/uterum.yaml](packages/climate/uterum.yaml)
- **packages/frigate/**
  - [packages/frigate/diagnostics.yaml](packages/frigate/diagnostics.yaml)
  - [packages/frigate/frigate_alerts_when_away.yaml](packages/frigate/frigate_alerts_when_away.yaml)
  - [packages/frigate/frigate_animal_detected.yaml](packages/frigate/frigate_animal_detected.yaml)
  - [packages/frigate/frigate_detection_score.yaml](packages/frigate/frigate_detection_score.yaml)
  - [packages/frigate/frigate_face_detection.yaml](packages/frigate/frigate_face_detection.yaml)
  - [packages/frigate/frigate_health.yaml](packages/frigate/frigate_health.yaml)
  - [packages/frigate/frigate_intruder_alarm.yaml](packages/frigate/frigate_intruder_alarm.yaml)
  - [packages/frigate/frigate_media.yaml](packages/frigate/frigate_media.yaml)
  - [packages/frigate/frigate_person_detected.yaml](packages/frigate/frigate_person_detected.yaml)
  - [packages/frigate/frigate_sensors.yaml](packages/frigate/frigate_sensors.yaml)
  - [packages/frigate/frigate_temp_presence.yaml](packages/frigate/frigate_temp_presence.yaml)
  - [packages/frigate/nollstall_frigate_alerts_when_away.yaml](packages/frigate/nollstall_frigate_alerts_when_away.yaml)
- **packages/helpers/**
  - [packages/helpers/input_booleans.yaml](packages/helpers/input_booleans.yaml)
  - [packages/helpers/input_datetimes.yaml](packages/helpers/input_datetimes.yaml)
  - [packages/helpers/input_selects.yaml](packages/helpers/input_selects.yaml)
- **packages/integrations/**
  - [packages/integrations/media_player.yaml](packages/integrations/media_player.yaml)
  - [packages/integrations/mqtt.yaml](packages/integrations/mqtt.yaml)
  - [packages/integrations/rest_command.yaml](packages/integrations/rest_command.yaml)
  - [packages/integrations/tellstick.yaml](packages/integrations/tellstick.yaml)
  - [packages/integrations/tts.yaml](packages/integrations/tts.yaml)
  - [packages/integrations/volvo.yaml](packages/integrations/volvo.yaml)
  - [packages/integrations/zwift.yaml](packages/integrations/zwift.yaml)
- **packages/lights/**
  - [packages/lights/bathroom.yaml](packages/lights/bathroom.yaml)
  - [packages/lights/debug.yaml](packages/lights/debug.yaml)
  - [packages/lights/facade.yaml](packages/lights/facade.yaml)
  - [packages/lights/garden.yaml](packages/lights/garden.yaml)
  - [packages/lights/hall.yaml](packages/lights/hall.yaml)
  - [packages/lights/helpers/bathroom.yaml](packages/lights/helpers/bathroom.yaml)
  - [packages/lights/helpers/facade.yaml](packages/lights/helpers/facade.yaml)
  - [packages/lights/helpers/garden.yaml](packages/lights/helpers/garden.yaml)
  - [packages/lights/helpers/hall.yaml](packages/lights/helpers/hall.yaml)
  - [packages/lights/helpers/inside.yaml](packages/lights/helpers/inside.yaml)
  - [packages/lights/helpers/kitchen.yaml](packages/lights/helpers/kitchen.yaml)
  - [packages/lights/helpers/outdoor_room.yaml](packages/lights/helpers/outdoor_room.yaml)
  - [packages/lights/helpers/spabad.yaml](packages/lights/helpers/spabad.yaml)
  - [packages/lights/inside.yaml](packages/lights/inside.yaml)
  - [packages/lights/kitchen.yaml](packages/lights/kitchen.yaml)
  - [packages/lights/light_entities.yaml](packages/lights/light_entities.yaml)
  - [packages/lights/light_groups_seasonal.yaml](packages/lights/light_groups_seasonal.yaml)
  - [packages/lights/light_groups_standard.yaml](packages/lights/light_groups_standard.yaml)
  - [packages/lights/outdoor_room.yaml](packages/lights/outdoor_room.yaml)
  - [packages/lights/restore_all.yaml](packages/lights/restore_all.yaml)
  - [packages/lights/scenes.yaml](packages/lights/scenes.yaml)
  - [packages/lights/spabad.yaml](packages/lights/spabad.yaml)
- **packages/media/**
  - [packages/media/google.yaml](packages/media/google.yaml)
  - [packages/media/harmony_hub.yaml](packages/media/harmony_hub.yaml)
- **packages/notifications/**
  - [packages/notifications/doorbell.yaml](packages/notifications/doorbell.yaml)
- **packages/presence/**
  - [packages/presence/diagnostics.yaml](packages/presence/diagnostics.yaml)
  - [packages/presence/home_away.yaml](packages/presence/home_away.yaml)
  - [packages/presence/person.yaml](packages/presence/person.yaml)
  - [packages/presence/working_at_home.yaml](packages/presence/working_at_home.yaml)
- **packages/scripts/**
  - [packages/scripts/godnatt.yaml](packages/scripts/godnatt.yaml)
  - [packages/scripts/lights/bathroom.yaml](packages/scripts/lights/bathroom.yaml)
  - [packages/scripts/lights/facade.yaml](packages/scripts/lights/facade.yaml)
  - [packages/scripts/lights/garden.yaml](packages/scripts/lights/garden.yaml)
  - [packages/scripts/lights/hall.yaml](packages/scripts/lights/hall.yaml)
  - [packages/scripts/lights/inside.yaml](packages/scripts/lights/inside.yaml)
  - [packages/scripts/lights/kitchen.yaml](packages/scripts/lights/kitchen.yaml)
  - [packages/scripts/lights/outdoor_room.yaml](packages/scripts/lights/outdoor_room.yaml)
  - [packages/scripts/lights/reliable.yaml](packages/scripts/lights/reliable.yaml)
  - [packages/scripts/lights/spabad.yaml](packages/scripts/lights/spabad.yaml)
- **packages/sensors/**
  - [packages/sensors/command_line_sensors.yaml](packages/sensors/command_line_sensors.yaml)
  - [packages/sensors/ljusstyrka_thresholds.yaml](packages/sensors/ljusstyrka_thresholds.yaml)
  - [packages/sensors/template_sensors/template_aqara_fp2_kitchen.yaml](packages/sensors/template_sensors/template_aqara_fp2_kitchen.yaml)
  - [packages/sensors/template_sensors/template_harmony_hub.yaml](packages/sensors/template_sensors/template_harmony_hub.yaml)
  - [packages/sensors/template_sensors/template_ljusstyrka.yaml](packages/sensors/template_sensors/template_ljusstyrka.yaml)
  - [packages/sensors/template_sensors/template_lumi_ht_agl02_hall_is_not_working.yaml](packages/sensors/template_sensors/template_lumi_ht_agl02_hall_is_not_working.yaml)
  - [packages/sensors/template_sensors/template_lumi_ht_agl02_livingroom.yaml](packages/sensors/template_sensors/template_lumi_ht_agl02_livingroom.yaml)
  - [packages/sensors/template_sensors/template_lumi_weather_bathroom.yaml](packages/sensors/template_sensors/template_lumi_weather_bathroom.yaml)
  - [packages/sensors/template_sensors/template_sensor_reading_missing.yaml](packages/sensors/template_sensors/template_sensor_reading_missing.yaml)
  - [packages/sensors/template_sensors/template_system_info.yaml](packages/sensors/template_sensors/template_system_info.yaml)
  - [packages/sensors/template_sensors/template_timmerflotte_temp_hmd_1_uterum.yaml](packages/sensors/template_sensors/template_timmerflotte_temp_hmd_1_uterum.yaml)
  - [packages/sensors/template_sensors/template_timmerflotte_temp_hmd_2_hall.yaml](packages/sensors/template_sensors/template_timmerflotte_temp_hmd_2_hall.yaml)
  - [packages/sensors/template_sensors/template_timmerflotte_temp_hmd_4_friggebod.yaml](packages/sensors/template_sensors/template_timmerflotte_temp_hmd_4_friggebod.yaml)
  - [packages/sensors/template_sensors/template_timmerflotte_temp_hmd_forrad.yaml](packages/sensors/template_sensors/template_timmerflotte_temp_hmd_forrad.yaml)
  - [packages/sensors/template_sensors/template_ventilation_system.yaml](packages/sensors/template_sensors/template_ventilation_system.yaml)
  - [packages/sensors/template_sensors/template_xiaomi_lumi_mgl01_hall.yaml](packages/sensors/template_sensors/template_xiaomi_lumi_mgl01_hall.yaml)
  - [packages/sensors/template_sensors/template_xiaomi_lumi_mgl01_livingroom.yaml](packages/sensors/template_sensors/template_xiaomi_lumi_mgl01_livingroom.yaml)
  - [packages/sensors/template_sensors/template_xiaomi_lumi_mgl01_louise_room_is_not_working.yaml](packages/sensors/template_sensors/template_xiaomi_lumi_mgl01_louise_room_is_not_working.yaml)
- **packages/system/**
  - [packages/system/diagnostic_controls.yaml](packages/system/diagnostic_controls.yaml)
  - [packages/system/diagnostics.yaml](packages/system/diagnostics.yaml)
  - [packages/system/diagnostik_regler.yaml](packages/system/diagnostik_regler.yaml)
  - [packages/system/sensor_reading_missing.yaml](packages/system/sensor_reading_missing.yaml)
  - [packages/system/system_info.yaml](packages/system/system_info.yaml)
  - [packages/system/ui_generator.yaml](packages/system/ui_generator.yaml)
- **packages/ventilation/**
  - [packages/ventilation/diagnostics.yaml](packages/ventilation/diagnostics.yaml)
  - [packages/ventilation/exhaust_air.yaml](packages/ventilation/exhaust_air.yaml)
  - [packages/ventilation/fan.yaml](packages/ventilation/fan.yaml)
  - [packages/ventilation/reserve_control.yaml](packages/ventilation/reserve_control.yaml)
  - [packages/ventilation/ventilation_system.yaml](packages/ventilation/ventilation_system.yaml)
  - [packages/ventilation/ventilation_tuning.yaml](packages/ventilation/ventilation_tuning.yaml)
- **packages/wiim/**
  - [packages/wiim/wiim.yaml](packages/wiim/wiim.yaml)

<!-- AUTO:PACKAGE_INVENTORY_END -->

---

## Appendix: “How to understand the system quickly” (suggested reading order)

## Diagram (main flows)

The diagram below is intentionally high-level. It shows the *core state* (`input_select.home_status`) and how it drives the biggest subsystems.

```mermaid
flowchart TD
  %% Core inputs
  P1[group.track_for_home_devices]
  P2[group.persons]
  M1[binary_sensor.kok_narvaro]

  %% Core mode
  HS[input_select.home_status\n(Hemma / Sover / Borta)]

  %% Presence automation
  AHA[packages/presence/home_away.yaml\nAutomation: Hem borta status styrning]

  %% Lighting state machine
  LI[input_select.light_inside\n(Scene selector)]
  ALI[packages/lights/inside.yaml\nState machine automation]
  SLI[Scripts\n(morning/day/evening/night/away/window)]
  LGT[Lights & groups\n(standard + seasonal)]
  XMAS[input_boolean.christmas_light]

  %% Doorbell
  DB[packages/notifications/doorbell.yaml\nDoorbell automation]
  CAM[Cameras\n(snapshot to /media)]
  PUSH[Mobile notifications\nnotify.mobile_app_*]

  %% Ventilation
  VFTX[packages/ventilation_system.yaml\nFTX control automations]
  FAN[packages/ventilation/fan.yaml\nScripts: normal/forced]
  RELAY[switch.shelly1_c45bbe77099d]

  %% Alerts
  TALT[packages/alerts/temperature.yaml\nTemperature alarms]
  TSENS[Temp/Humidity sensors\n(MQTT, Zigbee, etc.)]

  %% Media
  HARM[packages/harmony_hub.yaml\nHarmony scripts + automations]
  REMOTE[remote.harmony_hub]

  %% Relationships
  P1 --> AHA
  P2 --> AHA
  M1 --> AHA
  AHA --> HS

  HS -->|drives| LI
  LI --> ALI
  ALI --> SLI
  SLI --> LGT
  XMAS -->|selects| LGT

  HS -->|affects behavior| DB
  DB --> CAM
  DB --> PUSH

  TSENS --> VFTX
  VFTX --> FAN
  FAN --> RELAY

  TSENS --> TALT
  TALT --> PUSH

  HARM --> REMOTE
  HS -->|turn off when leaving| HARM
```

If someone is new to the repo, this order usually makes it click:

1. `configuration.yaml` (how things are included)
2. `automations.md` (rules and conventions)
3. `packages/presence/home_away.yaml` (what “home/away” means)
4. `packages/lights/inside.yaml` (the indoor state machine approach)
5. `packages/alerts/temperature.yaml` (how alerts are built)
6. `packages/ventilation_system.yaml` (largest non-light automation)
7. `packages/notifications/doorbell.yaml` (end-to-end event → snapshot → push)
8. `extra/README.md` (tooling, audits)

---

If you want, I can also generate a **diagram** (Mermaid) of the main flows (presence → home_status → lighting/media/doorbell) and embed it here.
