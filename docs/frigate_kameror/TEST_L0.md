# L0-test – Frigate och kameror

**Statisk och logisk verifiering.** Ingen siren, strålkastare eller notis utlöses. Förutsättningar och utfall som i [klimat L0](../klimat_ventilation/TEST_L0.md).

| | |
|---|---|
| Version | 0.1 (utkast) |
| Datum | 2026-11-30 |
| Verifierar | [SRS.md](SRS.md) |

## Testfall

### L0-K-01 Syntax, konfigurationskontroll och laddning

| | |
|---|---|
| Steg | 1. Utvecklarverktyg → YAML → Kontrollera konfiguration. 2. Bash: `for f in packages/frigate/*.yaml; do grep -q "$f" packages.yaml \|\| echo "Ej laddad: $f"; done` |
| Förväntat | Inga fel, ingen utskrift. |

### L0-K-02 Unika ID:n

| | |
|---|---|
| Steg | `py extra/ha_audit.py \| grep -v '\.ha_mcp'` |
| Förväntat | 0 dubbla ID:n, inga saknade referenser i `packages/frigate/`. |

### L0-K-03 Externa entiteter finns

| | |
|---|---|
| Steg | Klistra in mallen. |
| Förväntat | `Saknas: inga`. |

```jinja
{% set ents = [
  'binary_sensor.cam5_person_occupancy','binary_sensor.cam6_person_occupancy','binary_sensor.cam8_person_occupancy',
  'binary_sensor.cam9_person_occupancy','binary_sensor.cam10_person_occupancy',
  'sensor.cam5_person_count','sensor.cam6_person_count','sensor.cam8_person_count','sensor.cam9_person_count','sensor.cam10_person_count',
  'camera.kamera5_snapshots_clear','camera.kamera6_snapshots_clear','camera.kamera8_hog_klarhet','camera.kamera9_hog_klarhet','camera.kamera10_hog_klarhet',
  'light.stralkastare_husgavel','light.kamera5_stralkastare','light.kamera6_stralkastare','light.kamera8_stralkastare','light.kamera9_stralkastare','light.kamera10_stralkastare',
  'siren.kamera5_siren','siren.kamera6_siren','siren.kamera8_siren','siren.kamera9_siren','siren.kamera10_siren',
  'number.kamera5_volym','number.kamera6_volym','number.kamera8_volym','number.kamera9_volym','number.kamera10_volym',
  'switch.shellyoutdoorsg3_e4b063f3674c',
  'counter.frigate_alerts_sover','counter.frigate_alerts_nar_ingen_ar_hemma','input_button.nollstall_frigate_alerts_nar_ingen_ar_hemma'
] %}
{% set finns = states | map(attribute='entity_id') | list %}
Saknas: {{ ents | reject('in', finns) | list | join(', ') or 'inga' }}
Utan värde: {{ ents | select('in', finns) | reject('has_value') | list | join(', ') or 'inga' }}
```

### L0-K-04 Summorna stämmer

| | |
|---|---|
| Verifierar | SRS-K-DE-01 |
| Steg | Klistra in mallen. |
| Förväntat | Alla rader `OK`. |

```jinja
{% macro c(e) %}{{ states(e) | int(0) }}{% endmacro %}
{% set cams = ['cam5','cam6','cam8','cam9','cam10'] %}
{% set p = namespace(all=0, back=0, north=0, front=0, animal=0) %}
{% for k in cams %}
  {% set n = c('sensor.' ~ k ~ '_person_count') | int %}
  {% set p.all = p.all + n %}
  {% if k in ['cam5','cam6','cam8'] %}{% set p.back = p.back + n %}{% endif %}
  {% if k in ['cam5','cam6'] %}{% set p.north = p.north + n %}{% endif %}
  {% if k in ['cam9','cam10'] %}{% set p.front = p.front + n %}{% endif %}
  {% set p.animal = p.animal + c('sensor.' ~ k ~ '_animal_count') | int %}
{% endfor %}
{% set checks = [
  ('Personer totalt', p.all, 'sensor.cams_person_count'),
  ('Personer baksida', p.back, 'sensor.cams_person_backside_count'),
  ('Personer baksida norr', p.north, 'sensor.cams_person_backside_north_count'),
  ('Personer framsida', p.front, 'sensor.cams_person_frontside_count'),
  ('Djur totalt', p.animal, 'sensor.cams_animal_count'),
] %}
{% for namn, ber, e in checks %}
{{ 'OK ' if ber == c(e) | int else 'FEL' }} {{ namn }}: beräknat {{ ber }}, sensor {{ c(e) }}
{%- endfor %}
```

