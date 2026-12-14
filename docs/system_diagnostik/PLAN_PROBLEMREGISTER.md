# Plan – Samlat problemregister för diagnostik

| | |
|---|---|
| Version | 0.1 (utkast) |
| Datum | 2026-12-12 |
| Relaterade dokument | [FRS.md](FRS.md) · [SRS.md](SRS.md) · [TEST_L0.md](TEST_L0.md) · [TEST_L1.md](TEST_L1.md) |
| Konfiguration | branch `b11`, HA 2026.12.2 |

## 1. Mål

1. Diagnostikdashboarden (`ui-debug.yaml`) är startpunkten för **alla** problem, stora som små. Problemen sorteras efter allvarlighetsgrad, grupperas per område och länkar ner till rätt vy.
2. Fel och varningar syns på första sidan (`ui-lovelace.yaml`) tills de kvitteras. Info syns bara i diagnostiken.
3. Kända problem kan kvitteras ("sett") eller tystas ("påminn mig inte"). Tystade problem finns kvar i en egen lista.
4. **Inget ska behöva ändras när en enhet läggs till eller tas bort.** Regler väljer ut enheter via rum, etiketter, domän, `device_class` och integration. De räknar aldrig upp entiteter.

## 2. Beslut

| ID | Beslut | Datum |
|---|---|---|
| B-01 | Fyra nivåer: `ok`, `info`, `varning`, `fel` | 2026-12-11 |
| B-02 | Första sidan visar `fel` och `varning`, inte `info` | 2026-12-11 |
| B-03 | Medvetet avstängda automationer märks och räknas inte som avvikelse | 2026-12-11 |
| B-04 | Kvittens påminner igen efter 24 h (fel) och 7 dagar (varning) | 2026-12-11 |
| B-05 | Läckage, frys, kyl och kameror med etiketten `kritisk` kan aldrig tystas tills vidare, bara med tidsgräns | 2026-12-11 |
| B-06 | Gränssnittet byggs först med inbyggda kort. HACS-kort får användas senare. | 2026-12-11 |
| B-07 | Regler väljer ut enheter, de räknar inte upp dem (se §4.3) | 2026-12-12 |
| B-08 | Logiken som förklarar *varför* ett delsystem är i ett visst läge ligger kvar i respektive pakets YAML. Problemregistret läser bara resultatet. | 2026-12-12 |
| B-09 | Livscykel och liggare i en egen Python-integration, `custom_components/diagnostik` | 2026-12-13 |

## 3. Nuläge (kontrollerat 2026-12-10/11)

| Fynd | Konsekvens |
|---|---|
| Översikten testar ventilation mot `OK`, men sensorn returnerar `Normal`/`Forcerad` | Ventilation visas alltid som problem |
| `diagnostics_frigate_security` (detektering) används som hälsa | Kameror visas alltid som problem |
| `diagnostics_frigate_health` saknas i översikten och i `system_health` | Verkliga kamerafel syns inte |
| `system_health` tar med både `sensors_health` och `sensor_freshness` | Samma givare listas två gånger |
| `binary_sensor.updater` är `unavailable` | Uppdateringar syns aldrig (en väntar nu) |
| `input_boolean.monitor_esphome_nodes` läses inte av någon sensor | Brytaren gör ingenting |
| `diagnostics_temperature_alerts`, `diagnostics_offline_alerts` och `*_reading_missing_alarm` når inte översikten | Larm syns inte där man börjar leta |
| Automationsdrift: 19 avvikelser, listan över de som ska vara av är hårdkodad (6 st) | Brus |
| 95 lampor, varav 39 handlistade i diagnostiken och 50 utan rum. Inga etiketter används. | Nya enheter övervakas inte, borttagna ger falska larm |
| 58 handskrivna `monitor_*`-brytare, grova (en brytare per grupp), utan tidsgräns och anledning | Tystningar glöms bort, svårt att underhålla |
| Första sidan har ingen diagnostik | Krav 2 uppfylls inte |

## 4. Målbild

### 4.1 Problem (issue)

Varje aktivt problem är ett objekt:

