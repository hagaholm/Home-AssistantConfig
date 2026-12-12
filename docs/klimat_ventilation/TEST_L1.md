# L1-test – Klimat och ventilation

**Nivå L1: funktionell verifiering i drift.** Testerna körs i Home Assistant mot de riktiga entiteterna. Pluggar och relä slås av och på, och notiser skickas. L0 ska vara godkänd först.

| | |
|---|---|
| Version | 0.1 (utkast) |
| Datum | 2026-11-27 |
| Verifierar | [SRS.md](SRS.md) och [FRS.md](FRS.md) |
| Föregående nivå | [TEST_L0.md](TEST_L0.md) |

## 1. Förutsättningar

- [TEST_L0.md](TEST_L0.md) är godkänd för samma commit.
- Notismottagaren är testarens egen telefon.
- Alla givare har aktuella värden (L0-07 visar `Utan värde: inga`).
- Det är inte så kallt att ett avbrott i värmen på några minuter skadar något. Frostskyddet ska ändå fungera under testet.
- Ingen kör Zwift i förrådet under testet, utom i L1-BP-09.

## 2. Metoder

| Metod | Hur | När |
|---|---|---|
| **A – Flytta gränsen** | Ändra ett `input_number` så att det aktuella mätvärdet hamnar på önskad sida om gränsen. Blueprinten körs direkt när gränsen ändras. | Förstahandsval för Förråd, Garage och ventilationsparametrar. Värdena ligger kvar tills de återställs. |
| **B – Sätt tillstånd** | Utvecklarverktyg → Tillstånd: välj entiteten, skriv nytt tillstånd, **Ange tillstånd**. | När gränsen är fast i YAML (Friggebod, FTX-larm, temperaturlarm) eller för att simulera givarfel. Värdet skrivs över nästa gång givaren rapporterar, så testet måste göras inom givarens rapportintervall. |
| **C – Verklig händelse** | T.ex. en dusch, att lämna huset eller att dra ur en plugg. | När A och B inte går eller när hela kedjan ska provas. |

Om ett värde som ett testfall kräver hamnar utanför helperns tillåtna intervall (t.ex. `forrad_min_temp` max 15 °C) körs testfallet en annan dag eller godkänns genom granskning (L0-14).

**Säkerhet**

- Sätt aldrig `group.track_for_home_devices` med metod B. Det startar alla borta-automationer (ljus, kameror och larm).
- Anteckna alla `input_number`- och `input_boolean`-värden före testet och återställ dem efteråt (se avsnitt 6). En omstart av Home Assistant återställer också gränserna till `initial`.
- Avbryt testet om en plugg inte slår av när den ska. Stäng då av zonens automatik och slå av pluggen manuellt.

## 3. Avläsning

I varje steg läses:

- pluggens eller reläets tillstånd och `last_changed`,
- `input_text.<zon>_klimat_status` (Förråd, Garage),
- automationens spårning (Inställningar → Automationer → ⋮ → Spårningar) när utfallet är oväntat.

`T` och `RH` nedan betyder rummets aktuella temperatur och fukt i början av testfallet.

## 4. Testfall

### 4.1 Styrning via blueprint (Förråd och Garage)

Varje testfall körs en gång per zon. Ersätt `<zon>` med `forrad` eller `garage`. Minsta på- och av-tid: Förråd 15/5 min, Garage 20/10 min. Vänta ut minsta tid före stegen där pluggen ska byta läge, utom i L1-BP-08.

#### L1-BP-01 Automatik av

- **Krav:** SRS-BP-01 · FRS-ALL-07
- **Metod:** A
- **Steg:** 1. Stäng av `input_boolean.<zon>_varme_auto`. 2. Slå på pluggen manuellt. 3. Sätt `<zon>_min_temp` till ett värde under T och vänta 6 min.
- **Förväntat:** Pluggen förblir på. Statustexten ändras inte. Slå sedan på automatiken igen; pluggen styrs då enligt gällande regler inom 1 min.

#### L1-BP-02 Frostskydd

