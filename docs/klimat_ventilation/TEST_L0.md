# L0-test – Klimat och ventilation

**Nivå L0: statisk och logisk verifiering.** Testerna görs utan att något ställdon slås av eller på och utan att anläggningen påverkas. De ska passera innan en ändring tas i drift och innan L1-testerna körs.

| | |
|---|---|
| Version | 0.1 (utkast) |
| Datum | 2026-11-27 |
| Verifierar | [SRS.md](SRS.md) (och via SRS [FRS.md](FRS.md)) |
| Nästa nivå | [TEST_L1.md](TEST_L1.md) |

## 1. Testnivåer

| Nivå | Vad som testas | Miljö | Påverkar anläggningen |
|---|---|---|---|
| **L0** | Syntax, laddning, referenser, parametrar och beräkningsmakron | Repo + Utvecklarverktyg i HA | Nej |
| **L1** | Funktion mot riktiga entiteter: styrning, timers, larm, diagnostik, gränssnitt | Home Assistant i drift | Ja, pluggar och relä slås av och på |

## 2. Förutsättningar

- Repot är utcheckat på den branch som ska testas.
- Python (`py`) finns på datorn för audit-skripten.
- Tillgång till Home Assistant med administratörskonto (Utvecklarverktyg).
- `secrets.yaml` och andra filer med hemligheter öppnas eller läses aldrig, inte heller av testskript (se `AGENTS.md`).

## 3. Utfall

Varje testfall får **OK**, **FEL** eller **Känd avvikelse** (med AVV-nummer från SRS). Ett FEL stoppar driftsättningen tills det är rättat eller godkänt som avvikelse.

## 4. Testfall

### L0-01 YAML-syntax

| | |
|---|---|
| Verifierar | SRS-NF-02 |
| Steg | Kör `pwsh -File extra/validate_yaml.ps1 packages/climate/*.yaml packages/ventilation/*.yaml packages/alerts/temperature.yaml blueprints/automation/hagaholm/klimatstyrning_plugg.yaml ui-climate.yaml` |
| Förväntat | Raden `Passed:` visar lika många filer som angavs, och `Failed: 0`. |
| Obs | Skriptet kräver PowerShell 7 (`pwsh`). I Windows PowerShell 5.1 läses filen fel eftersom den är UTF-8 utan BOM: skriptet kontrollerar då 0 filer men skriver ändå "All files passed". Om `pwsh` saknas räknas L0-02 som syntaxkontroll. |

### L0-02 Home Assistants konfigurationskontroll

| | |
|---|---|
| Verifierar | SRS-NF-02 |
| Steg | Utvecklarverktyg → YAML → **Kontrollera konfiguration** (eller `ha core check` på värden). |
| Förväntat | "Konfigurationen kommer inte att hindra Home Assistant från att starta." Inga varningar som nämner klimat-, ventilations- eller larmpaketen i loggen efter omladdning. |

### L0-03 Paketladdning

| | |
|---|---|
| Verifierar | SRS-NF-01 |
| Steg | Jämför filerna i `packages/climate/`, `packages/ventilation/` och `packages/alerts/temperature.yaml` med raderna i `packages.yaml`. Bash: `for f in packages/climate/*.yaml packages/ventilation/*.yaml; do grep -q "$f" packages.yaml \|\| echo "Ej laddad: $f"; done` |
| Förväntat | Alla filer laddas. Undantag: `packages/ventilation/ventilation_tuning.yaml` (AVV-05). |

### L0-04 Unika ID:n och referenser

| | |
|---|---|
| Verifierar | SRS-NF-03 |
| Steg | Kör `py extra/ha_audit.py \| grep -v '\.ha_mcp'` och `py extra/ha_audit.py --style`. |
| Förväntat | Inga dubbla `id:` och inga saknade `script.*`, `input_boolean.*` eller `input_select.*` i klimat- och ventilationsfilerna. Träffar under `.ha_mcp/backups/` är brus och räknas inte. |

### L0-05 Indenteringsfel i villkor

| | |
|---|---|
| Verifierar | SRS-NF-02 |
| Steg | Kör `py -3 extra/ha_condition_indent_audit.py`. |
| Förväntat | Inga träffar i klimat-, ventilations- eller larmpaketen. |

### L0-06 Blueprint-indata

| | |
|---|---|
| Verifierar | SRS-BP-06 |
| Steg | Granska `use_blueprint` i `forrad.yaml` och `garage.yaml` mot blueprintens selektorer. |
| Förväntat | Alla obligatoriska indata finns. Hysteres är 0,5–5 °C, minsta på- och av-tid 0–120 min, reservgräns −10–15 °C. Värdena stämmer med tabellen i SRS-BP-06. |

### L0-07 Externa entiteter finns