| Fält | Exempel |
|---|---|
| `id` | `tillganglighet.light.hall_byra` (regel + entitet), stabilt över tid |
| `omrade` | `belysning`, `klimat`, `ventilation`, `kameror`, `natverk`, `givare`, `automationer`, `system` |
| `niva` | `info` / `varning` / `fel` |
| `titel` | "Hall byrå svarar inte" |
| `detalj` | "unavailable sedan 14:02" |
| `entity_id` | `light.hall_byra` |
| `lank` | `/lovelace-debug/belysning` |
| `sedan` | tidsstämpel för den här förekomsten |
| `lage` | `nytt` / `kvitterat` / `tystat` |
| `far_tystas_tills_vidare` | `false` för kritiska regler |

### 4.2 Livscykel

```
villkor uppstår ─► NYTT ──Kvittera──► KVITTERAT ──påminnelse löper ut──► NYTT
                    │                      │
                    └──────Tysta───────────┴──► TYSTAT ──tiden ute/Häv──► NYTT (om fortfarande aktivt)
villkor försvinner (alla lägen) ─► ÅTGÄRDAT (tas bort)
```

| Regel | Värde |
|---|---|
| Fel som slår av och på: försvinner och återkommer inom | 30 min, räknas som samma förekomst och kvittensen gäller |
| Kvittens påminner igen | fel 24 h, varning 7 dygn, info aldrig |
| Tystnad | 1 d / 7 d / 30 d / tills vidare (ej för kritiska), med valfri anledning |
| Förslag att häva tystnad | när ett tystat problem har varit OK i 3 dygn |
| Borttagen entitet | dess kvittenser och tystnader rensas automatiskt |

| Läge | Första sidan | Diagnostiklistan | Räknas i hälsa | Notis |
|---|---|---|---|---|
| Nytt | Ja (fel, varning) | Ja, överst | Ja | Ja (fel) |
| Kvitterat | Fel: diskret indikator. Varning: nej | Ja, märkt | Ja | Nej |
| Tystat | Nej | Ja, sektionen "Tystade" | Nej | Nej |

### 4.3 Regler som väljer ut enheter

| Regel | Urval | Nivå | Område |
|---|---|---|---|
| `tillganglighet` | `light` (ej grupper), `switch`, `camera`, `sensor`/`binary_sensor` med rum. Undantag: etiketten `diagnostik_ignorera`. | `kritisk` → fel, annars varning | från domän och rum |
| `farskhet` | Mätande givare (`device_class` temperature, humidity, illuminance) med rum som inte har rapporterat på 60 min | varning | givare |
| `batteri` | `device_class: battery` under 20 % (under 10 % → varning) | info | system |
| `lackage` | `device_class: moisture` = `on` | fel | system |
| `uppdatering` | `update.*` = `on` | info | system |
| `automation_av` | `automation.*` = `off` utan etiketten `medvetet_av` | info | automationer |
| `delsystem` | Befintliga sensorer som `diagnostics_climate_*`, `diagnostics_ventilation`, `lights_debug_*` (`reality_status`), `diagnostics_frigate_health`, temperaturlarm, offlinelarm, `*_reading_missing_alarm` | enligt sensorns läge | respektive |
| `sasong` | Entiteter med etiketten `sasong` övervakas bara när tillhörande säsongsbrytare (t.ex. `input_boolean.christmas_light`) är på | – | – |

Etiketter som skapas: `kritisk`, `diagnostik_ignorera`, `medvetet_av`, `sasong`.

### 4.4 Entiteter och tjänster som problemregistret ger

| Entitet / tjänst | Syfte |
|---|---|
| `sensor.diagnostik_problem` | Antal aktiva icke-tystade problem. Attribut: `problem` (lista enligt §4.1), `antal_fel`, `antal_varning`, `antal_info`, `tystade` |
| `sensor.diagnostik_<område>` | Högsta nivån i området, och områdets problem |
| `binary_sensor.diagnostik_forsta_sidan` | `on` när det finns nya (okvitterade) fel eller varningar |
| `diagnostik.kvittera` / `kvittera_alla` | Kvittera ett eller alla problem |
| `diagnostik.tysta` | `id`, `tid` (1d/7d/30d/tills_vidare), `anledning` |
| `diagnostik.hav` | Häv tystnad |
| Vakt (YAML) | Fel på första sidan om `sensor.diagnostik_problem` är otillgänglig eller inte har uppdaterats på 15 min |