- **Krav:** SRS-BP-02 regel 2 · FRS-FO-01, FRS-GA-01
- **Metod:** A
- **Steg:** 1. Pluggen är av sedan minst minsta av-tid. 2. Sätt `<zon>_min_temp` = T + 1 (avrundat uppåt till steget 0,5).
- **Förväntat:** Pluggen slås på inom 1 min. Status: `PÅ - Frostskydd: under <min> °C`.

#### L1-BP-03 Värm klart (hysteres)

- **Krav:** SRS-BP-02 regel 6
- **Metod:** A
- **Steg:** Direkt efter L1-BP-02: sätt `<zon>_min_temp` = T − 0,5. Kontrollera att RH < `<zon>_rh_till`.
- **Förväntat:** Pluggen förblir på. Status: `PÅ - Värmer upp till <min + hysteres> °C`.

#### L1-BP-04 Maxtemp

- **Krav:** SRS-BP-02 regel 4 · FRS-FO-03, FRS-GA-03
- **Metod:** A
- **Steg:** Pluggen på sedan minst minsta på-tid. Sätt `<zon>_min_temp` till standard och `<zon>_max_temp` = T − 0,5 (minst min + 0,5). Sätt `<zon>_rh_till` = RH − 2 så att torkregeln skulle vilja ha på.
- **Förväntat:** Pluggen slås av. Status: `AV - Maxtemp <max> °C nådd`. Max går före torkning.

#### L1-BP-05 Torka

- **Krav:** SRS-BP-02 regel 5 · FRS-FO-02, FRS-GA-02
- **Metod:** A
- **Steg:** Pluggen av sedan minst minsta av-tid. `<zon>_max_temp` till standard (över T). Sätt `<zon>_rh_fran` = RH − 5 och `<zon>_rh_till` = RH − 2.
- **Förväntat:** Pluggen slås på. Status: `PÅ - Torkar: RH över <rh_till> %`.

#### L1-BP-06 Torka klart

- **Krav:** SRS-BP-02 regel 7
- **Metod:** A
- **Steg:** Direkt efter L1-BP-05: sätt `<zon>_rh_till` = RH + 3 (RH-stopp ligger kvar under RH).
- **Förväntat:** Pluggen förblir på. Status: `PÅ - Torkar ner till <rh_fran> %`.

#### L1-BP-07 Inom mål

- **Krav:** SRS-BP-02 regel 9
- **Metod:** A
- **Steg:** Efter minsta på-tid: sätt `<zon>_rh_fran` = RH + 1 och `<zon>_rh_till` = RH + 5. Min under T − hysteres, max över T.
- **Förväntat:** Pluggen slås av. Status: `AV - Inom mål (<min>-<max> °C, RH under <rh_till> %)`.

#### L1-BP-08 Minsta på- och av-tid

- **Krav:** SRS-BP-03, SRS-BP-04 · FRS-FO-06, FRS-GA-04
- **Metod:** A
- **Steg:** 1. Utgå från L1-BP-07 (pluggen nyss avslagen). 2. Sätt direkt `<zon>_min_temp` = T + 1. 3. Notera tiden. 4. När pluggen har slagits på: sätt direkt `<zon>_min_temp` till standard och `<zon>_rh_till` över RH.
- **Förväntat:** Efter steg 2 är pluggen av och status slutar med `(väntar på minsta av-tid)`. Pluggen slås på vid nästa 5-minuterskörning efter att minsta av-tid har gått. Efter steg 4 är pluggen på med `(väntar på minsta på-tid)` och slås av först när minsta på-tid har gått.

#### L1-BP-09 Paus under Zwift (bara Förråd)

- **Krav:** SRS-BP-02 regel 3 · FRS-FO-04, FRS-KV-01
- **Metod:** C (starta Apple TV) eller B (`sensor.apple_tv` = `Online`)
- **Steg:** 1. Ställ in så att torkregeln vill ha på (som L1-BP-05). 2. Gör Apple TV `Online`. Blueprinten körs vid nästa 5-minuterskörning. 3. Sätt `forrad_min_temp` = T + 1.
- **Förväntat:** Efter steg 2: pluggen av, status `AV - Pausad (sensor.apple_tv)`. Efter steg 3: pluggen på, status `PÅ - Frostskydd …`. Frostskydd går före paus.

#### L1-BP-10 Givarfel med reservdrift

