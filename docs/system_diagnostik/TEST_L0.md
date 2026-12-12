# L0-test – System och diagnostik

**Statisk och logisk verifiering.** Förutsättningar som i [klimat L0](../klimat_ventilation/TEST_L0.md).

| | |
|---|---|
| Version | 0.1 (utkast) |
| Datum | 2026-11-30 |
| Verifierar | [SRS.md](SRS.md) |

## Testfall

### L0-S-01 Hela konfigurationen

| | |
|---|---|
| Verifierar | SRS 1 |
| Steg | 1. Utvecklarverktyg → YAML → Kontrollera konfiguration. 2. Läs Inställningar → System → Loggar efter omladdning. |
| Förväntat | Inga fel. Inga varningar om ogiltig konfiguration eller saknade entiteter från paketen. |

### L0-S-02 Alla paket laddas

| | |
|---|---|
| Verifierar | SRS 1 |
| Steg | Bash: `find packages -name '*.yaml' \| sed 's#^\./##' \| while read f; do grep -q "$f" packages.yaml \|\| echo "Ej laddad: $f"; done` |
| Förväntat | Bara `packages/ventilation/ventilation_tuning.yaml` (klimat AVV-05) och `packages/car.yaml` (AVV-S-11). |

### L0-S-03 Unika ID:n och referenser

| | |
|---|---|
| Steg | `py extra/ha_audit.py \| grep -v '\.ha_mcp'` och `py -3 extra/ha_condition_indent_audit.py` och `py -3 extra/ha_options_indent_audit.py` |
| Förväntat | 0 dubbla ID:n, inga saknade referenser utanför `.ha_mcp/backups/`, `Findings: none`. |

### L0-S-04 Spårare och enheter finns

| | |
|---|---|
| Verifierar | SRS 5 (AVV-S-04, AVV-S-05) |
| Steg | Klistra in mallen. |
| Förväntat | `Saknas: inga`, annars gäller AVV-S-04/05. |

```jinja
{% set ents = ['device_tracker.raspberry_pi_b_1_wire','device_tracker.raspberry_pi_3b_lux',
  'device_tracker.raspberry_pi_flightradar24','device_tracker.raspberry_flightradar24',
  'device_tracker.reolink_kamera_5_rlc_1224a','device_tracker.reolink_kamera_6_rlc_1224a','device_tracker.reolink_kamera_8_rlc_1224a',
  'device_tracker.reolink_kamera_9_rlc_1240a','device_tracker.reolink_kamera_10_rlc_1224a',
  'device_tracker.dns320','device_tracker.logitech_harmony_hub',
  'device_tracker.louises_a52s','device_tracker.ee_34_12_e0_64_4e','device_tracker.galaxy_a71','device_tracker.42_88_c9_e7_5e_3d',
  'binary_sensor.updater','binary_sensor.diskmaskin_lackage','sensor.installed_version','sensor.current_ha_version'] %}
{% set finns = states | map(attribute='entity_id') | list %}
Saknas: {{ ents | reject('in', finns) | list | join(', ') or 'inga' }}
```

### L0-S-05 Diagnostiken räknar rätt

| | |
|---|---|
| Verifierar | SRS 4, 6, 7 |
| Steg | Klistra in mallen. Den räknar om automationsavvikelser och jämför med sensorn, och visar alla delhälsor. |
| Förväntat | `OK` för avvikelseräkningen. Varje delhälsa som inte är OK har en förklaring i `active_issues`. |

```jinja
{% set expected_off = ['automation.test_motion_light_control','automation.test_motion_radio_control_backside',
  'automation.person_motion_light_control_frontside_test','automation.blink_light_person_detected',
  'automation.hassbian_startad','automation.hassbian_stoppad'] %}
{% set n = namespace(c=0) %}
{% for a in states.automation %}
  {% if (a.entity_id in expected_off) == (a.state == 'on') %}{% set n.c = n.c + 1 %}{% endif %}
{% endfor %}
{% set sens = states('sensor.diagnostics_automation_drift') %}
{{ 'OK ' if sens == 'OK' and n.c == 0 or ('(' ~ n.c ~ ')') in sens or sens == 'Avaktiverad' else 'FEL' }} Avvikelser: beräknat {{ n.c }}, sensor {{ sens }}
{% for e in ['sensor.diagnostics_system_health','sensor.diagnostics_climate_health','sensor.diagnostics_lights_health',
  'sensor.diagnostics_network_health','sensor.diagnostics_sensors_health','sensor.diagnostics_sensor_freshness',
  'sensor.diagnostics_ventilation','sensor.diagnostics_presence','sensor.diagnostics_frigate_security'] %}
{{ e }}: {{ states(e) }}
{%- endfor %}
Givare som inte är färska: {{ state_attr('sensor.diagnostics_sensor_freshness', 'stale_sensors') }}
Avläsningslarm på: {{ state_attr('sensor.diagnostics_system_health', 'active_reading_alarms') or 'inga' }}
```

### L0-S-06 Avläsningslarm stämmer med givarna

| | |
|---|---|
| Verifierar | SRS-S-GI-02 (AVV-S-01) |
| Steg | För varje flagga i raden `Avläsningslarm på` (L0-S-05): kontrollera om givaren har uppdaterats de senaste 2 h. |
| Förväntat | Flaggor som är på hör till givare som fortfarande inte rapporterar. Annars AVV-S-01. |

### L0-S-07 Dashboards

| | |
|---|---|
| Verifierar | SRS 1, FRS-S-UI-02 |
| Steg | Kör entitetskontrollen (klimat L0-08) för `ui-debug.yaml`, `ui-lovelace.yaml` och `ui-automations-v2.yaml`. |
| Förväntat | `Saknas: inga`. |

### L0-S-08 Inga hemligheter i klartext

| | |
|---|---|
| Verifierar | FRS-S-KV-03 |
| Steg | `grep -rnE "(password\|api_key\|token)\s*:\s*[^!{ ]" packages configuration.yaml \| grep -v "!secret"` (läser inte `secrets.yaml`) |
| Förväntat | Ingen utskrift. (Mallvariabler som `api_key` i `rest_command` som får sitt värde från `!secret` är OK.) |

### L0-S-09 Granskning

| | |
|---|---|
| Steg | Granska ändringar i diagnostiken mot automationerna de beskriver (FRS-S-KV-02). |
| Förväntat | Regeltexter och gränser stämmer. |

## Testprotokoll

### Körning 2026-11-30 (från repot)

| Test | Utfall | Kommentar |
|---|---|---|
| L0-S-02 | Känd avvikelse | `ventilation_tuning.yaml` och `car.yaml` laddas inte (klimat AVV-05, AVV-S-11). |
| L0-S-03 | OK | 0 dubbla ID:n. Villkorskontrollen: `Findings: none`. Kontrollen av `options:` flaggar bara den externa blueprinten `Blackshome/low-battery-notifications-and-actions.yaml` (giltig YAML, falsklarm) och `.ha_mcp/backups/`. |
| L0-S-08 | OK | Inga lösenord, nycklar eller tokens i klartext i paketen eller `configuration.yaml`. |
| L0-S-09 | Känd avvikelse | AVV-S-01 – AVV-S-11. |

### Mall

| Test | Utfall | Kommentar |
|---|---|---|
| L0-S-01 – 09 | | |

Branch/commit: ______ Datum: ______ Utförd av: ______