### L0-K-05 Automationer som skript och diagnostik refererar till finns

| | |
|---|---|
| Verifierar | AVV-K-03 |
| Steg | Klistra in mallen. |
| Förväntat | `Saknas: inga`. Annars gäller AVV-K-03. |

```jinja
{% set ents = ['automation.animal_motion_radio_on','automation.animal_motion_light_control','automation.animal_detection_notify',
  'automation.blink_light_when_detcection_cam_5','automation.person_motion_light_control','automation.person_motion_radio_control_backside',
  'automation.test_motion_light_control','automation.test_motion_radio_control_backside','automation.blink_light_person_detected'] %}
{% set finns = states | map(attribute='entity_id') | list %}
Saknas: {{ ents | reject('in', finns) | list | join(', ') or 'inga' }}
Testautomationer på: {{ ['automation.test_motion_light_control','automation.test_motion_radio_control_backside'] | select('is_state','on') | list | join(', ') or 'inga' }}
```

### L0-K-06 Sirener i viloläge

| | |
|---|---|
| Verifierar | SRS-K-IN-03 |
| Steg | Läs i Utvecklarverktyg → Tillstånd. |
| Förväntat | Alla `siren.kamera*_siren` = off och alla `number.kamera*_volym` = 0. |

### L0-K-07 Granskning mot SRS

| | |
|---|---|
| Steg | Gå igenom ändrade filer mot tabellerna i SRS 4–6. Kontrollera särskilt att varje sirenautomation har både dygnsgräns, 20-sekundersspärr och en failsafe, och att diagnostikens regeltexter har uppdaterats. |
| Förväntat | Stämmer, eller SRS uppdaterad. |

### L0-K-08 Hälsoövervakning laddas och entiteterna finns

| | |
|---|---|
| Verifierar | SRS-K 8b |
| Steg | Kör konfigurationskontroll. Starta om eller ladda om YAML. Öppna Utvecklarverktyg → Tillstånd och sök på `frigate_`. Klistra in mallarna för `sensor.frigate_health_cam9` och `sensor.diagnostics_frigate_health` i Utvecklarverktyg → Mall. |
| Förväntat | Konfigurationen är giltig. De 17 REST-sensorerna, fem `frigate_health_camX`, `diagnostics_frigate_health` samt `input_boolean.frigate_health_alerts`, `input_boolean.frigate_down_notified` och `counter.frigate_restarts_today` finns. De sju automationerna heter `automation.frigate_halsa_kamera_tappar_bildfrekvens`, `..._detektorn_overbelastad`, `..._frigate_nere`, `..._instabil_kameraanslutning`, `..._kamera_utan_persondetektering`, `..._daglig_sammanfattning`, `..._omstarter_per_dygn` (annars rätta dashboarden). Mallarna ger OK, Varning eller Fel. |

## Testprotokoll

### Körning 2026-11-30 (från repot)

| Test | Utfall | Kommentar |
|---|---|---|
| L0-K-01 (laddning) | OK | Alla filer i `packages/frigate/` laddas. |
| L0-K-02 | OK | 0 dubbla ID:n; inga saknade referenser i Frigate-filerna. |
| L0-K-07 | Känd avvikelse | AVV-K-01 – AVV-K-09. |

### Mall

| Test | Utfall | Kommentar |
|---|---|---|
| L0-K-01 – 07 | | |

Branch/commit: ______ Datum: ______ Utförd av: ______
