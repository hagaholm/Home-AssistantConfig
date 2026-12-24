# L1-test – Belysning

**Nivå L1: funktionell verifiering i drift.** Testerna körs i Home Assistant mot de riktiga lamporna och givarna. L0 ska vara godkänd först.

| | |
|---|---|
| Version | 0.2 (utkast) |
| Datum | 2026-12-24 |
| Verifierar | [SRS.md](SRS.md) och [FRS.md](FRS.md) |
| Föregående nivå | [TEST_L0.md](TEST_L0.md) |

## 1. Förutsättningar

- [TEST_L0.md](TEST_L0.md) är godkänd för samma commit, och L0-L-09 visar `OK` för alla områden.
- Testerna för utebelysning körs när det är mörkt ute, om inget annat anges.
- Hushållet vet att lamporna kommer att tändas och släckas.

## 2. Metoder

| Metod | Hur | Används till |
|---|---|---|
| **A – Flytta gränsen** | Ändra ett `input_number` (t.ex. `ljusstyrka_40`) så att aktuell lux hamnar på önskad sida. | Trädgård, Uterum, Spabad, Fasad, ljusflaggor |
| **B – Sätt tillstånd** | Utvecklarverktyg → Tillstånd → **Ange tillstånd**. Skrivs över när givaren rapporterar nästa gång. | Närvaro, rörelse, kameror, arbetsdag, uterumstemperatur, lux |
| **D – Slå om en flagga** | Slå på eller av `input_boolean.morning_light_on`, `daylight_on`, `awaylight_on`, `kitchen_light_on` eller `christmas_light`. Ljusautomationerna kan slå tillbaka flaggan nästa gång luxen passerar en gräns. | Inne, Kök |
| **C – Verklig händelse** | Gå in i rummet, gå och lägga dig, lämna huset. | Hemstatus, rörelse |

**Hemstatus.** Att ändra `input_select.home_status` påverkar mer än belysningen:

- **Sover** stänger av TV, stereo och subbas och ändrar kamerornas larmläge.
- **Borta** startar kamerornas bortalarm och notiser.

Testa därför Sover vid läggdags och Borta när alla faktiskt går hemifrån (metod C), eller stäng av kamerornas bortalarm under testet. Sätt aldrig `group.track_for_home_devices` med metod B.

**Tid på dygnet.** Inne, Trädgård, Uterum och Spabad har tidsfönster som inte går att flytta. Testfallen anger när de ska köras.

## 3. Avläsning

För varje steg läses läget (`input_select`), lamporna och debugsensorn `sensor.lights_debug_<område>` (attributen `reason` och `why_not`). Vid oväntat utfall: automationens spårning.

## 4. Testfall

### 4.1 Gemensamt

#### L1-L-GE-01 Manuellt val tänder och släcker

- **Krav:** SRS 2 · FRS-L-ALL-01
- **Steg:** För varje område: välj varje alternativ i `input_select` i tur och ordning.
- **Förväntat:** Lamporna motsvarar valt läge enligt SRS (nivåtabellerna) inom 3 s.

#### L1-L-GE-02 Automatik av

- **Krav:** SRS-L-GE-01 · FRS-L-ALL-02
- **Steg:** Stäng av automatiken för ett område. Välj ett läge manuellt. Ändra en indata som enligt reglerna ger ett annat läge (t.ex. metod A).
- **Förväntat:** Läget ligger kvar. När automatiken slås på igen och indata ändras nästa gång tar reglerna över.

#### L1-L-GE-03 Omstart

- **Krav:** SRS-L-GE-01 · FRS-L-ALL-04
- **Steg:** Starta om Home Assistant.
- **Förväntat:** Inom 1 min efter start visar L0-L-09 `OK` för alla områden. Automatikflaggorna är på (AVV-L-10).

#### L1-L-GE-04 Återställ alla

- **Krav:** SRS-L-GE-02 · FRS-L-ALL-05
- **Steg:** Välj fel läge manuellt i tre områden. Kör `script.lights_set_correct_modes`.
- **Förväntat:** Alla tre får det läge reglerna anger.

#### L1-L-GE-05 Otillgänglig lampa

- **Krav:** SRS-L-NF-04 · FRS-L-KV-02
- **Metod:** C (dra ur en lampa) eller B (`light.<lampa>` = `unavailable`)
- **Steg:** Gör en lampa i köket (t.ex. `light.kok_vitrinskap`) otillgänglig och välj 100 %. Gör om med en lampa i fasaden.
- **Förväntat:** Övriga lampor tänds. Ingen notis, eftersom otillgängliga mål inte räknas. `sensor.diagnostics_lights_health` = `Fel` om lampan övervakas. Innebelysningens scener täcks inte än (AVV-L-14).