- **Krav:** SRS-BP-02 regel 1, 1b · FRS-FO-05, FRS-GA-05, FRS-KV-01
- **Metod:** B
- **Steg:** 1. Sätt `sensor.<zon>_temperature` = `unavailable`. 2. Läs `sensor.ute` och jämför med reservgränsen (Förråd 3 °C, Garage 0 °C). 3. Sätt även `sensor.ute` = `unavailable`.
- **Förväntat:** Steg 1: om ute < reservgräns blir pluggen på med `PÅ - Givarfel: frostskydd …`, annars av med `AV - Givarfel: ute över …`. Steg 3: pluggen på med `PÅ - Givarfel: frostskydd …`. När givaren rapporterar igen återgår styrningen till normal inom 5 min.

#### L1-BP-11 Fuktgivare saknas

- **Krav:** SRS-BP-02 regel 8
- **Metod:** B
- **Steg:** Min under T − hysteres, max över T. Sätt fuktgivaren (`sensor.forrad_luftfuktighet` eller `sensor.garage_humidity`) = `unavailable`.
- **Förväntat:** Pluggen av (efter minsta på-tid). Status: `AV - Fuktgivare saknas, bara frostskydd`.

#### L1-BP-12 Omstart

- **Krav:** SRS-BP-01 · FRS-ALL-08
- **Metod:** C
- **Steg:** Starta om Home Assistant. Notera pluggens läge och status före och efter.
- **Förväntat:** Gränserna har återställts till `initial`. Inom 5 min stämmer pluggen och statustexten med beslutsordningen för de aktuella mätvärdena.

#### L1-BP-13 Otillgänglig plugg

- **Krav:** SRS-BP-05
- **Metod:** C (dra ur pluggen) eller B (`switch.<plugg>` = `unavailable`)
- **Steg:** Gör pluggen otillgänglig och ändra en gräns så att läget borde bytas.
- **Förväntat:** Automationen avslutas utan fel och statustexten uppdateras. När pluggen är tillbaka styrs den rätt inom 5 min.

### 4.2 Larm för Förråd och Garage

Larmen har varaktigheter på 15 min till 6 h. De korta provas i L1. De långa provas som långtidstest över natten eller godkänns genom granskning (L0-14).

#### L1-LA-01 Förråd för kallt

- **Krav:** SRS-LA-01 `lag_temp` · FRS-FO-07
- **Metod:** A
- **Steg:** Sätt `forrad_min_temp` = T + 3,5 och vänta 16 min.
- **Förväntat:** En notis med rubriken "Förråd - för kallt för färgen", temperatur, RH, ute och statustext. Pluggen går på (frostskydd). Ingen ny notis medan tillståndet består.

#### L1-LA-02 Garage mycket kallt

- **Krav:** SRS-LA-02 `lag_temp` · FRS-GA-07
- **Metod:** A
- **Steg:** Sätt `garage_min_temp` = T + 3,5 och vänta 31 min.
- **Förväntat:** En notis "Garage - mycket kallt" med mätvärden och status.

#### L1-LA-03 För varmt

- **Krav:** SRS-LA-01/02 `hog_temp`
- **Metod:** A, bara när det är under 10 °C ute
- **Steg:** Sätt `<zon>_max_temp` ≤ T − 4,5 (inom intervallet för helpern) och vänta 31 min.
- **Förväntat:** En notis "<Zon> - för varmt". Pluggen är av (maxtemp). Om helperns minsta tillåtna max är för högt för T: godkänn genom granskning.

#### L1-LA-04 Långtidslarm (valfritt, över natten)

- **Krav:** SRS-LA-01 `varme_racker_inte`, `hog_fukt` · SRS-LA-02 `hog_fukt`, `avfuktare_torkar_inte`
- **Metod:** A
- **Steg:** Förråd: `forrad_rh_till` = RH − 11 (3 h). Garage: `garage_rh_till` = RH − 11 (3 h) och låt avfuktaren gå (6 h).
- **Förväntat:** En notis per trigger, med rätt rubrik.

#### L1-LA-05 Mögelvarning (valfritt)