## 5. Faser

Varje fas kan driftsättas för sig och lämnar systemet i fungerande skick.

### Fas 1 – Rätta buggarna i översikten (YAML, liten)

| # | Åtgärd | Fil |
|---|---|---|
| 1.1 | Ventilation: problem endast vid `Varning`/`Data saknas` | `ui-debug.yaml` |
| 1.2 | Kameror: översikten och rutan använder `diagnostics_frigate_health` i stället för `diagnostics_frigate_security` | `ui-debug.yaml` |
| 1.3 | Ta med `diagnostics_frigate_health` i `system_health` | `packages/system/diagnostics.yaml` |
| 1.4 | Ta bort dubbelräkningen av `sensor_freshness` | `packages/system/diagnostics.yaml` |
| 1.5 | `binary_sensor.updater` → antal `update.*` = `on` | `packages/system/diagnostics.yaml` |
| 1.6 | Visa temperaturlarm, offlinelarm och avläsningslarm i översikten | `ui-debug.yaml` |
| 1.7 | `monitor_esphome_nodes`: koppla in den eller ta bort brytaren | `packages/system/diagnostic_controls.yaml` |

**Klart när:** översikten bara visar verkliga problem (kontrolleras live) och L0-testerna passerar.

**Status 2026-12-12: genomförd, committad på b12.** 1.1–1.7 gjorda. Den samlade problemlistan, avläsningslarmen, uppdateringarna och temperaturkontrollen ligger i `custom_templates/diagnostik.jinja`. Där finns även tillägg som inte stod i planen:
- Temperaturlarmet hoppar över tystade givare. Frys och kyl finns inte längre som entiteter och gav ett permanent falskt `Data saknas`.
- Larmvillkor har nu företräde framför `Data saknas`. Tidigare dolde en saknad givare ett verkligt larm.
- `system_health` räknade klimatzoner och belysningsgrupper två gånger. Varje källa räknas nu en gång.
- Översikten visar uppdateringar som en info-rad.

Fynd att ta hand om senare:

| Fynd | Fas |
|---|---|
| `diagnostics_offline_alerts` (device_tracker) visar OK medan nätverkshälsan visar Raspberry Pi Flightradar24 offline. Två källor för samma sak. | 4 |
| Temperaturlarmets regeltext för förrådet säger "när ute är under 5 °C", men villkoret saknar utetemperatur (FRS-S-KV-02) | 4 |
| `sensor.frys_temperature` och `sensor.kyl_temperature` finns inte. Byt källa eller ta bort. | 2 |
| Frigate-sensorer loggar `value_json is undefined` (cam9/cam10) | separat |

### Fas 2 – Datagrund: rum och etiketter (HA-registret, engångsjobb)

| # | Åtgärd |
|---|---|
| 2.1 | Skapa etiketterna `kritisk`, `diagnostik_ignorera`, `medvetet_av`, `sasong` |
| 2.2 | Föreslå rum för de 50 lamporna utan rum (lista för godkännande), sätt sedan rum |
| 2.3 | Samma sak för övervakningsvärda `sensor`, `binary_sensor`, `switch`, `camera` utan rum |
| 2.4 | Märk kameror, frys/kyl och läckage med `kritisk`, julbelysning med `sasong` |
| 2.5 | Gå igenom de 19 avstängda automationerna. Märk dem med `medvetet_av` eller slå på dem igen. |
| 2.6 | Byt den hårdkodade listan i `diagnostics_automation_drift` mot etiketten `medvetet_av` (`label_entities()`) |
| 2.7 | Valideringsskript `extra/diagnostik_validate.py`: varnar för övervakningsvärda entiteter utan rum och etiketter som inte används. Körs i pre-commit. |

**Klart när:** alla lampor har rum, automationsdrift visar 0 eller bara verkliga avvikelser, och valideringen är grön.

