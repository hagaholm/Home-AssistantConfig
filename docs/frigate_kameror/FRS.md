# FRS – Frigate och kameror

**Functional Requirements Specification** för kamerabevakning, detektering, strålkastare och inbrottslarm.

| | |
|---|---|
| Version | 0.1 (utkast) |
| Datum | 2026-11-30 |
| Relaterade dokument | [SRS.md](SRS.md) · [TEST_L0.md](TEST_L0.md) · [TEST_L1.md](TEST_L1.md) |

## 1. Omfattning

**Ingår:** sammanställning av Frigates detekteringar per kamera och husets sida, notiser om personer och djur, strålkastare och radio på baksidan, inbrottssirener på kamera 5, 6 och 9, räkning av Frigate-larm när ingen är vaken eller hemma, ansiktsigenkänning, rensning av Frigate-media, diagnostik och kameradashboarden (`ui-camera.yaml`).

**Ingår inte:** Frigates egen konfiguration (körs som tillägg och ligger inte i repot), tillfällig närvaro från ansiktsigenkänning (se [Närvaro](../narvaro/FRS.md)), fasadbelysningens personläge (se [Belysning](../belysning/FRS.md)).

| Kamera | Placering | Sida |
|---|---|---|
| cam5, cam6 | Baksida (norr) | Baksida |
| cam8 | Entré | Baksida |
| cam9 | Garage | Framsida |
| cam10 | Uppfart | Framsida |

## 2. Funktionella krav

Prioritet: **M** = måste, **B** = bör, **K** = kan.

### 2.1 Detektering

| ID | Krav | Prio |
|---|---|---|
| FRS-K-DE-01 | Antal personer, djur och objekt ska summeras per kamera, per sida (fram, bak, bak norr) och totalt, med en på/av-sensor per summa. | M |
| FRS-K-DE-02 | Djur ska omfatta björn, katt, hund, häst och får. | B |
| FRS-K-DE-03 | Senast igenkända ansikte ska visas med namn, kamera, säkerhet och tid. | B |
| FRS-K-DE-04 | Aktuell detekteringspoäng i procent ska finnas per kamera för person och för djur, och visas i en gemensam graf för alla kameror (tillagt 2026-12-06). | K |

### 2.2 Notiser

| ID | Krav | Prio |
|---|---|---|
| FRS-K-NO-01 | Vid Sover ska en person på vilken kamera som helst ge en notis direkt, med bild och lista över kameror. | M |
| FRS-K-NO-02 | Vid Borta ska en person på baksidan (cam5/cam6) ge en notis direkt, med bild. | M |
| FRS-K-NO-03 | Vid Borta ska en person på övriga kameror ge en notis efter 3 minuter, om hemstatus fortfarande är Borta och ingen syns på baksidan. Avsikten är att hinna komma hem utan att få en notis. | M |
| FRS-K-NO-04 | Ett djur på baksidan ska ge en notis med bild och djurslag när det är natt (20–08), mörkt (under 10 lx) eller Borta. | B |
| FRS-K-NO-05 | Frigates larm (alerts) ska räknas separat vid Sover och vid Borta (efter 3 minuter) och kunna nollställas med en knapp. | B |

### 2.3 Strålkastare och radio

| ID | Krav | Prio |
|---|---|---|
| FRS-K-LJ-01 | En person på baksidan (norr) när det är mörkt ska tända kamera 5 och 6:s strålkastare; husgavelns strålkastare dessutom vid Borta eller Sover. De ska släckas när personen har varit borta en stund. | M |
| FRS-K-LJ-02 | En person vid garaget (cam9) när det är mörkt ska tända kamera 9:s strålkastare. | B |
| FRS-K-LJ-03 | En person vid entrén (cam8) eller uppfarten (cam10) när det är mörkt och Borta eller Sover ska tända kamerans strålkastare. Den ska släckas när personen är borta eller hemstatus blir Hemma. | B |
| FRS-K-LJ-04 | Ett djur på baksidan när det är natt eller mörkt ska tända baksidans fyra strålkastare och, när det är mörkt, radion på altanen för att skrämma bort djuret. Släcks när djuret är borta. | B |
| FRS-K-LJ-05 | Radion får inte stå på längre än 10 minuter i följd på grund av djurdetektering. | B |
| FRS-K-LJ-06 | Det ska gå att tillfälligt stänga av djurautomationerna, släcka allt och slå på dem igen efter 30 s. | K |