| | |
|---|---|
| Verifierar | SRS 2.2 |
| Steg | Klistra in mallen nedan i Utvecklarverktyg → Mall. |
| Förväntat | Raden `Saknas: inga`. Entiteter under `Utan värde` ska förklaras (t.ex. givare med tomt batteri) innan L1 körs. |

```jinja
{% set ents = [
  'sensor.forrad_temperature','sensor.forrad_luftfuktighet',
  'sensor.garage_temperature','sensor.garage_humidity',
  'sensor.friggebod_temperatur','sensor.friggebod_luftfuktighet',
  'sensor.husvagn_temperature','sensor.husvagn_humidity',
  'sensor.uterum_temperatur','sensor.uterum_luftfuktighet',
  'sensor.ute','sensor.ute_friggebod_humidity',
  'sensor.badrum_temperatur','sensor.badrum_luftfuktighet',
  'sensor.tvattstuga_temperature','sensor.tvattstuga_humidity',
  'sensor.vinden_temperature','sensor.vinden_luftfuktighet',
  'sensor.fukt_badrumsfonster','sensor.vardagsrum_luftfuktighet',
  'sensor.tilluft','sensor.franluft','sensor.uteluft','sensor.inne_medel',
  'sensor.frys_temperature','sensor.kyl_temperature','sensor.varmepump_temperature',
  'sensor.apple_tv','group.track_for_home_devices',
  'switch.forrad_elvarme','switch.garage_avfuktare','switch.friggebod_elvarme',
  'switch.shelly1_c45bbe77099d','switch.ventilationsaggregat'
] %}
{% set finns = states | map(attribute='entity_id') | list %}
{% set saknas = ents | reject('in', finns) | list %}
{% set utan_varde = ents | select('in', finns) | reject('has_value') | list %}
Saknas: {{ saknas | join(', ') if saknas else 'inga' }}
Utan värde: {{ utan_varde | join(', ') if utan_varde else 'inga' }}
```

### L0-08 Entiteter i dashboarden finns

| | |
|---|---|
| Verifierar | SRS-UI-01 |
| Steg | 1. Bash: `grep -oE "\b(sensor\|switch\|input_number\|input_boolean\|input_text\|timer\|counter\|automation\|script\|binary_sensor)\.[a-z0-9_]+" ui-climate.yaml \| sort -u \| sed "s/.*/'&',/"` 2. Klistra in listan som `ents` i mallen från L0-07 (ta bort sista kommatecknet). |
| Förväntat | `Saknas: inga`. |

### L0-09 Parametrar är rimliga

| | |
|---|---|
| Verifierar | SRS-BP-02, SRS-BP-06, SRS-VE-04 |
| Steg | Klistra in mallen nedan i Utvecklarverktyg → Mall. |
| Förväntat | Alla rader `OK`. |

```jinja
{% set f_min = states('input_number.forrad_min_temp') | float %}
{% set f_max = states('input_number.forrad_max_temp') | float %}
{% set f_on  = states('input_number.forrad_rh_till') | float %}
{% set f_off = states('input_number.forrad_rh_fran') | float %}
{% set g_min = states('input_number.garage_min_temp') | float %}
{% set g_max = states('input_number.garage_max_temp') | float %}
{% set g_on  = states('input_number.garage_rh_till') | float %}
{% set g_off = states('input_number.garage_rh_fran') | float %}
{% set v_on  = states('input_number.ventilation_rh_force_on') | float %}
{% set v_off = states('input_number.ventilation_rh_force_off') | float %}
{% set v_smin = states('input_number.ventilation_rh_stable_min') | float %}
{% set v_smax = states('input_number.ventilation_rh_stable_max') | float %}
{% set v_stab = states('input_number.ventilation_stable_minutes') | float %}
{% set v_max  = states('input_number.ventilation_max_runtime_minutes') | float %}
{% set checks = [
  ('Förråd: min + hysteres 1,5 < max', f_min + 1.5 < f_max),
  ('Förråd: RH stopp < RH start', f_off < f_on),
  ('Garage: min + hysteres 1,0 < max', g_min + 1.0 < g_max),
  ('Garage: RH stopp < RH start', g_off < g_on),
  ('Ventilation: normal-gräns < forceringsgräns', v_off < v_on),
  ('Ventilation: stabilitetsfönster min <= max', v_smin <= v_smax),
  ('Ventilation: stabil tid < maxtid', v_stab < v_max),
  ('Förråd automatik på', is_state('input_boolean.forrad_varme_auto', 'on')),
  ('Garage automatik på', is_state('input_boolean.garage_varme_auto', 'on')),
  ('Friggebod automatik på', is_state('input_boolean.friggebod_varme_auto', 'on')),
  ('Friggebod: min + hysteres 1,0 < max', states('input_number.friggebod_min_temp') | float + 1.0 < states('input_number.friggebod_max_temp') | float),
  ('Friggebod: RH stopp < RH start', states('input_number.friggebod_rh_fran') | float < states('input_number.friggebod_rh_till') | float),
  ('Friggebod: statustext finns', states('input_text.friggebod_klimat_status') | length > 0),
] %}
{% for namn, ok in checks %}
{{ 'OK ' if ok else 'FEL' }} {{ namn }}
{%- endfor %}
```