**Status 2026-12-12: nästan klar.**
- 2.1 Etiketterna finns i HA.
- 2.2 23 lampor fick rum. Fasad-, trädgårds- och spabadsljus hamnade i `Ute`, som de befintliga fasadlamporna. De tre `NOT_USED`-lamporna fick `diagnostik_ignorera`. Kvar: `light.lightbulb` (IKEA E14, unavailable, okänd plats). Grupper och YAML-lampor utan `unique_id` (`rum_andreas`, `funktion_hall_tak`, `vardagsrum_fonster_ljusstake` och alla `scenario_*`/`rum_*`/`omrade_*`) finns inte i registret och kan inte få rum. Valideringen hoppar över dem.
- 2.3 Inte gjord. Sensorer, kameror och switchar utan rum tas när reglerna i fas 3 behöver dem.
- 2.4 `kritisk`: `binary_sensor.diskmaskin_lackage`, huvudströmmen för varje Reolink-kamera (`kamera5_fluent`, `kamera6_fluent`, `kamera8/9/10_hog_klarhet`) och `camera.cam5`. `sasong`: julstjärnor, jullampa, gran och Louise julstjärna (light + switch). Frys- och kylgivarna finns inte i registret och kunde inte märkas.
- 2.5 27 automationer fick `medvetet_av`. Det är de 24 avstängda och de 3 `animal_*` som Frigate-paketet slår av och på.
- 2.6 `diagnostics_automation_drift` väljer via etiketter (makrot `automation_drift()`). 318 rester i registret (restored, unavailable) räknas som info i `orphaned_count`.
- 2.7 `extra/diagnostik_validate.py` körs i pre-commit och läser bara entitets-, enhets- och etikettregistret.
- Tillägg: regeln `leaks()` (alla `moisture`-givare som är på) visas först i översikten och i `system_health`. Den saknades helt. Tidigare kontrollerades bara att läckagegivaren var tillgänglig.

Nya fynd:
- `binary_sensor.diskmaskin_lackage` har varit `on` sedan 2026-12-11 21:07 svensk tid.
- `camera.cam6/8/9/10` (Frigate) var rester i registret och togs bort 2026-12-13. Frigate levererar övriga entiteter (43 per kamera) för alla fem kamerorna, men videoström bara för cam5. Dashboards använder Reolinks strömmar.
- 318 borttagna automationer låg kvar i entitetsregistret och togs bort 2026-12-13.
- `light.lightbulb` kommer från IKEA-hubben via HomeKit och tas bort i IKEA-appen.
- Frys och kyl får nya givare senare. Då ska de märkas `kritisk` och få rum.
- Läckagegivaren vid diskmaskinen visar läckage även i IKEA-appen utan att det läcker. Givaren behöver felsökas eller bytas.
- `sensor.frigate_health_cam9` visar `Fel` (hänger ihop med felen om `value_json` för cam9/10).

### Beslutspunkt B-09 – Python-integration eller YAML

Avgörs innan fas 3. Rekommendation: en egen integration `custom_components/diagnostik` för liggare, livscykel och tjänster. Reglernas urval görs på samma sätt i båda fallen.

### Fas 3 – Problemregistrets kärna

| # | Åtgärd |
|---|---|
| 3.1 | Regelfil `diagnostik_regler.yaml` med urvalsregler enligt §4.3 (inga entitetslistor) |
| 3.2 | Utvärdering när tillstånd ändras och var 5:e minut (för färskhet) |
| 3.3 | Liggare för kvittens och tystnad som sparas till disk och överlever omstart |
| 3.4 | Livscykel enligt §4.2 och tjänsterna i §4.4 |
| 3.5 | Entiteterna i §4.4, undantagna från recorder (utom antal) |
| 3.6 | Vakt i YAML |
| 3.7 | Enhetstester för livscykeln (kvittens, påminnelse, problem som slår av och på, tystnad, rensning) |

**Klart när:** testerna passerar och `sensor.diagnostik_problem` visar samma problem som dagens sensorer, plus de nya generella reglerna.