#### L1-L-GE-06 Hälsostatus vid avvikelse

- **Krav:** SRS-L-GE-03 · FRS-L-ALL-07
- **Steg:** Med Inne i läge Släckt: tänd en lampa i scenen manuellt.
- **Förväntat:** `sensor.lights_debug_inside` → `reality_status` börjar med "Avvikelse:". Hälsan = `Varning`.

#### L1-L-GE-07 Hemstatus ändras inte av ljusval

- **Krav:** SRS-L-IN-03 · FRS-L-ALL-11
- **Metod:** C, vid läggdags
- **Steg:** När hemstatus är Sover: tryck på "Dagbelysning" eller välj Dag.
- **Förväntat enligt FRS:** hemstatus förblir Sover. **Känd avvikelse AVV-L-01:** hemstatus blir Hemma. Återställ hemstatus efteråt.

#### L1-L-GE-08 Media av vid Sover

- **Krav:** SRS-L-GE-04 · FRS-L-ALL-10
- **Metod:** C, vid läggdags
- **Förväntat:** Harmony av; efter 15 s är stereo, TV och subbas av.

#### L1-L-GE-09 Bryggan tappar anslutningen

- **Krav:** SRS-L-GE-06 · FRS-L-KV-02, FRS-L-KV-05
- **Metod:** C. Dra ur strömmen till DIRIGERA (eller nätverkskabeln).
- **Steg:** 1. Med köket släckt: dra ur DIRIGERA och välj 100 % i `light_kitchen`. Sätt tillbaka DIRIGERA efter cirka 10 s. 2. Gör om, men låt DIRIGERA vara frånkopplad i 2 min.
- **Förväntat:** Steg 1: lamporna tänds när DIRIGERA är tillbaka, inom cirka 30 s från valet. Spårningen av `reliable_power_command` visar mer än ett varv i `repeat`. Steg 2: efter 4 försök (cirka 35 s) en notis "Ljus svarade inte" och en varning från `custom.reliable_power_command` i loggen. Stäng notisen efteråt.

#### L1-L-GE-10 Snabba lägesändringar

- **Krav:** SRS-L-GE-07 · FRS-L-KV-04
- **Steg:** Kör en sekvens utan paus i skriptredigeraren (kör utan att spara): `input_select.select_option` på `input_select.light_kitchen` med Släckt och direkt därefter med 100%. Gör om med `input_select.light_inside`: Släckt och direkt Morgon eller Dag.
- **Förväntat:** Lamporna hamnar i det senare läget. Ingen "Already running" för lägesautomationerna i systemloggen.

### 4.2 Ljusnivåer

#### L1-L-LUX-01 Tänd- och släckgräns

- **Krav:** SRS-L-LUX-02 · FRS-L-LUX-01
- **Metod:** A, med köksgivaren
- **Steg:** 1. Notera `sensor.kokets_ljusniva`. 2. Sätt `inside_daylight_on` över värdet (inom tillåtet intervall) och vänta 2,5 min. 3. Sätt tillbaka, och sätt `inside_daylight_off` under värdet och vänta 2,5 min.
- **Förväntat:** Steg 2: `input_boolean.daylight_on` slås på efter 2 min. Steg 3: den slås av efter 2 min. Om gränsens intervall inte räcker: använd utegivarens gränser (`daylight_on`/`daylight_off`), som slår om direkt.

#### L1-L-LUX-02 Strålkastare påverkar inte luxen

- **Krav:** SRS-L-LUX-01 · FRS-L-LUX-03
- **Metod:** C, när det är mörkt
- **Steg:** Tänd `light.stralkastare_husgavel`. Följ `sensor.ljusstyrka` och `sensor.ljusstyrka_measured` i 1 min. Släck.
- **Förväntat:** `sensor.ljusstyrka` står still medan strålkastaren är tänd och 10 s efter att den släckts, även om mätvärdet stiger.

#### L1-L-LUX-03 Utegivaren saknar värde

- **Krav:** FRS-L-ALL-08
- **Metod:** B
- **Steg:** När det är ljust och flaggorna är av: sätt `sensor.ljusstyrka` = `unavailable`.
- **Förväntat enligt FRS:** flaggorna ändras inte. **Känd avvikelse AVV-L-03:** köks-, morgon-, dag- och bortaflaggan slås på. Slå av dem efteråt.

