# L0-test – Media, integrationer och notiser

**Statisk och logisk verifiering.** Förutsättningar som i [klimat L0](../klimat_ventilation/TEST_L0.md). Inga anrop till externa tjänster.

| | |
|---|---|
| Version | 0.1 (utkast) |
| Datum | 2026-11-30 |
| Verifierar | [SRS.md](SRS.md) |

## Testfall

### L0-M-01 Syntax och laddning

| | |
|---|---|
| Steg | Konfigurationskontroll. Bash: `for f in packages/media/*.yaml packages/integrations/*.yaml packages/wiim/*.yaml packages/notifications/*.yaml; do grep -q "$f" packages.yaml \|\| echo "Ej laddad: $f"; done` |
| Förväntat | Inga fel, ingen utskrift. |

### L0-M-02 Unika ID:n

| | |
|---|---|
| Steg | `py extra/ha_audit.py \| grep -v '\.ha_mcp'` |
| Förväntat | 0 dubbla ID:n. |

### L0-M-03 Entiteter finns

| | |
|---|---|
| Steg | Klistra in mallen. |
| Förväntat | `Saknas: inga` (annars AVV-M-03 eller en borttagen enhet). |

```jinja
{% set ents = ['remote.harmony_hub','media_player.yamaha_receiver','sensor.yamaha_volume_level',
  'switch.vardagsrum_stereobank','switch.vardagsrum_tv','switch.vardagsrum_subbas','media_player.wiim_mini_f7e6',
  'binary_sensor.lumi_lumi_sensor_motion_aq2_motion_4','switch.ha_godnatt',
  'switch.ringklocka','switch.ringklocka_tvattstuga','switch.ringklocka_hall','camera.camera_10','camera.camera_2',
  'light.vardagsrum_vitrinskap2','light.tak_spottar','sensor.io_series_6_7_8d94_battery','sensor.io_series_6_7_583e_battery',
  'binary_sensor.aku93m_engine','sensor.apple_tv','sensor.ute','sensor.ljusstyrka','sensor.ljusstyrka_measured',
  'sensor.tilluft','sensor.franluft','sensor.uteluft','sensor.avluft',
  'input_datetime.flacksta_ambient_temperature_last_sent','input_datetime.flacksta_ambient_lux_last_sent'] %}
{% set finns = states | map(attribute='entity_id') | list %}
Saknas: {{ ents | reject('in', finns) | list | join(', ') or 'inga' }}
Utan värde: {{ ents | select('in', finns) | reject('has_value') | list | join(', ') or 'inga' }}
```

### L0-M-04 MQTT-givarna lever

| | |
|---|---|
| Verifierar | SRS-M-MQ-01 |
| Steg | Klistra in mallen. |
| Förväntat | Alla rader `OK` (uppdaterad senaste timmen). |

```jinja
{% for e in ['sensor.ljusstyrka_measured','sensor.ute','sensor.pa_vinden','sensor.uterum','sensor.sovrum',
  'sensor.uteluft','sensor.avluft','sensor.tilluft','sensor.franluft','sensor.lux_server_cpu_temp'] %}
{% set s = states[e] %}
{% set age = (as_timestamp(now()) - as_timestamp(s.last_reported, 0)) | int if s is not none else -1 %}
{{ 'OK ' if s is not none and age < 3600 else 'FEL' }} {{ e }}: {{ s.state if s is not none else 'saknas' }} ({{ age // 60 if age >= 0 else '-' }} min)
{%- endfor %}
```

### L0-M-05 Inga nycklar i klartext

| | |
|---|---|
| Verifierar | FRS-M-KV-02 |
| Steg | Granska `packages/integrations/` (inte `secrets.yaml`): nycklar och adresser ska vara `!secret`. |
| Förväntat | `flacksta_api_key` och `yamaha_receiver_ip` hämtas med `!secret`. |

### L0-M-06 Granskning

| | |
|---|---|
| Steg | Sök efter automationer som styr utrustning som klimat eller belysning äger: `grep -rn "forrad_elvarme\|garage_avfuktare\|friggebod_elvarme" packages \| grep -v climate/` |
| Förväntat | Bara `zwift.yaml` (AVV-M-01) och diagnostik. |

## Testprotokoll

### Körning 2026-11-30 (från repot)

| Test | Utfall | Kommentar |
|---|---|---|
| L0-M-01 (laddning) | OK | Alla media-, integrations-, WiiM- och notisfiler laddas. |
| L0-M-05 | OK | Flacksta-nyckeln och Yamaha-adressen hämtas med `!secret`. |
| L0-M-06 | Känd avvikelse | AVV-M-01. |

### Mall

| Test | Utfall | Kommentar |
|---|---|---|
| L0-M-01 – 06 | | |

Branch/commit: ______ Datum: ______ Utförd av: ______