- **Krav:** SRS-LA-03 · FRS-ALL-03
- **Metod:** Verklig händelse eller granskning
- **Steg:** Mögelrisken räknas fram ur givarna och kan inte flyttas med en gräns. Granska automationerna mot SRS-LA-03, eller vänta på verklig hög mögelrisk.
- **Förväntat:** En notis när risken har varit över 50 % i 6 h.

### 4.3 Friggebod

Friggeboden använder blueprinten: kör L1-BP-tester (utom L1-BP-09) även med `<zon>` = friggebod. Givarna är `sensor.friggebod_temperatur` och `sensor.friggebod_luftfuktighet`, pluggen `switch.friggebod_elvarme`.

#### L1-FR-01 Standardvärden

- **Krav:** SRS-BP-06, SRS-FR-01 · FRS-FR-01–04
- **Metod:** C
- **Steg:** Starta om Home Assistant och läs friggebodens gränser och status.
- **Förväntat:** Min 2, max 14, RH 68/62. Status stämmer med mätvärdena inom 5 min.

#### L1-FR-02 Givarfel

- **Krav:** SRS-BP-02 regel 1 · FRS-FR-07
- **Metod:** B
- **Steg:** Sätt `sensor.friggebod_temperatur` = `unavailable`.
- **Förväntat:** Pluggen på om ute < 2 °C (eller okänd), annars av. Status börjar med `Givarfel`.

#### L1-FR-03 Larm för kallt

- **Krav:** SRS-FR-03 `lag_temp` · FRS-FR-05
- **Metod:** A
- **Steg:** Sätt `friggebod_min_temp` = T + 3,5 (om helpern tillåter, annars granskning) och vänta 31 min.
- **Förväntat:** En notis "Friggebod - för kallt". Återställ min till 2.

#### L1-FR-04 Larm hög fukt (valfritt, över natten)

- **Krav:** SRS-FR-03 `hog_fukt`
- **Metod:** A
- **Steg:** Sätt `friggebod_rh_till` = RH − 9 (inom helperns intervall) och vänta 6 h.
- **Förväntat:** En notis "Friggebod - hög luftfuktighet".

### 4.4 Ventilation (FTX)

Läs `switch.shelly1_c45bbe77099d` (relä) och timrarna `timer.timer_humidity_bathroom` och `timer.timer_humidity_bathroom_max_time`. Testa när ingen duschar.

#### L1-VE-01 Snabb fuktökning

- **Krav:** SRS-VE-02 · FRS-VE-01
- **Metod:** B
- **Steg:** Reläet av, ute > −8 °C. Läs RH i `sensor.fukt_badrumsfonster`. Sätt den till RH + 5.
- **Förväntat:** Reläet slås på. Maxtimern startar med `ventilation_max_runtime_minutes`.

#### L1-VE-02 Hög och stigande fukt

- **Krav:** SRS-VE-02 · FRS-VE-02
- **Metod:** B
- **Steg:** Reläet av. Sätt `ventilation_rh_delta_fast` = 20 så att regeln för snabb ökning inte slår till. Höj `sensor.fukt_badrumsfonster` i steg om högst 15 till 69, sedan 70, sedan 72.
- **Förväntat:** Reläet slås på vid 72 (över 70 och ökning ≥ 2), inte vid 69 eller 70. Återställ `ventilation_rh_delta_fast` efteråt.

#### L1-VE-03 Ingen forcering i kyla

- **Krav:** SRS-VE-02 · FRS-VE-03
- **Metod:** A + B
- **Steg:** Reläet av. Sätt `ventilation_outdoor_temp_min_force` över aktuell utetemperatur. Upprepa L1-VE-01.
- **Förväntat:** Reläet förblir av.

#### L1-VE-04 Normal vid låg fukt

- **Krav:** SRS-VE-03 · FRS-VE-04
- **Metod:** B
- **Steg:** Reläet på. Sätt `sensor.fukt_badrumsfonster` = 60.
- **Förväntat:** Reläet slås av. Båda timrarna avbryts (`idle`).

#### L1-VE-05 Maxtid

- **Krav:** SRS-VE-03 · FRS-VE-04
- **Metod:** A + B
- **Steg:** Sätt `ventilation_max_runtime_minutes` = 10. Forcera som i L1-VE-01. Se till att RH stannar över 69 (sätt 75 vid behov).
- **Förväntat:** Reläet slås av efter 10 min.