### 4.3 Inne

Kör med `lights_auto_inne` på och utan paus.

| Test | Krav | När | Steg | Förväntat läge |
|---|---|---|---|---|
| L1-L-IN-01 | SRS-L-IN-01 regel 4 · FRS-L-IN-01 | 05–09, Hemma | D: `morning_light_on` på | Morgon |
| L1-L-IN-02 | regel 6 · FRS-L-IN-02 | 09–05, Hemma | D: `daylight_on` på | Dag |
| L1-L-IN-03 | regel 7 · FRS-L-IN-03 | 09–05, Hemma | D: `daylight_on` av, `christmas_light` på | Fönster |
| L1-L-IN-04 | regel 8 · FRS-L-IN-06 | 09–05, Hemma | D: `daylight_on` och `christmas_light` av | Släckt |
| L1-L-IN-05 | regel 2, 3 · FRS-L-IN-05 | Sover (C) | B: `binary_sensor.kok_narvaro` på, sedan av; `daylight_on` på | Natt, sedan Släckt |
| L1-L-IN-06 | regel 1 · FRS-L-IN-04 | Borta 08–22 (C) | D: `awaylight_on` på | Borta, tidigast 60 s efter att Borta sattes |
| L1-L-IN-07 | regel 1 · FRS-L-IN-04 | Borta efter 22:00 (C) | – | Släckt |

#### L1-L-IN-08 Kväll ligger kvar

- **Krav:** SRS-L-IN-02 · FRS-L-IN-07
- **Steg:** Hemma, Dag. Välj Kväll manuellt. Slå om `daylight_on` av och på.
- **Förväntat:** Kväll ligger kvar. `manual_evening_lock` = true i debugsensorn. När hemstatus blir Sover blir läget Släckt eller Natt.

#### L1-L-IN-09 Förmiddag och Arbete tas tillbaka

- **Krav:** SRS-L-IN-02 · FRS-L-IN-07
- **Steg:** Hemma, Dag. Välj Arbete. Slå om `daylight_on` av och på.
- **Förväntat:** Läget går tillbaka till Dag när den önskade sensorn ändras.

#### L1-L-IN-10 Paus efter 09:00

- **Krav:** SRS-L-IN-01 regel 5 · FRS-L-IN-08
- **När:** 09–05, Hemma
- **Steg:** Slå på `inside_pause_day_window_transition`. Välj Arbete. Slå om `daylight_on` av och på (på sist).
- **Förväntat:** Arbete ligger kvar så länge `daylight_on` är på.

#### L1-L-IN-11 Julläge

- **Krav:** SRS-L-IN-03 · FRS-L-ALL-09
- **Steg:** Aktivera scenen "Lighting Christmas Mode". Välj Dag. Aktivera "Lighting Standard Mode" och välj Dag igen.
- **Förväntat:** Första gången tänds julscenen (`daylights_christmas_on`), andra gången standardscenen.

#### L1-L-IN-12 TV-ljusläge

- **Krav:** SRS-L-IN-04 · FRS-L-IN-09
- **Steg:** Med Dag: slå på `tv_light_mode`, sedan av.
- **Förväntat:** På: vardagsrummets skänk, vagn och fönster 30 %, hallbyrå 25 %. Av: Dag-scenen tillbaka. (Hemstatus sätts till Hemma, AVV-L-01.)

#### L1-L-IN-13 TV-ljusläge av när inte Hemma

- **Krav:** SRS-L-IN-04 · FRS-L-IN-09
- **Steg:** Med Hemma och Dag: slå på `tv_light_mode`, sätt hemstatus till Sover. Upprepa med Borta, och med Kväll i stället för Dag.
- **Förväntat:** `tv_light_mode` slås av och TV-lamporna släcks. Hemstatus ligger kvar på Sover respektive Borta. Innebelysningen följer resolvern.

### 4.4 Kök

Läge `kitchen_light_mode` = Automatisk. Zon 1 = `..._presence_sensor_1`, zon 2/3 = `..._2`/`..._3`.

#### L1-L-KO-01 Användarlägen

- **Krav:** SRS-L-KO-01 · FRS-L-KO-01, FRS-L-KO-07
- **Steg:** Välj På, sedan Av, försök välja 50 % i `light_kitchen`, välj sedan Automatisk.
- **Förväntat:** På: 100 % och `lights_auto_kok` av. Av: släckt och auto av; valet av 50 % återställs till Släckt. Automatisk: auto på och nivån enligt reglerna.

