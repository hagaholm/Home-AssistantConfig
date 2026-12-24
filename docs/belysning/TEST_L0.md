# L0-test – Belysning

**Nivå L0: statisk och logisk verifiering.** Inga lampor tänds eller släcks av testerna. De ska passera innan en ändring tas i drift och innan L1 körs.

| | |
|---|---|
| Version | 0.2 (utkast) |
| Datum | 2026-12-24 |
| Verifierar | [SRS.md](SRS.md) (och via SRS [FRS.md](FRS.md)) |
| Nästa nivå | [TEST_L1.md](TEST_L1.md) |

## 1. Testnivåer

| Nivå | Vad som testas | Miljö | Påverkar anläggningen |
|---|---|---|---|
| **L0** | Syntax, laddning, struktur, referenser, gränser, makron, att läget stämmer med reglerna just nu | Repo + Utvecklarverktyg i HA | Nej |
| **L1** | Funktion mot riktiga lampor och givare | Home Assistant i drift | Ja |

## 2. Förutsättningar och utfall

Som i [klimat L0](../klimat_ventilation/TEST_L0.md#2-förutsättningar): Python för audit-skripten, administratörskonto i HA, `secrets.yaml` öppnas aldrig. Utfall: **OK**, **FEL** eller **Känd avvikelse** (AVV-L-nummer).

## 3. Testfall

### L0-L-01 Syntax och konfigurationskontroll

| | |
|---|---|
| Verifierar | SRS-L-NF-01 |
| Steg | 1. `pwsh -File extra/validate_yaml.ps1 packages/lights/*.yaml packages/lights/helpers/*.yaml packages/scripts/lights/*.yaml packages/sensors/ljusstyrka_thresholds.yaml ui-lights.yaml` (kräver PowerShell 7, se klimat L0-01). 2. Utvecklarverktyg → YAML → **Kontrollera konfiguration**. |
| Förväntat | Inga fel. |

### L0-L-02 Paketladdning

| | |
|---|---|
| Verifierar | SRS-L-NF-01 |
| Steg | Bash: `for f in packages/lights/*.yaml packages/lights/helpers/*.yaml packages/scripts/lights/*.yaml packages/sensors/ljusstyrka_thresholds.yaml packages/sensors/template_sensors/template_ljusstyrka.yaml packages/automations/input_select_light_control.yaml; do grep -q "$f" packages.yaml \|\| echo "Ej laddad: $f"; done` |
| Förväntat | Ingen utskrift. |

### L0-L-03 Unika ID:n och referenser

| | |
|---|---|
| Verifierar | SRS-L-NF-06 |
| Steg | `py extra/ha_audit.py \| grep -v '\.ha_mcp'` |
| Förväntat | 0 dubbla ID:n. Inga saknade `script.*`/`input_select.*`/`input_boolean.*` i belysningsfilerna. |

### L0-L-04 Mönstret är komplett

| | |
|---|---|
| Verifierar | SRS 2, SRS-L-NF-02, SRS-L-NF-03 |
| Steg | Granska varje område mot tabellen. Klistra sedan in mallen nedan i Utvecklarverktyg → Mall för att jämföra alternativen. |
| Förväntat | Varje område har resolver med automatikvillkor och starttrigger, ett `*_set_correct_mode` med `valid_options` och ändringsvillkor, och en lägesautomation med en gren per alternativ. Mallen visar bara `OK`. |

```jinja
{% set expected = {
  'input_select.light_inside': ['Släckt','Morgon','Förmiddag','Dag','Kväll','Natt','Borta','Arbete','Fönster'],
  'input_select.light_kitchen': ['Släckt','25%','50%','100%'],
  'input_select.kitchen_light_mode': ['Automatisk','På','Av'],
  'input_select.light_bathroom': ['Släckt','Dag','Dag närvaro','Natt närvaro'],
  'input_select.light_hall': ['Släckt','1%','10%','50%','100%'],
  'input_select.light_garden': ['Släckt','Tänd'],
  'input_select.light_uterum': ['Släckt','Fönsterbelysning','Tänd'],
  'input_select.light_outside': ['Släckt','Tänd'],
  'input_select.facade_lights': ['Släckt','Morgon/Kväll','Natt','Person upptäckt'],
} %}
{% for e, opts in expected.items() %}
{% set act = state_attr(e, 'options') or [] %}
{{ 'OK ' if act | list == opts else 'FEL' }} {{ e }}{% if act | list != opts %}: {{ act }}{% endif %}
{%- endfor %}
```

### L0-L-05 Externa entiteter finns

| | |
|---|---|
| Verifierar | SRS 2.2 |
| Steg | Klistra in mallen. |
| Förväntat | `Saknas: inga`. Entiteter under `Utan värde` förklaras innan L1. |

```jinja
{% set ents = [
  'input_select.home_status','group.track_for_home_devices',
  'sensor.ljusstyrka','sensor.ljusstyrka_measured','sensor.kokets_ljusniva',
  'binary_sensor.kok_narvaro','binary_sensor.vallhorn_badrum',
  'binary_sensor.presence_sensor_fp2_9a29_presence_sensor_1',
  'binary_sensor.presence_sensor_fp2_9a29_presence_sensor_2',
  'binary_sensor.presence_sensor_fp2_9a29_presence_sensor_3',
  'binary_sensor.cam8_person_occupancy','binary_sensor.cam9_person_occupancy','binary_sensor.cam10_person_occupancy',
  'binary_sensor.workday_tomorrow','sensor.uterum_temperatur','switch.fjarrkontroll_hall',
  'light.funktion_hall_tak','light.fonster_spott',
  'light.kok_underskap_bank','light.kok_underskap_diskbank','light.kok_vitrinskap',
  'light.uterum_led','light.uterum_fotogenlampa','light.uterum_fonster',
  'light.spabad_v','light.spabad_m','light.spabad_h',
  'light.friggebod_fasad','light.forrad_fasad','light.tvattstugan_fasad','light.huvudentre2',
  'switch.tradgard','switch.tradack_belysning','switch.friggebod_fonster','light.friggebod_ute_2',
  'light.stralkastare_husgavel','light.kamera5_stralkastare','light.kamera6_stralkastare'
] %}
{% set finns = states | map(attribute='entity_id') | list %}
{% set saknas = ents | reject('in', finns) | list %}
{% set utan_varde = ents | select('in', finns) | reject('has_value') | list %}
Saknas: {{ saknas | join(', ') if saknas else 'inga' }}
Utan värde: {{ utan_varde | join(', ') if utan_varde else 'inga' }}
```

### L0-L-06 Entiteter i dashboarden finns

| | |
|---|---|
| Verifierar | SRS-L-GE-05 |
| Steg | Som klimat L0-08, men med `ui-lights.yaml`. |
| Förväntat | `Saknas: inga`. |

### L0-L-07 Ljusgränser har hysteres

| | |
|---|---|
| Verifierar | SRS-L-LUX-02, SRS-L-LUX-03 (AVV-L-11) |
| Steg | Klistra in mallen. |
| Förväntat | Alla rader `OK`. |

```jinja
{% macro v(n) %}{{ states('input_number.' ~ n) | float(-1) }}{% endmacro %}
{% set par = [
  ('inside_kitchen_light_on','inside_kitchen_light_off'),
  ('inside_morning_light_on','inside_morning_light_off'),
  ('inside_daylight_on','inside_daylight_off'),
  ('inside_awaylight_on','inside_awaylight_off'),
  ('kitchen_light_on','kitchen_light_off'),
  ('morning_light_on','morning_light_off'),
  ('daylight_on','daylight_off'),
  ('awaylight_on','awaylight_off'),
  ('ljusstyrka_40','ljusstyrka_60'),
  ('ljusstyrka_150','ljusstyrka_200'),
] %}
{% for on, off in par %}
{% set a = v(on) | float %}{% set b = v(off) | float %}
{{ 'OK ' if 0 <= a < b else 'FEL' }} {{ on }} ({{ a }}) < {{ off }} ({{ b }})
{%- endfor %}
```

### L0-L-08 Tidsfönster-makrot

| | |
|---|---|
| Verifierar | SRS-L-IN-01 |
| Steg | Klistra in mallen. Fönstren byggs runt aktuell tid, så testet fungerar när som helst. |
| Förväntat | Alla rader `OK`. |

```jinja
{% from 'time_windows.jinja' import in_time_range %}
{% set nu = now().hour * 60 + now().minute %}
{% macro w(start, slut) %}{{ in_time_range((start % 1440) // 60, (start % 1440) % 60, (slut % 1440) // 60, (slut % 1440) % 60) | trim }}{% endmacro %}
{% set cases = [
  ('nu ingår i [−10, +10) min',      w(nu - 10, nu + 10), 'True'),
  ('starttiden ingår',               w(nu, nu + 10),      'True'),
  ('sluttiden ingår inte',           w(nu - 10, nu),      'False'),
  ('fönster efter nu',               w(nu + 5, nu + 15),  'False'),
  ('fönster före nu',                w(nu - 15, nu - 5),  'False'),
  ('start efter slut, nu ingår',     w(nu - 10, nu - 20), 'True'),
  ('start efter slut, nu ingår inte', w(nu + 10, nu - 10), 'False'),
] %}
{% for namn, fick, vantat in cases %}
{{ 'OK ' if fick == vantat else 'FEL' }} {{ namn }}: {{ fick }}
{%- endfor %}
```

### L0-L-09 Läget stämmer med reglerna just nu

| | |
|---|---|
| Verifierar | SRS-L-NF-02, SRS-L-GE-03 |
| Steg | Klistra in mallen. Den jämför varje områdes önskade läge (debugsensorn) med det aktuella, för områden där automatiken är på. |
| Förväntat | Alla rader `OK` eller `låst` (Inne i Kväll medan Hemma). En rad `FEL` betyder att resolvern inte har körts eller att debugsensorn och skriptet räknar olika. Om resolvern nyss har utlösts: vänta 1 min och kör igen. |

```jinja
{% set omr = [
  ('Inne',     'sensor.lights_debug_inside',   'input_boolean.lights_auto_inne'),
  ('Kök',      'sensor.lights_debug_kitchen',  'input_boolean.lights_auto_kok'),
  ('Badrum',   'sensor.lights_debug_bathroom', 'input_boolean.lights_auto_badrum'),
  ('Hall',     'sensor.lights_debug_hall',     'input_boolean.lights_auto_halltak'),
  ('Trädgård', 'sensor.lights_debug_garden',   'input_boolean.lights_auto_tradgard'),
  ('Uterum',   'sensor.lights_debug_uterum',   'input_boolean.lights_auto_uterum'),
  ('Spabad',   'sensor.lights_debug_spabad',   'input_boolean.lights_auto_spabad'),
  ('Fasad',    'sensor.lights_debug_facade',   'input_boolean.lights_auto_fasad'),
] %}
{% for namn, dbg, auto in omr %}
{% set onskat = states(dbg) | trim %}
{% set aktuellt = state_attr(dbg, 'current_option') | string | trim %}
{% if not is_state(auto, 'on') %}–   {{ namn }}: automatik av
{% elif namn == 'Inne' and aktuellt == 'Kväll' and is_state('input_select.home_status', 'Hemma') %}låst {{ namn }}: Kväll
{% else %}{{ 'OK ' if onskat == aktuellt else 'FEL' }} {{ namn }}: önskat {{ onskat }}, aktuellt {{ aktuellt }}{% endif %}
{%- endfor %}
Hälsa: {{ states('sensor.diagnostics_lights_health') }} – {{ state_attr('sensor.diagnostics_lights_health', 'reason') }}
```

### L0-L-10 Granskning mot SRS

| | |
|---|---|
| Verifierar | SRS 4–9 |
| Steg | Gå igenom ändrade filer mot beslutstabellerna, nivåerna och utlösarna i SRS. Kontrollera särskilt att nya scenskript med flera lampor går via `script.reliable_power_command`, att nya lägesautomationer har läge `restart` och att nya eller ändrade regler i en resolver också finns i debugsensorn. |
| Förväntat | Konfigurationen stämmer med SRS, eller SRS är uppdaterad i samma ändring. |

### L0-L-11 Lägen för automationer och skript

| | |
|---|---|
| Verifierar | SRS-L-GE-06, SRS-L-GE-07, SRS-L-NF-07 |
| Steg | Klistra in mallen. Kontrollera dessutom i repot att inga skript med flera lampor har kvar `condition: template` med `unavailable` (AVV-L-14 undantagen): `py -I -c "import yaml,glob;[print(f,k) for f in glob.glob('packages/scripts/lights/*.yaml') for k,s in (yaml.safe_load(open(f,encoding='utf-8')).get('script') or {}).items() if sum('unavailable' in str(x.get('value_template','')) for x in s.get('sequence') or [] if isinstance(x,dict))>=2]"` |
| Förväntat | Mallen visar bara `OK`. Python-raden skriver inget. |

```jinja
{% set restart = [
  'automation.innebelysning','automation.innebelysning_resolver','automation.koksbelysning',
  'automation.koksbelysning_resolver','automation.badrumsbelysning','automation.hall_takbelysning_input_select',
  'automation.tand_tradgardsbelysning','automation.tand_uterumsbelysning','automation.utebelysning_changed',
  'automation.facade_light_changed','script.inside_lights_off','script.kitchen_light_100',
  'script.kitchen_light_50','script.kitchen_light_25','script.kitchen_light_off','script.goodnight_verify'] %}
{% for e in restart %}
{{ 'OK ' if state_attr(e, 'mode') == 'restart' else 'FEL' }} {{ e }}: {{ state_attr(e, 'mode') }}
{%- endfor %}
{% for e in ['script.reliable_power_command', 'script.reliable_power_worker'] %}
{{ 'OK ' if state_attr(e, 'mode') == 'parallel' else 'FEL' }} {{ e }}: {{ state_attr(e, 'mode') }}
{%- endfor %}
```

## 4. Spårbarhet

| SRS | L0-test |
|---|---|
| SRS-L-NF-01 | L0-L-01, L0-L-02 |
| SRS-L-NF-02, SRS-L-NF-03 | L0-L-04, L0-L-09 |
| SRS-L-NF-06 | L0-L-03 |
| SRS 2.2 | L0-L-05 |
| SRS-L-LUX-02, SRS-L-LUX-03 | L0-L-07 |
| SRS-L-IN-01 | L0-L-08, L0-L-09 |
| SRS-L-GE-03 | L0-L-09 |
| SRS-L-GE-05 | L0-L-06 |
| SRS 4–9 | L0-L-10 |
| SRS-L-GE-06, SRS-L-GE-07, SRS-L-NF-07 | L0-L-11 |

## 5. Testprotokoll

### Körning 2026-11-28 (branch `b11`, commit `412039d1`)

Bara testerna som går att köra från repot.

| Test | Utfall | Kommentar |
|---|---|---|
| L0-L-02 | OK | Alla belysningsfiler laddas. |
| L0-L-03 | OK | 0 dubbla ID:n. Saknade referenser med belysningsnamn (t.ex. `script.evening_lights_on`, `input_select.inside_lights`) finns bara i `.ha_mcp/backups/`. |
| L0-L-10 | Känd avvikelse | Granskningen gav AVV-L-01 – AVV-L-11 i SRS. |

### Körning 2026-12-24 (branch `b12`, efter commit `b6439945`, ocommittade ändringar)

Efter rättningen av AVV-L-12 och AVV-L-13. Bara testerna nedan kördes.

| Test | Utfall | Kommentar |
|---|---|---|
| L0-L-01 | OK | Alla ändrade filer går att läsa som YAML (PyYAML). Konfigurationskontrollen i HA godkände ändringarna (`homeassistant.reload_all` kontrollerar först). `validate_yaml.ps1` kördes inte. |
| L0-L-02 | OK | Även `packages/scripts/lights/reliable.yaml` och `packages/scripts/godnatt.yaml` laddas. |
| L0-L-03 | OK | Inga saknade referenser i belysnings- eller godnattfilerna. Audit-skriptet visar 5 dubbla ID:n, alla i `packages/frigate/frigate_health.yaml` (utanför belysningen). |
| L0-L-09 | OK | Alla åtta områden `OK`, hälsa `OK`. |
| L0-L-10 | OK | Debugsensorn för köket uppdaterad med samma regel som `kitchen_set_correct_mode` (`presence_any`). Kvarstående avvikelse AVV-L-14. |
| L0-L-11 | OK | Alla 16 med `restart` och båda omförsöksskripten med `parallel`. Inga skript med flera lampor har kvar `unavailable`-villkor. |

### Mall

| Test | Utfall | Kommentar |
|---|---|---|
| L0-L-01 | | |
| L0-L-02 | | |
| L0-L-03 | | |
| L0-L-04 | | |
| L0-L-05 | | |
| L0-L-06 | | |
| L0-L-07 | | |
| L0-L-08 | | |
| L0-L-09 | | |
| L0-L-10 | | |
| L0-L-11 | | |

Branch/commit: ______ Datum: ______ Utförd av: ______
