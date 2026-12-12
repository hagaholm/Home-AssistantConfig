# L0-test – Närvaro och hemstatus

**Statisk och logisk verifiering.** Hemstatus ändras inte. Förutsättningar som i [klimat L0](../klimat_ventilation/TEST_L0.md).

| | |
|---|---|
| Version | 0.1 (utkast) |
| Datum | 2026-11-30 |
| Verifierar | [SRS.md](SRS.md) |

## Testfall

### L0-N-01 Syntax och laddning

| | |
|---|---|
| Steg | Konfigurationskontroll. Bash: `for f in packages/presence/*.yaml packages/scripts/godnatt.yaml packages/media/google.yaml packages/frigate/frigate_temp_presence.yaml packages/helpers/*.yaml; do grep -q "$f" packages.yaml \|\| echo "Ej laddad: $f"; done` |
| Förväntat | Inga fel, ingen utskrift. |

### L0-N-02 Unika ID:n

| | |
|---|---|
| Steg | `py extra/ha_audit.py \| grep -v '\.ha_mcp'` |
| Förväntat | 0 dubbla ID:n. |

### L0-N-03 Spårare och grupper

| | |
|---|---|
| Verifierar | SRS 2 (AVV-N-03) |
| Steg | Klistra in mallen. |
| Förväntat | `Saknas: inga`. Raderna `Bara i ...` visar skillnaden mellan grupperna; de ska motsvara beslutet i FN-01. |

```jinja
{% set spar = ['device_tracker.mikaels_a52s','device_tracker.annelies_galaxy_a71','device_tracker.louises_a54',
  'device_tracker.62_57_81_af_f2_a1','device_tracker.mobil_herbert','device_tracker.mobil_herbert_2',
  'device_tracker.mobil_margareta','device_tracker.mobil_erik','binary_sensor.kok_narvaro','sensor.mickes_work_laptop',
  'binary_sensor.workday_today','group.persons','group.track_for_home_devices'] %}
{% set finns = states | map(attribute='entity_id') | list %}
Saknas: {{ spar | reject('in', finns) | list | join(', ') or 'inga' }}
{% set p = expand('group.persons') | map(attribute='attributes.device_trackers') | sum(start=[]) %}
{% set t = state_attr('group.track_for_home_devices', 'entity_id') | list %}
Bara i persons: {{ p | reject('in', t) | list | join(', ') or 'inga' }}
Bara i track_for_home_devices: {{ t | reject('in', p) | list | join(', ') or 'inga' }}
Hemstatus: {{ states('input_select.home_status') }} – persons {{ states('group.persons') }}, spårning {{ states('group.track_for_home_devices') }}
```

### L0-N-04 Hemstatus stämmer med grupperna

| | |
|---|---|
| Verifierar | SRS-N-HS-01 |
| Steg | Läs raden `Hemstatus` i L0-N-03. |
| Förväntat | Båda grupperna not_home ⇒ Borta. Någon grupp home ⇒ Hemma eller Sover. Annars förklaring i `sensor.diagnostics_presence` → `reason`. |

### L0-N-05 Tillfällig närvaro i viloläge

| | |
|---|---|
| Verifierar | SRS-N-TP-01, SRS-N-TP-02 (AVV-N-02) |
| Steg | Läs `input_boolean.frigate_temp_presence`, `input_datetime.frigate_temp_presence_timeout` och `counter.frigate_temp_presence_confirmation`. |
| Förväntat | Om timeouten har passerat ska flaggan vara av och räknaren 0. Flagga på med passerad timeout = AVV-N-02. |

### L0-N-06 Granskning

| | |
|---|---|
| Steg | Granska mot SRS. Sök efter nya ställen som skriver hemstatus: `grep -rn -A2 "input_select.select_option" packages \| grep -B1 home_status`. |
| Förväntat | Bara ställena i SRS-N-HS-03, SRS-N-HS-01 och SRS-N-HS-02 skriver hemstatus. Steg efter `choose` i "Hem borta status styrning" är medvetna. |

## Testprotokoll

### Körning 2026-11-30 (från repot)

| Test | Utfall | Kommentar |
|---|---|---|
| L0-N-01 (laddning) | OK | |
| L0-N-06 | Känd avvikelse | AVV-N-01 – AVV-N-07. Hemstatus skrivs också av belysningsskripten (belysning AVV-L-01). |

### Mall

| Test | Utfall | Kommentar |
|---|---|---|
| L0-N-01 – 06 | | |

Branch/commit: ______ Datum: ______ Utförd av: ______