#### L1-VE-06 Stabil fukt

- **Krav:** SRS-VE-03 · FRS-VE-04
- **Metod:** A + B
- **Steg:** Sätt `ventilation_stable_minutes` = 5. Forcera. Sätt `sensor.fukt_badrumsfonster` = 80. Ändra `sensor.badrum_luftfuktighet` en gång (B), sedan inte mer.
- **Förväntat:** Stabilitetstimern startar med 5 min. Reläet slås av när den är klar. (Se AVV-08 om vilken givare som startar timern.)

#### L1-VE-07 Hela huset fuktigt

- **Krav:** SRS-VE-03 · FRS-VE-04
- **Metod:** A
- **Steg:** Forcera. Sätt `ventilation_house_humidity_diff` så att badrum − diff ≤ vardagsrum (t.ex. 20). Kontrollera att båda givarna har rapporterat de senaste 10 min.
- **Förväntat:** Reläet slås av inom 5 min.

#### L1-VE-08 Relä tillbaka

- **Krav:** SRS-VE-05 · FRS-VE-06
- **Metod:** B
- **Steg:** Maxtimern inaktiv. Sätt reläet till `unavailable`, sedan `on`.
- **Förväntat:** `fan_normal` körs och reläet slås av.

#### L1-VE-09 Larm för till- och frånluft

- **Krav:** SRS-VE-07 · FRS-VE-08
- **Metod:** B
- **Steg:** Aggregatet på. Sätt `sensor.tilluft` = 11. Upprepa med `sensor.tilluft` = 36, `sensor.franluft` = 16 och `sensor.franluft` = 36 (återställ till normalt värde mellan varje).
- **Förväntat:** Varje steg ger en notis och sätter sin flagga. `input_boolean.alarm_ventilation` slås på. `sensor.diagnostics_ventilation` = `Varning`. Nollställ flaggorna manuellt efteråt (AVV-07).

#### L1-VE-10 Fuktlarm när ingen är hemma

- **Krav:** SRS-VE-07 · FRS-VE-08
- **Metod:** C (alla borta), annars granskning
- **Steg:** När alla är borta: forcera som i L1-VE-01.
- **Förväntat:** Notis "Larm! Hög fukt i badrummet …" och flaggan `high_humidity_bathroom_away` på.

#### L1-VE-11 Sommaravstängning

- **Krav:** SRS-VE-06 · FRS-VE-07
- **Metod:** C (sommardag när alla är borta), annars granskning
- **Förväntat:** Aggregatet stängs av när alla fyra villkor är uppfyllda och startar igen när något av dem upphör.

#### L1-VE-12 Återställ standardvärden

- **Krav:** SRS-VE-04 · FRS-VE-05
- **Metod:** Kör `script.ventilation_tuning_reset_defaults`
- **Förväntat:** Alla parametrar i SRS-VE-04 har standardvärdet.

#### L1-VE-13 Luftkvalitet över tid

- **Krav:** SRS-VE-09, SRS-VE-10 · FRS-VE-10, FRS-VE-11
- **Metod:** C, efter minst tre dygn med aggregatet på
- **Steg:** Öppna fliken Badrum & Ventilation.
- **Förväntat:** `diff_mot_franluft` nära 0. Luftkvaliteten har ett värde kring 100 % en vanlig dag och sjunker vid t.ex. matos eller många personer hemma.

#### L1-VE-14 Larm för luftkvalitet

- **Krav:** SRS-VE-10 · FRS-VE-12
- **Metod:** C, efter att normalvärdet finns
- **Steg:** Aggregatet på. Sätt känsligheten till 1,5 och minsta försämring till 5 %. Tillför lösningsmedelsånga (t.ex. handsprit) nära ett frånluftsdon i flera minuter, minst 20 min totalt.
- **Förväntat:** Avvikelsen slår på, `sensor.diagnostics_ventilation` = `Varning`, en notis. Återställ värdena till 3 och 25.

#### L1-VE-15 Reservstyrning vid saknad badrumsgivare