### L0-10 Beräkningsmakron

| | |
|---|---|
| Verifierar | SRS-BER-01, SRS-BER-02, SRS-BER-03 |
| Steg | Klistra in mallen nedan i Utvecklarverktyg → Mall. Förväntade värden är handräknade med formlerna i SRS 3. |
| Förväntat | Alla rader `OK`. |

```jinja
{% from 'dew_point.jinja' import dew_point, temp_for_rh %}
{% from 'absolute_humidity.jinja' import absolute_humidity %}
{% from 'mold_risk.jinja' import mold_risk %}
{% set cases = [
  ('dew_point(20, 50)',         dew_point(20, 50),          9.3),
  ('dew_point(5, 80)',          dew_point(5, 80),           1.8),
  ('dew_point(10, 0)',          dew_point(10, 0),           none),
  ('temp_for_rh(5, 80, 58)',    temp_for_rh(5, 80, 58),     9.7),
  ('temp_for_rh(5, 80, 0)',     temp_for_rh(5, 80, 0),      none),
  ('absolute_humidity(20, 50)', absolute_humidity(20, 50),  8.64),
  ('absolute_humidity(none,50)',absolute_humidity(none, 50),none),
  ('mold_risk(20, 80)',         mold_risk(20, 80),          20),
  ('mold_risk(10, 90)',         mold_risk(10, 90),          50),
  ('mold_risk(4, 90)',          mold_risk(4, 90),           41),
  ('mold_risk(30, 76)',         mold_risk(30, 76),          4),
  ('mold_risk(20, 75)',         mold_risk(20, 75),          0),
  ('mold_risk(0, 99)',          mold_risk(0, 99),           0),
  ('mold_risk(-5, 99)',         mold_risk(-5, 99),          0),
  ('mold_risk(none, 50)',       mold_risk(none, 50),        none),
] %}
{% for namn, fick, vantat in cases %}
{% set f = fick | trim %}
{% if vantat is none %}{% set ok = f == 'None' %}
{% else %}{% set ok = (f | float(-999) - vantat) | abs < 0.051 %}{% endif %}
{{ 'OK ' if ok else 'FEL' }} {{ namn }}: fick {{ f }}, väntat {{ vantat }}
{%- endfor %}
```

### L0-11 Inskrivna mögelriskformler stämmer med makrot

| | |
|---|---|
| Verifierar | SRS-BER-01 (AVV-06) |
| Steg | Klistra in mallen nedan i Utvecklarverktyg → Mall. Den räknar om varje zons mögelrisk med makrot och jämför med sensorns värde. |
| Förväntat | Alla rader `OK` (skillnad högst 1 procentenhet, eftersom sensorn kan ha räknats på ett lite äldre värde). |

```jinja
{% from 'mold_risk.jinja' import mold_risk %}
{% set zoner = [
  ('Förråd',    'sensor.forrad_temperature',    'sensor.forrad_luftfuktighet',    'sensor.forrad_mogelrisk'),
  ('Garage',    'sensor.garage_temperature',    'sensor.garage_humidity',         'sensor.garage_mogelrisk'),
  ('Friggebod', 'sensor.friggebod_temperatur',  'sensor.friggebod_luftfuktighet', 'sensor.friggebod_mogelrisk'),
  ('Husvagn',   'sensor.husvagn_temperature',   'sensor.husvagn_humidity',        'sensor.husvagn_mogelrisk'),
  ('Uterum',    'sensor.uterum_temperatur',     'sensor.uterum_luftfuktighet',    'sensor.uterum_mogelrisk'),
  ('Ute',       'sensor.ute',                   'sensor.ute_friggebod_humidity',  'sensor.ute_mogelrisk'),
] %}
{% for namn, t, rh, risk in zoner %}
{% set ber = mold_risk(states(t) | float(none), states(rh) | float(none)) | trim | float(none) %}
{% set act = states(risk) | float(none) %}
{% set ok = ber is not none and act is not none and (ber - act) | abs <= 1 %}
{{ 'OK ' if ok else 'FEL' }} {{ namn }}: sensor {{ act }}, makro {{ ber }}
{%- endfor %}
```

### L0-12 Härledda sensorer är konsekventa