**Status 2026-12-13: klar och i drift.**
- `custom_components/diagnostik/`: `lifecycle.py` (livscykel och liggare, ren Python), `rules.py` (reglerna), `sensor.py`, `binary_sensor.py`, `services.yaml`.
- Regelfil: `packages/system/diagnostik_regler.yaml` (nyckeln `diagnostik:`) med vakten `binary_sensor.diagnostik_vakt`.
- Liggaren sparas i `.storage/diagnostik.liggare` via HA:s Store.
- Utvärdering: vid tillståndsändring (max var 15:e sekund, egna sensorer ignoreras) och var 5:e minut.
- Tjänster: `diagnostik.kvittera`, `kvittera_alla`, `tysta`, `hav`, `utvardera`.
- Enhetstester: `tests/diagnostik/test_lifecycle.py`, 21 tester, alla gröna (`py -m unittest discover -s tests/diagnostik`).
- Nya regler startar på `info`. Undantag: läckage (fel), `automation_av` (varning, som dagens drift) och delsystemen, som behåller dagens nivåer.
- Verifierad live 2026-12-13 efter omstart: vakten OK, regelfel inga. Tysta/häv provat. 41 aktiva problem: 1 fel (läckage), 1 varning (LUMI-batteri 0 %), 39 info (35 enheter som inte svarar, bland annat 13 taklampor i hallen, Harmony Hub, flera Aqara-givare samt delar av Frigate och Reolink).
- Avläsningslarmen för frys och kyl är tystade tills vidare i registret ("Inga givare i frys/kyl ännu"), eftersom Mute Center inte läses förrän i fas 4.2.
- Att göra i fas 4: Frigates enheter (Cam5, Cam6) hamnar i området `givare`, eftersom området väljs efter domän. Lägg till område efter integration (frigate, reolink → kameror).

### Fas 4 – Flytta över områdena

Ordning: givare och nätverk → system (batteri, uppdatering, läckage) → klimat och ventilation → kameror → belysning → automationer.

| # | Åtgärd |
|---|---|
| 4.1 | Aktivera reglerna för området och jämför med den gamla sensorn under några dagar |
| 4.2 | Importera dagens `monitor_*`-läge till liggaren som "tystat tills vidare" med anledningen "migrerad" |
| 4.3 | Ta bort områdets handskrivna entitetslistor i Jinja och dess `monitor_*`-brytare |
| 4.4 | `diagnostics_<område>` ligger kvar som förklaringssensor, utan listor |

**Klart när:** inga `monitor_*`-brytare och inga handskrivna entitetslistor finns kvar i `packages/*/diagnostics.yaml` och `packages/lights/debug.yaml`.

**Status 2026-12-13: givare och nätverk överflyttade (steg 1 av 6).**
- Motorn: tystnad per entitet (`diagnostik.tysta` med `entity_id`). Den gäller också problem som uppstår senare, och ett problem per enhet räknas som tystat när alla dess entiteter är tystade. Nya regeln `natverk`: etiketten `natverksnod` plus ESPHome-enheter. Område efter integration (frigate/reolink → kameror, esphome → nätverk). Färskhetsregeln tar med Tellstick-givare som inte har registerpost, om de har device_class (satt i customize.yaml). Attributet `diagnostik_ignorera: true` i customize.yaml undantar sådana givare. 28 enhetstester.
- `natverksnod` på 10 statusgivare (NAS, Harmony, tre Raspberry Pi, fem kameror). Kamerornas statusgivare har också `kritisk`.
- `diagnostics_sensor_freshness` och `diagnostics_network_health` är förklaringssensorer som läser `sensor.diagnostik_givare` och `sensor.diagnostik_natverk`. Inga listor.
- Borttaget: 12 `monitor_sensor_*`, `monitor_node_nas/harmony_hub/pi_1wire/pi_lux/pi_flightradar` och `monitor_esphome_nodes`. Makrona för temperaturlarm och avläsningslarm läser tystnader från registret (`tystade_entiteter`).
- Mute Center: korten för givare och noder är ersatta av en tabell över det som är tystat i registret, plus skripten `script.diagnostik_tysta` och `script.diagnostik_hav` (tillfälliga tills fas 5).
- Kvar i Mute Center: `monitor_node_kamera_*` (styr notiser i frigate_health.yaml, flyttas i kamerasteget), `monitor_light_*` (belysningssteget) och `monitor_automation_drift`.
- Ändrat beteende: en givare som inte finns alls räknas inte längre som "Data saknas" i temperaturlarmet (frys och kyl). Att en entitet saknas fångar valideringen.
- Verifierat live 2026-12-14 efter omstart: 26 problem (2 fel, 3 varningar, 21 info), 22 tystade, inga regelfel. Mute Center-tystnaderna är migrerade till registret som tystnader per entitet (NAS, sju fönsterlampor, 13 hallglödlampor). Ingen av dem syns längre bland problemen. Raspberry Pi Flightradar24 fångas av den nya nätverksregeln. Frigate-enheterna hamnar under kameror.
- Harmony Hub visades som "svarar inte". Orsaken var sex aktivitetsbrytare som Harmony inte längre skapar (ersatta av `select.harmony_hub_activities`). De är borttagna ur registret. Diskmaskinens läckagesensor larmar falskt och har etiketten `diagnostik_ignorera` tills den är lagad.
- Färskhetsregeln gav falsklarm för beräknade givare (mögelrisk, ljusnivå), som bara rapporterar vid ändring. Nu hoppas plattformar som template, statistics och min_max över (`undanta_plattformar`), och `illuminance` ingår inte längre i standardklasserna.
- Att följa upp: `sensor.ute` (MQTT från Pi) saknade data direkt efter omstarten.
- Nästa steg, efter några dagars jämförelse: system → klimat och ventilation → kameror → belysning → automationer.