- **Krav:** SRS-VE-11 · FRS-VE-13
- **Metod:** C
- **Steg:** Gör `sensor.fukt_badrumsfonster` otillgänglig (stäng av givaren eller ta ur batteriet) och vänta 10 min. Reläet av, ute > −8 °C. Duscha eller koka vatten nära ett frånluftsdon så att absolut fukt i `sensor.ventilation_utgaende_absolut_fukt` stiger över 1 g/m³ på 5 min.
- **Förväntat:** `binary_sensor.ventilation_reservstyrning` är på och `sensor.diagnostics_ventilation` = `Varning`. Reläet går till på och `input_boolean.ventilation_reserv_forcerad` på. När absolut fukt är tillbaka nära utgångsnivån i 3 min går reläet till av och flaggan av. Annars avslutar maxtimern forceringen. Återställ givaren.

### 4.5 Temperaturlarm

Metod B fungerar bara om givaren inte rapporterar under varaktigheten (10 min). Annars godkänns testet genom granskning.

| Test | Krav | Steg (metod B) | Förväntat |
|---|---|---|---|
| L1-TL-01 | SRS-TL-01 · FRS-TL-01 | `sensor.frys_temperature` = −14, vänta 11 min | Notis "Larm! Frys - hög temperatur" |
| L1-TL-02 | SRS-TL-01 · FRS-TL-01 | `sensor.frys_temperature` = −10, vänta 11 min | Notis "Varning! Frys - hög temperatur" |
| L1-TL-03 | SRS-TL-01 · FRS-TL-02 | `sensor.kyl_temperature` = 12, vänta 11 min | Notis "LARM! Kyl - hög temperatur" |
| L1-TL-04 | SRS-TL-01 · FRS-TL-04 | `sensor.kyl_temperature` = `unavailable`, vänta 11 min | Ingen notis |
| L1-TL-05 | SRS-TL-01 · FRS-OV-02 | `sensor.uterum_temperatur` = 36, vänta 11 min | Notis "LARM! Uterum - hög temperatur" |
| L1-TL-06 | SRS-TL-01 · FRS-TL-03 | `sensor.varmepump_temperature` = 18, vänta 11 min | Notis "Larm! Låg temp ackumulatortank" |

### 4.6 Diagnostik och gränssnitt

#### L1-DI-01 Data saknas

- **Krav:** SRS-DI-01 · FRS-ALL-06
- **Metod:** B
- **Steg:** Sätt `sensor.husvagn_temperature` = `unavailable`.
- **Förväntat:** `sensor.diagnostics_climate_husvagn` = `Data saknas` med `missing_inputs` som nämner givaren. `sensor.diagnostics_climate_health` = `Fel` och `active_issues` nämner Husvagn.

#### L1-DI-02 Värmer och avfuktar

- **Krav:** SRS-DI-01
- **Metod:** Under L1-BP-02
- **Förväntat:** `sensor.diagnostics_climate_forrad` = `Värmer`, `sensor.diagnostics_climate_garage` = `Avfuktar`.

#### L1-DI-03 Givarbortfall

- **Krav:** SRS-GI-01 · FRS-ALL-05
- **Metod:** C (ta ur batteriet ur garagegivaren i drygt 2 h) eller granskning
- **Förväntat:** Efter drygt 2 h slås `input_boolean.garage_reading_missing_alarm` på, en notis "Garage - avläsning saknas" skickas och klimatstatus börjar med `Givarfel` eller visar att fuktgivare saknas. När givaren är tillbaka slås flaggan av inom 5 min och en notis "avläsning tillbaka" skickas.

#### L1-UI-01 Dashboard

- **Krav:** SRS-UI-01 · FRS-ALL-01
- **Metod:** Manuell, på dator och mobil
- **Steg:** Öppna `/lovelace-climate`. Gå igenom alla flikar. Tryck på varje mögelriskruta på Översikt.
- **Förväntat:** Inga kort visar "Entiteten är inte tillgänglig" eller konfigurationsfel. Varje mögelriskruta öppnar rätt flik.

## 5. Spårbarhet