| | |
|---|---|
| Verifierar | SRS-BER-03, SRS-BER-04 |
| Steg | Klistra in mallen nedan i Utvecklarverktyg → Mall. |
| Förväntat | Alla rader `OK`. |

```jinja
{% set t  = states('sensor.garage_temperature') | float(none) %}
{% set dp = states('sensor.garage_daggpunkt') | float(none) %}
{% set km = states('sensor.garage_kondensmarginal') | float(none) %}
{% set checks = [
  ('Garage: kondensmarginal = temp − daggpunkt',
     t is not none and dp is not none and km is not none and ((t - dp) - km) | abs < 0.15),
  ('Garage: daggpunkt <= temperatur', t is not none and dp is not none and dp <= t),
  ('Förråd: effekt följer pluggen',
     (states('sensor.forrad_aktuell_effekt') | float(-1) > 0) == is_state('switch.forrad_elvarme', 'on')),
  ('Garage: effekt följer pluggen',
     (states('sensor.garage_aktuell_effekt') | float(-1) > 0) == is_state('switch.garage_avfuktare', 'on')),
  ('Friggebod: effekt följer pluggen',
     (states('sensor.friggebod_aktuell_effekt') | float(-1) > 0) == is_state('switch.friggebod_elvarme', 'on')),
  ('Förråd: statustext finns', states('input_text.forrad_klimat_status') | length > 0),
  ('Garage: statustext finns', states('input_text.garage_klimat_status') | length > 0),
] %}
{% for namn, ok in checks %}
{{ 'OK ' if ok else 'FEL' }} {{ namn }}
{%- endfor %}
```

### L0-13 Notismottagare finns

| | |
|---|---|
| Verifierar | SRS-LA-01–03, SRS-VE-07, SRS-TL-01 |
| Steg | Läs värdet i `input_text.<zon>_notification_target` för Förråd, Garage, Friggebod, Husvagn och Uterum. Kontrollera i Utvecklarverktyg → Åtgärder att varje tjänst finns, liksom `notify.mobile_app_sm_a528b`. Skicka inget. |
| Förväntat | Alla tjänster finns. |

### L0-14 Granskning mot SRS

| | |
|---|---|
| Verifierar | SRS 4–8 |
| Steg | Gå igenom ändrade filer mot tabellerna i SRS: beslutsordning, larmgränser, varaktigheter, parametrar, entiteter. |
| Förväntat | Konfigurationen stämmer med SRS, eller SRS är uppdaterad i samma ändring. |

## 5. Spårbarhet

| SRS | L0-test |
|---|---|
| SRS-NF-01 | L0-03 |
| SRS-NF-02 | L0-01, L0-02, L0-05 |
| SRS-NF-03 | L0-04 |
| SRS 2.2 | L0-07 |
| SRS-BER-01 | L0-10, L0-11 |
| SRS-BER-02, SRS-BER-03 | L0-10, L0-12 |
| SRS-BER-04 | L0-12 |
| SRS-BP-02, SRS-BP-06 | L0-06, L0-09, L0-14 |
| SRS-VE-04 | L0-09 |
| SRS-UI-01 | L0-08 |
| SRS-LA-*, SRS-VE-07, SRS-TL-01 | L0-13, L0-14 |

## 6. Testprotokoll

### Körning 2026-11-27 (branch `b11`, commit `412039d1` + ändrad `ui-climate.yaml`)

Bara testerna som går att köra från repot. L0-02 och L0-07 – L0-13 kräver Home Assistant och är inte körda.

| Test | Utfall | Kommentar |
|---|---|---|
| L0-01 | Ej utförd | `pwsh` saknas; Windows PowerShell 5.1 kontrollerar 0 filer (se Obs i L0-01). |
| L0-03 | Känd avvikelse | Bara `ventilation_tuning.yaml` laddas inte (AVV-05). |
| L0-04 | OK | 0 dubbla ID:n. Inga saknade referenser i klimat-, ventilations- eller larmfilerna; övriga träffar kommer från `.ha_mcp/backups/` eller andra delsystem. |
| L0-05 | OK | `Findings: none`. |
| L0-06 | OK | Alla indata finns och ligger inom selektorernas intervall. |
| L0-14 | Känd avvikelse | Granskningen gav AVV-01 – AVV-11 i SRS. |

### Mall

Kopiera tabellen för varje körning.

| Test | Utfall | Kommentar |
|---|---|---|
| L0-01 | | |
| L0-02 | | |
| L0-03 | | |
| L0-04 | | |
| L0-05 | | |
| L0-06 | | |
| L0-07 | | |
| L0-08 | | |
| L0-09 | | |
| L0-10 | | |
| L0-11 | | |
| L0-12 | | |
| L0-13 | | |
| L0-14 | | |

Branch/commit: ______ Datum: ______ Utförd av: ______