#### L1-L-KO-02 Nivåer efter närvaro

- **Krav:** SRS-L-KO-02 · FRS-L-KO-02–05
- **Metod:** B + D (eller C genom att gå in i köket)

| Steg | Förutsättning | Åtgärd | Förväntat |
|---|---|---|---|
| 1 | Hemma, `kitchen_light_on` på | Zon 1 och zon 2 på | 100% |
| 2 | Hemma, `kitchen_light_on` av, `morning_light_on` på, nivå Släckt | Zon 1 på | 50% |
| 3 | Sover (C) | Zon 1 på | 25% |

#### L1-L-KO-04 Bänken rapporteras före hela köket

- **Krav:** SRS-L-KO-02 regel 1 · FRS-L-KO-02 (AVV-L-12)
- **Metod:** B
- **Steg:** Med 100 % och zon 2 och 3 av: sätt zon 1 = off. Inom 1 min: sätt zon 3 = on (zon 1 fortfarande off).
- **Förväntat:** Nivån ligger kvar på 100 % och lamporna är tända. `sensor.lights_debug_kitchen` visar 100 % och `presence_any` = true. Släck genom att sätta zon 3 = off; köket släcks efter 1 min.

#### L1-L-KO-03 Släckning när köket blir tomt

- **Krav:** SRS-L-KO-03 · FRS-L-KO-06
- **Steg:** 1. Med 25 %: sätt zon 1 = off. 2. Med 100 %: sätt zon 1 = off och mät tiden.
- **Förväntat enligt FRS:** steg 1 släcker efter 30 s, steg 2 efter 1 min. **Känd avvikelse AVV-L-02:** steg 2 släcker efter 30 s.

### 4.5 Badrum

Mörkt = `sensor.kokets_ljusniva` under 100. Testa när det är mörkt i köket, eller sätt luxen med metod B.

| Test | Krav | Förutsättning | Åtgärd | Förväntat |
|---|---|---|---|---|
| L1-L-BA-01 | regel 6 · FRS-L-BA-02 | Hemma, mörkt | Ingen rörelse | Dag, spot 20 % |
| L1-L-BA-02 | regel 5 · FRS-L-BA-02 | Hemma, mörkt | B: `binary_sensor.vallhorn_badrum` på | Dag närvaro, 80 % |
| L1-L-BA-03 | regel 6 · FRS-L-BA-04 | Efter L1-L-BA-02 | Rörelse av | Dag efter 60 s |
| L1-L-BA-04 | regel 2 · FRS-L-BA-01 | Hemma | B: `sensor.kokets_ljusniva` = 200 | Släckt |
| L1-L-BA-05 | regel 3, 4 · FRS-L-BA-03 | Sover (C), mörkt | Rörelse på, sedan av | Natt närvaro 2 %, sedan Släckt |

### 4.6 Hall

#### L1-L-HA-01 Fjärrkontroll

- **Krav:** SRS-L-HA-02 · FRS-L-HA-03
- **Steg:** Tryck på och av på fjärrkontrollen i hallen.
- **Förväntat:** 100 %, sedan Släckt.

#### L1-L-HA-02 Nivå följer lampan

- **Krav:** SRS-L-HA-01 · FRS-L-HA-04
- **Steg:** Dimma `light.funktion_hall_tak` till 30 % i appen.
- **Förväntat:** Läget blir 50% och lampan ställs på 50 % (AVV-L-05).

#### L1-L-HA-03 Släck när ingen är hemma

- **Krav:** SRS-L-HA-01 · FRS-L-HA-02
- **Metod:** C (Sover eller Borta)
- **Förväntat:** Halltaket släcks, även när `lights_auto_halltak` är av (AVV-L-04).

### 4.7 Trädgård

Mörkt framkallas med metod A: `ljusstyrka_40` över aktuell lux (och `ljusstyrka_60` över den). Ljust: `ljusstyrka_60` under aktuell lux.

