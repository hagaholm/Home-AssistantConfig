# L1-test – Frigate och kameror

**Funktionell verifiering i drift.** Sirener ljuder, strålkastare tänds och notiser skickas. L0 ska vara godkänd.

| | |
|---|---|
| Version | 0.1 (utkast) |
| Datum | 2026-11-30 |
| Verifierar | [SRS.md](SRS.md) och [FRS.md](FRS.md) |

## 1. Förutsättningar och säkerhet

- **Grannar.** Sirentester (L1-K-IN) körs dagtid och med grannarna informerade, eller med volymen sänkt i automationen under testet.
- **Hemstatus.** Sover och Borta påverkar belysning och media (se [belysning L1](../belysning/TEST_L1.md#2-metoder)). Sirentesterna kräver Sover eller Borta. Gå helst ut genom en kamera som verkligen ser dig (metod C), eller sätt `input_select.home_status` manuellt och återställ direkt efteråt.
- **Metod B** (Utvecklarverktyg → Tillstånd) fungerar för Frigates sensorer tills Frigate skickar nästa uppdatering, vanligen inom sekunder. Testa därför helst med en riktig person framför kameran.
- **Räknare.** Dygnsgränsen för sirener förbrukas av testerna. Nollställ `counter.intruder_alarm_cam<N>_daily_count` efteråt.
- Kör aldrig `script.delete_frigate_media_files` som test.

## 2. Testfall

### 2.1 Detektering och notiser

| Test | Krav | Steg | Förväntat |
|---|---|---|---|
| L1-K-DE-01 | SRS-K-DE-01 | Gå framför cam10 | `sensor.cams_person_count` och `_frontside_count` ökar, `binary_sensor.cams_person_active` on |
| L1-K-NO-01 | SRS-K-NO-01 · FRS-K-NO-01 | Sover. Gå framför cam10 | Notis direkt med rubrik "Person Detection Sleep Alert", kameralista och bild |
| L1-K-NO-02 | SRS-K-NO-01 · FRS-K-NO-02 | Borta. Gå framför cam5 | Notis direkt "Away Alert (Priority)" med bild från cam5 |
| L1-K-NO-03 | SRS-K-NO-02 · FRS-K-NO-03 | Borta. Gå framför cam10, kom inte hem | Notis efter 3 min med tiden för detekteringen |
| L1-K-NO-04 | SRS-K-NO-02 · FRS-K-NO-03 | Borta. Gå framför cam10 och kom hem inom 3 min (hemstatus Hemma) | Ingen notis |
| L1-K-NO-05 | SRS-K-NO-03 · FRS-K-NO-04 | Efter 20:00: B: `binary_sensor.cams_animal_backside_active` on med `sensor.cam5_cat_count` = 1 | Notis med "Camera 5: Cat" och lux |
| L1-K-NO-06 | SRS-K-NO-04 · FRS-K-NO-05 | Sover. Utlös ett Frigate-larm (person i larmzon) | `counter.frigate_alerts_sover` +1. Tryck på nollställningsknappen: båda räknarna 0 |

### 2.2 Strålkastare och radio

Kör när det är mörkt (lux under 40 respektive 10).

| Test | Krav | Steg | Förväntat |
|---|---|---|---|
| L1-K-LJ-01 | SRS-K 5 · FRS-K-LJ-01 | Hemma. Gå framför cam5 | Kamera 5 och 6 tänds efter 2 s, husgaveln inte. Släcks 10 s efter att du gått |
| L1-K-LJ-02 | FRS-K-LJ-01 | Sover. Upprepa | Även husgaveln tänds |
| L1-K-LJ-03 | FRS-K-LJ-02 | Gå framför cam9 | Kamera 9 tänds; släcks 10 s efter |
| L1-K-LJ-04 | FRS-K-LJ-03 | Hemma, sedan Sover. Gå framför cam10 | Hemma: ingen tändning. Sover: tänds. Byt till Hemma medan den lyser: släcks |
| L1-K-LJ-05 | FRS-K-LJ-04 | B: djur bak on (lux < 10) | Fyra strålkastare efter 2 s; radio efter 10 s. Djur off: strålkastare släcks efter 15 s, radio efter 20 s |
| L1-K-LJ-06 | FRS-K-LJ-05 | B: djur bak on och håll kvar i 10 min (sätt om tillståndet vid behov) | Radion slås av efter 10 min |
| L1-K-LJ-07 | FRS-K-LJ-06 | Kör `script.reset_animal_detection` | Allt släcks; automationerna av i 30 s, sedan på igen (AVV-K-03 om de inte hittas) |

### 2.3 Inbrottslarm

| Test | Krav | Steg | Förväntat |
|---|---|---|---|
| L1-K-IN-01 | SRS-K-IN-01 · FRS-K-IN-01 | Sover. Gå framför cam5 | Volym 80, siren 5 s, volym 0, räknare 1, notis "Cam5 Intruder Alarm" |
| L1-K-IN-02 | FRS-K-IN-03 | Gå framför cam5 igen inom 20 s | Ingen siren |
| L1-K-IN-03 | FRS-K-IN-03 | Efter 20 s, två gånger till | Andra gången siren (räknare 2), tredje gången inte |
| L1-K-IN-04 | FRS-K-IN-02 | Sover. Gå framför cam9 | Siren 2 s på volym 20, notis |
| L1-K-IN-05 | SRS-K-IN-02 · FRS-K-IN-04 | Slå på `siren.kamera5_siren` manuellt | Avstängd efter 6 s, volym 0, notis "Failsafe" |
| L1-K-IN-06 | FRS-K-IN-01 | Hemma. Gå framför cam5 | Ingen siren |
| L1-K-IN-07 | SRS-K-IN-03 · FRS-K-IN-05 | Starta om HA | Alla sirener av och volymer 0 (L0-K-06). Räknarna 0 (AVV-K-04) |
| L1-K-IN-08 | SRS-K-IN-04 · FRS-K-IN-06 | Slå på siren, dra kamerans ström, sätt tillbaka den | Efter återanslutning: siren av och volym 0 |

### 2.4 Diagnostik och gränssnitt

| Test | Krav | Steg | Förväntat |
|---|---|---|---|
| L1-K-DI-01 | SRS-K 8 | Under L1-K-LJ-01 och L1-K-IN-01 | `diagnostics_backside_floodlights` = Tänd; `diagnostics_intruder_alarm` = Aktivt larm (cam9 syns inte, AVV-K-02) |
| L1-K-UI-01 | FRS-K-UI-01 | Öppna `/lovelace-camera`, alla flikar | Inga fel eller otillgängliga kort |

### 2.5 Hälsoövervakning

| Test | Krav | Steg | Förväntat |
|---|---|---|---|
| L1-K-HA-01 | FRS-K-HA-01 | Öppna flik Diagnostik & Varför | Statuskort per kamera och totalt, anslutningskvalitet och historikgrafer visas utan fel |
| L1-K-HA-02 | FRS-K-HA-02 | Stäng av en kameras ström i 3 minuter | `frigate_health_camX` = Fel och notis "kamera tappar bild" efter 2 minuter; hälsa OK igen när strömmen är tillbaka |
| L1-K-HA-03 | FRS-K-HA-02 | Stoppa Frigate-tillägget i 4 minuter | Notis "Frigate är nere" efter 3 minuter och "fungerar igen" efter start |
| L1-K-HA-04 | FRS-K-HA-05 | Stäng av `input_boolean.frigate_health_alerts` och upprepa L1-K-HA-02 | Ingen notis |
| L1-K-HA-05 | FRS-K-HA-04 | Kör `automation.frigate_halsa_daglig_sammanfattning` manuellt | Notis med status för alla kameror |
| L1-K-HA-06 | FRS-K-HA-02 | Starta om Frigate-tillägget 4 gånger samma dag, med några minuters mellanrum | Räknaren ökar med 1 per omstart, ingen "fungerar igen"-notis, en notis "Frigate startar om ofta" vid den fjärde |

### 2.6 Detekteringspoäng

| Test | Krav | Steg | Förväntat |
|---|---|---|---|
| L1-K-DE-04 | FRS-K-DE-04 | Gå förbi en kamera och titta på `sensor.frigate_score_camX_person` | Värdet stiger över 0 under passagen och går tillbaka till 0 efteråt; grafen i Media & Statistik visar kurvan |

## 3. Efter testet

- [ ] Räknarna för inbrottslarm nollställda.
- [ ] Sirener av, volymer 0.
- [ ] Hemstatus stämmer med verkligheten.
- [ ] Testautomationerna är av.

## 4. Testprotokoll

| Test | Utfall | Kommentar |
|---|---|---|
| L1-K-DE / NO | | |
| L1-K-LJ | | |
| L1-K-IN | | |
| L1-K-DI / UI | | |
| L1-K-HA | | |

Branch/commit: ______ Datum: ______ Utförd av: ______