### 2.4 Inbrottslarm

| ID | Krav | Prio |
|---|---|---|
| FRS-K-IN-01 | Vid Sover eller Borta ska en person på cam5 eller cam6 ge en kort siren (5 s) från kameran och en notis. | M |
| FRS-K-IN-02 | Vid Sover eller Borta ska en person på cam9 ge en kortare och lägre siren (2 s) och en notis. | B |
| FRS-K-IN-03 | Varje kamera får larma högst 2 gånger per dygn och med minst 20 s mellanrum. | M |
| FRS-K-IN-04 | En siren som blir kvar på ska stängas av automatiskt och ägaren ska få veta det. | M |
| FRS-K-IN-05 | Efter omstart ska alla sirener vara avstängda och sirenvolymen 0. | M |
| FRS-K-IN-06 | När en kamera kommer tillbaka efter tappad kontakt ska dess siren stängas av och volymen sättas till 0. | M |

### 2.5 Media och diagnostik

| ID | Krav | Prio |
|---|---|---|
| FRS-K-ME-01 | Det ska gå att radera alla Frigate-inspelningar och Frigates databas, med Frigate stoppat under tiden. | K |
| FRS-K-DI-01 | Diagnostiken ska visa aktiv detektering, strålkastarnas läge och sirenernas läge, med reglerna i klartext. Texterna ska stämma med automationerna. | B |
| FRS-K-UI-01 | Kameradashboarden ska visa översikt, kameror, automationer, media och diagnostik. | B |

### 2.6 Hälsoövervakning (tillagt 2026-12-06)

| ID | Krav | Prio |
|---|---|---|
| FRS-K-HA-01 | Frigates och varje kameras hälsa ska visas som OK, Varning eller Fel, med en förklaring. | B |
| FRS-K-HA-02 | En notis ska skickas när en kamera ger under 3 fps i 2 minuter, när detektorns inferenstid är över 25 ms eller en kamera hoppar över bildrutor i 5 minuter, och när Frigate är otillgänglig i 3 minuter. En återställningsnotis ska bara skickas efter en sådan notis. Fler än 3 avbrott samma dygn ska ge en samlad notis. | B |
| FRS-K-HA-03 | En notis ska skickas när en kamera har fler än 3 stalls eller omkopplingar senaste timmen (tecken på instabil nätverkslänk). | B |
| FRS-K-HA-04 | En notis ska skickas när en kamera inte haft någon persondetektering på 7 dygn, och en daglig sammanfattning kl. 08:00. | K |
| FRS-K-HA-05 | Hälsonotiserna ska kunna stängas av med en huvudbrytare och per kamera med övervakningsbrytarna (`monitor_node_kamera_X`). | B |
| FRS-K-HA-06 | Dashboarden ska visa hälsostatus, anslutningskvalitet och historik för inferenstid, belastning, fps, hoppade bildrutor, stalls och omkopplingar. | B |

## 3. Kvalitetskrav

| ID | Krav |
|---|---|
| FRS-K-KV-01 | En siren får aldrig stå på längre än några sekunder, oavsett fel. |
| FRS-K-KV-02 | Raderingen av media är oåterkallelig och får bara starta på uttrycklig begäran. |
| FRS-K-KV-03 | Testautomationer ska vara avstängda i normal drift. |

## 4. Öppna frågor

| ID | Fråga |
|---|---|
| FK-01 | Ska den dagliga larmgränsen överleva en omstart? I dag nollställs räknarna. |
| FK-02 | Ska Borta-larmet för cam9 begränsas i tid (det finns en bortkommenterad gräns 18–09)? |
| FK-03 | "Blink Light Person Detected" blinkar inne vid varje person och stänger sedan av sig själv. Används den? |