| Test | Krav | När | Förutsättning | Förväntat |
|---|---|---|---|---|
| L1-L-TR-01 | regel 4 · FRS-L-TR-03 | 05–12 | Hemma, mörkt | Tänd: trädgård, Shelly, friggebodens fönster och utelampa |
| L1-L-TR-02 | regel 5 · FRS-L-TR-04 | 12–21 | Hemma, spårning home, mörkt | Tänd |
| L1-L-TR-03 | regel 3 · FRS-L-TR-02 | 21–06 | Spårning home | Släckt |
| L1-L-TR-04 | regel 2 · FRS-L-TR-01 | Valfri | Ljust | Släckt |
| L1-L-TR-05 | regel 6 · FRS-L-TR-04 | Efter 12, alla borta (C) | Mörkt | Tänd, även efter 21:00 |

### 4.8 Uterum

| Test | Krav | När | Förutsättning / åtgärd | Förväntat |
|---|---|---|---|---|
| L1-L-UT-01 | SRS-L-UT-01 · FRS-L-UT-01 | 12:00–21:45 | Hemma, spårning home; A: `ljusstyrka_150` och `ljusstyrka_200` över lux; B: `sensor.uterum_temperatur` = 19 | Tänd (LED, fotogenlampa, fönster 80 %) |
| L1-L-UT-02 | FRS-L-UT-01 | Efter L1-L-UT-01 | B: temperatur = 16 | Fönsterbelysning |
| L1-L-UT-03 | FRS-L-UT-02 | Valfri | A: `ljusstyrka_200` under lux | Släckt |
| L1-L-UT-04 | FRS-L-UT-03 | Valfri | Tänd LED-lampan i appen | Läget blir Tänd efter 3 s och alla tre lampor tänds |
| L1-L-UT-05 | FRS-L-UT-04 | Valfri | A: `ljusstyrka_200` över lux så att läget är Fönsterbelysning, slå sedan på `christmas_light` | Släckt, fönstret släcks |
| L1-L-UT-06 | FRS-L-UT-04 | Valfri | `christmas_light` på: tänd LED-lampan i appen | Läget blir Tänd efter 3 s och alla tre lampor tänds |
| L1-L-UT-07 | FRS-L-UT-04 | Efter L1-L-UT-06 | Släck LED och fotogenlampa i appen | Läget blir Släckt och fönstret släcks |

L1-L-UT-01 – 04 körs med `christmas_light` av.

### 4.9 Spabad

| Test | Krav | När | Förutsättning / åtgärd | Förväntat |
|---|---|---|---|---|
| L1-L-SP-01 | regel 4 · FRS-L-SP-01 | 12:00–21:45 | Spårning home; B: `binary_sensor.workday_tomorrow` = off; A: `ljusstyrka_5` över lux | Tänd, 40 % |
| L1-L-SP-02 | regel 3 · FRS-L-SP-02 | Efter 22:00 | B: arbetsdag i morgon = on | Släckt |
| L1-L-SP-03 | regel 4 · FRS-L-SP-01 | 12:00–21:45 | Som SP-01 men arbetsdag = on | Inte tänd |
| L1-L-SP-04 | FRS-L-SP-02 | Valfri | B: arbetsdag = `unavailable`, sedan som SP-01 | Tänd (AVV-L-08) |

### 4.10 Fasad

| Test | Krav | Förutsättning / åtgärd | Förväntat |
|---|---|---|---|
| L1-L-FA-01 | regel 4 · FRS-L-FA-04 | Hemma; A: `ljusstyrka_40` och `ljusstyrka_60` över lux, vänta 2 min | Morgon/Kväll |
| L1-L-FA-02 | regel 2 · FRS-L-FA-02 | B: `binary_sensor.cam10_person_occupancy` = on | Person upptäckt (fullt ljus) direkt |
| L1-L-FA-03 | FRS-L-FA-02 | Efter FA-02: kameran = off, vänta 30 s | Morgon/Kväll (mörkt). Gör om med lux mellan 40 och 60: också Morgon/Kväll (regel 5) |
| L1-L-FA-04 | regel 3 · FRS-L-FA-03 | Sover (C), inte ljust | Natt: friggebod och entré av, förråd 45 %, tvättstuga 65 % |
| L1-L-FA-05 | regel 1 · FRS-L-FA-01 | A: `ljusstyrka_60` under lux, vänta 2 min | Släckt |

## 5. Spårbarhet