| FRS | SRS | L1-test |
|---|---|---|
| FRS-ALL-01 | SRS-UI-01 | L1-UI-01 |
| FRS-ALL-03 | SRS-LA-03 | L1-LA-05 |
| FRS-ALL-05 | SRS-GI-01 | L1-DI-03, L1-BP-10 |
| FRS-ALL-06 | SRS-DI-01 | L1-DI-01, L1-DI-02 |
| FRS-ALL-07 | SRS-BP-01 | L1-BP-01 |
| FRS-ALL-08 | SRS-BP-01 | L1-BP-12 |
| FRS-ALL-09 | SRS-BP-04 | L1-BP-02 – L1-BP-11 |
| FRS-FO-01, FRS-GA-01 | SRS-BP-02 | L1-BP-02 |
| FRS-FO-02, FRS-GA-02 | SRS-BP-02 | L1-BP-05, L1-BP-06 |
| FRS-FO-03, FRS-GA-03 | SRS-BP-02 | L1-BP-04 |
| FRS-FO-04 | SRS-BP-02 | L1-BP-09 |
| FRS-FO-05, FRS-GA-05 | SRS-BP-02 | L1-BP-10 |
| FRS-FO-06, FRS-GA-04 | SRS-BP-03 | L1-BP-08 |
| FRS-FO-07, FRS-GA-07 | SRS-LA-01, SRS-LA-02 | L1-LA-01 – L1-LA-04 |
| FRS-FR-01 – FRS-FR-04 | SRS-FR-01, SRS-FR-02 | L1-FR-01 – L1-FR-05 |
| FRS-FR-05 | SRS-FR-03 | L1-FR-06 |
| FRS-OV-02 | SRS-TL-01 | L1-TL-05 |
| FRS-VE-01 – FRS-VE-03 | SRS-VE-02 | L1-VE-01 – L1-VE-03 |
| FRS-VE-04 | SRS-VE-03 | L1-VE-04 – L1-VE-07 |
| FRS-VE-05 | SRS-VE-04 | L1-VE-12 |
| FRS-VE-06 | SRS-VE-05 | L1-VE-08 |
| FRS-VE-07 | SRS-VE-06 | L1-VE-11 |
| FRS-VE-08 | SRS-VE-07 | L1-VE-09, L1-VE-10 |
| FRS-VE-10 – FRS-VE-12 | SRS-VE-09, SRS-VE-10 | L1-VE-13, L1-VE-14 |
| FRS-VE-13 | SRS-VE-11 | L1-VE-15 |
| FRS-TL-01 – FRS-TL-04 | SRS-TL-01 | L1-TL-01 – L1-TL-06 |
| FRS-KV-01 | SRS-BP-02 | L1-BP-09, L1-BP-10 |

FRS-ALL-02, FRS-ALL-04, FRS-ALL-10, FRS-GA-06, FRS-FR-06, FRS-OV-01, FRS-OV-03, FRS-OV-04 och FRS-VE-09 verifieras i L0 (beräkningar, parametrar och entiteter).

## 6. Efter testet

- [ ] Alla `input_number` för Förråd, Garage och ventilation har värdena från före testet (eller standard via `script.ventilation_tuning_reset_defaults` och omstart).
- [ ] `input_boolean.forrad_varme_auto`, `garage_varme_auto` och `friggebod_varme_auto` är på.
- [ ] Ventilationens larmflaggor och `input_boolean.alarm_ventilation` är nollställda.
- [ ] Alla givare som sattes med metod B har rapporterat ett riktigt värde igen.
- [ ] Inga pluggar står i ett läge som inte stämmer med statustexten.

## 7. Testprotokoll

| Test | Förråd | Garage | Kommentar |
|---|---|---|---|
| L1-BP-01 | | | |
| L1-BP-02 | | | |
| L1-BP-03 | | | |
| L1-BP-04 | | | |
| L1-BP-05 | | | |
| L1-BP-06 | | | |
| L1-BP-07 | | | |
| L1-BP-08 | | | |
| L1-BP-09 | | – | |
| L1-BP-10 | | | |
| L1-BP-11 | | | |
| L1-BP-12 | | | |
| L1-BP-13 | | | |

| Test | Utfall | Kommentar |
|---|---|---|
| L1-LA-01 – 05 | | |
| L1-FR-01 – 06 | | |
| L1-VE-01 – 15 | | |
| L1-TL-01 – 06 | | |
| L1-DI-01 – 03 | | |
| L1-UI-01 | | |

Branch/commit: ______ Datum: ______ Utförd av: ______