### Fas 5 – Diagnostikdashboarden

| # | Åtgärd |
|---|---|
| 5.1 | Översikt överst: räknare för fel, varning och info (klick filtrerar), områdesrutor färgade efter nivå |
| 5.2 | Problemlista sorterad efter nivå och grupperad per område. Varje rad har länk till vyn och entitetens info. |
| 5.3 | Åtgärdspanel: väljare med aktiva problem (fylls automatiskt) + Kvittera / Tysta 1d/7d/30d/tills vidare / Häv + fält för anledning |
| 5.4 | Sektionen "Tystade": anledning, slutdatum, om felet fortfarande är aktivt, förslag att häva |
| 5.5 | Mute Center ersätts av 5.3–5.4 |

### Fas 6 – Första sidan

| # | Åtgärd |
|---|---|
| 6.1 | Villkorskort överst, synligt när `binary_sensor.diagnostik_forsta_sidan` är `on`: "2 fel, 1 varning" + de nya problemens titlar, länk till `/lovelace-debug/overview`, knappen "Kvittera alla" |
| 6.2 | Diskret indikator när det finns kvitterade men aktiva fel |
| 6.3 | Ingenting visas när allt är OK eller kvitterat |

### Fas 7 – Notiser

| # | Åtgärd |
|---|---|
| 7.1 | Push-notis vid nytt fel, med knapparna "Kvittera" och "Tysta 7 d" |
| 7.2 | Påminnelse när kvittensen för ett fel löper ut |
| 7.3 | Gå igenom befintliga notiser (temperatur, offline, avläsning saknas, Frigate-hälsa) så att samma problem inte notifieras två gånger |

### Fas 8 – Dokumentation och test

| # | Åtgärd |
|---|---|
| 8.1 | FRS: nya krav för problemregister, nivåer, kvittens/tystnad, första sidan. Ersätter FRS-S-GI-03 (brytare per entitet). |
| 8.2 | SRS: regler, entiteter, tjänster, liggare |
| 8.3 | TEST_L0: valideringsskriptet och enhetstester. TEST_L1: "tvinga fel → syns på rätt nivå på båda sidorna → kvittera → tysta → åtgärda" per område |

## 6. Risker

| Risk | Åtgärd |
|---|---|
| Problemregistret kraschar och allt blir tyst | Vakt i YAML (§4.4) |
| Regler med brett urval ger mycket brus från början | Fas 2 före fas 3. Nya regler startar på nivån `info` och höjs efter genomgång. |
| HA:s API ändras (om Python) | Liten yta, enhetstester, kontroll vid varje HA-uppgradering |
| Liggaren växer | Automatisk rensning av borttagna entiteter och åtgärdade problem |
| Dubbla notiser under övergången | Fas 7.3 |

## 7. Nästa steg

Fas 1 och fas 2.1 kan börja direkt och är oberoende av B-09.