| FRS | SRS | L1-test |
|---|---|---|
| FRS-L-ALL-01 | SRS 2 | L1-L-GE-01, L1-L-GE-10 |
| FRS-L-ALL-02 | SRS-L-GE-01 | L1-L-GE-02 |
| FRS-L-ALL-04 | SRS-L-GE-01 | L1-L-GE-03 |
| FRS-L-ALL-05 | SRS-L-GE-02 | L1-L-GE-04 |
| FRS-L-ALL-07 | SRS-L-GE-03 | L1-L-GE-05, L1-L-GE-06 |
| FRS-L-ALL-08 | SRS-L-NF-05 | L1-L-LUX-03 |
| FRS-L-ALL-09 | SRS-L-IN-03 | L1-L-IN-11 |
| FRS-L-ALL-10 | SRS-L-GE-04 | L1-L-GE-08 |
| FRS-L-ALL-11 | SRS-L-IN-03 | L1-L-GE-07 |
| FRS-L-LUX-01 – 03 | SRS-L-LUX-01, 02 | L1-L-LUX-01, L1-L-LUX-02 |
| FRS-L-IN-01 – 09 | SRS-L-IN-01 – 04 | L1-L-IN-01 – 12 |
| FRS-L-KO-01 – 07 | SRS-L-KO-01 – 03 | L1-L-KO-01 – 04 |
| FRS-L-BA-01 – 04 | SRS-L-BA-01 | L1-L-BA-01 – 05 |
| FRS-L-HA-01 – 04 | SRS-L-HA-01, 02 | L1-L-HA-01 – 03 |
| FRS-L-TR-01 – 04 | SRS-L-TR-01 | L1-L-TR-01 – 05 |
| FRS-L-UT-01 – 04 | SRS-L-UT-01 | L1-L-UT-01 – 07 |
| FRS-L-SP-01 – 02 | SRS-L-SP-01 | L1-L-SP-01 – 04 |
| FRS-L-FA-01 – 04 | SRS-L-FA-01 | L1-L-FA-01 – 05 |
| FRS-L-KV-01 | SRS-L-NF-03 | L0-L-09, L1-L-GE-01 |
| FRS-L-KV-02 | SRS-L-NF-04, SRS-L-GE-06 | L1-L-GE-05, L1-L-GE-09 |
| FRS-L-KV-04 | SRS-L-GE-07, SRS-L-NF-07 | L1-L-GE-10, L1-L-KO-04 |
| FRS-L-KV-05 | SRS-L-GE-06 | L1-L-GE-09 |

FRS-L-ALL-03 och FRS-L-ALL-06 verifieras i L0 (L0-L-04, L0-L-07, L0-L-09).

## 6. Efter testet

- [ ] Alla `input_number` för lux har värdena från före testet (eller standard efter omstart).
- [ ] Alla `lights_auto_*` är på och `kitchen_light_mode` = Automatisk.
- [ ] `inside_pause_day_window_transition` och `tv_light_mode` är av.
- [ ] `christmas_light` har sitt tidigare värde.
- [ ] Ljusflaggorna stämmer med aktuell lux (kör vid behov L1-L-GE-04).
- [ ] Hemstatus stämmer med verkligheten.
- [ ] L0-L-09 visar `OK` för alla områden.

## 7. Testprotokoll

### Delverifiering 2026-12-24 (branch `b12`, ocommittade ändringar)

L1-fallen ovan har inte körts. Följande prövades i drift med mål som inte påverkar hushållet:

| Vad | Utfall | Kommentar |
|---|---|---|
| `reliable_power_command`, normalfall | OK | Släckning av redan släckta kökslampor: arbetaren fick lista och data rätt, kontrollen godkände direkt. |
| Avbrott när anroparen stoppas (SRS-L-GE-06) | OK | Tillfälligt testskript (`restart`) som anropade ett omöjligt kommando; när det stoppades avslutades även omförsöken. Testskriptet borttaget. |
| Felgrenen (SRS-L-GE-06) | OK | Ett försök mot ett mål som inte kan ändras gav varning i loggen och notis. Notisen stängd. |
| `goodnight_verify` | OK | Körd på dagen; hoppade över zoner som inte var Släckt, inga fel. |

| Test | Utfall | Kommentar |
|---|---|---|
| L1-L-GE-01 – 10 | | |
| L1-L-LUX-01 – 03 | | |
| L1-L-IN-01 – 12 | | |
| L1-L-KO-01 – 04 | | |
| L1-L-BA-01 – 05 | | |
| L1-L-HA-01 – 03 | | |
| L1-L-TR-01 – 05 | | |
| L1-L-UT-01 – 07 | | |
| L1-L-SP-01 – 04 | | |
| L1-L-FA-01 – 05 | | |

Branch/commit: ______ Datum: ______ Utförd av: ______
