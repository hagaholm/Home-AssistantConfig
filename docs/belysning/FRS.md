# FRS – Belysning

**Functional Requirements Specification** för belysningsdelen av Home Assistant-konfigurationen.

| | |
|---|---|
| Version | 0.2 (utkast) |
| Datum | 2026-12-24 |
| Status | Under granskning |
| Relaterade dokument | [SRS.md](SRS.md) · [TEST_L0.md](TEST_L0.md) · [TEST_L1.md](TEST_L1.md) |

## 1. Syfte

Dokumentet beskriver **vad** belysningen ska göra, sett från de som bor i huset. Hur kraven uppfylls beskrivs i [SRS.md](SRS.md). Varje krav har ett ID som SRS och testerna hänvisar till.

## 2. Omfattning

**Ingår**

| Område | Innehåll |
|---|---|
| Inne | Kök (fönster), hall, vardagsrum, sovrum och barnens rum: scener efter tid, ljus och hemstatus, med julvarianter |
| Kök | Bänk- och vitrinbelysning efter närvaro i köket |
| Badrum | Fönsterspot efter närvaro och ljus |
| Hall | Taklampor i fasta nivåer, även från fjärrkontroll |
| Trädgård | Trädgård, friggebodens fönster och utelampa |
| Uterum | Fönsterbelysning och rumsbelysning |
| Spabad | Spabadets lampor |
| Fasad | Fasadlampor, med nattläge och fullt ljus när en person syns |
| Gemensamt | Ljusnivåer (lux) och trösklar, julläge, TV-ljusläge, återställ alla, diagnostik, dashboard (`ui-lights.yaml`) |

**Ingår inte**

- Hur hemstatus (Hemma, Borta, Sover) bestäms. Det görs av närvaropaketen och godnatt-skripten; belysningen läser bara värdet.
- Kamerornas strålkastare (Frigate-paketen).
- Media, utom att media stängs av när hemstatus blir Sover.

## 3. Begrepp

| Begrepp | Betydelse |
|---|---|
| Läge | Belysningens valda tillstånd i ett område, t.ex. "Dag" eller "50%" |
| Automatik | Att läget väljs automatiskt. Kan stängas av per område |
| Hemstatus | Hemma, Borta eller Sover |
| Spårning hemma | Om någons telefon är hemma (`group.track_for_home_devices`) |
| Lux ute / lux kök | Ljusnivå från utegivaren respektive köksgivaren |
| Julläge | Läge där scenerna använder julbelysning |
| Bortabelysning | Ljus som tänds när ingen är hemma, så att huset ser bebott ut |

## 4. Användare

| Roll | Behov |
|---|---|
| Hushållet | Vill att rätt ljus tänds och släcks av sig självt efter tid på dygnet, dagsljus och om någon är hemma, vaken eller sover. |
| Hushållet | Vill kunna välja läge manuellt utan att automatiken genast tar tillbaka det. |
| Den som underhåller | Vill kunna se varför ett visst läge är valt och justera ljusgränser i gränssnittet. |

## 5. Funktionella krav

Prioritet: **M** = måste, **B** = bör, **K** = kan.

### 5.1 Gemensamma krav

| ID | Krav | Prio |
|---|---|---|
| FRS-L-ALL-01 | Varje område ska ha ett valbart läge som styr dess lampor. Att välja läge i gränssnittet ska tända eller släcka lamporna direkt. | M |
| FRS-L-ALL-02 | Varje område ska ha en automatik som kan stängas av. När den är av ska läget bara ändras manuellt. | M |
| FRS-L-ALL-03 | När automatiken är på ska läget följa samma regler oavsett vad som utlöste beräkningen. Läget ska bara ändras när det önskade läget skiljer sig från det aktuella. | M |
| FRS-L-ALL-04 | Efter omstart av Home Assistant ska varje område med automatik få rätt läge utan manuell åtgärd. | M |
| FRS-L-ALL-05 | En knapp ska kunna återställa alla områden till det läge som reglerna anger. | B |
| FRS-L-ALL-06 | Ljusgränser ska gå att ändra i gränssnittet. | B |
| FRS-L-ALL-07 | För varje område ska man kunna se önskat läge, aktuellt läge och skälet till valet. En samlad hälsostatus ska visa om en lampa inte svarar eller om läget inte stämmer med lamporna. | B |
| FRS-L-ALL-08 | När en ljusgivare saknar värde ska belysningen inte bete sig som om det vore mörkt eller ljust; den ska behålla aktuellt läge. | M |
| FRS-L-ALL-09 | När julläget är på ska innebelysningens scener använda julvarianten. | B |
| FRS-L-ALL-10 | När hemstatus blir Sover ska TV, stereo och subbas stängas av. | B |
| FRS-L-ALL-11 | Att välja ett belysningsläge får inte ändra hemstatus. | M |

### 5.2 Ljusnivåer

| ID | Krav | Prio |
|---|---|---|
| FRS-L-LUX-01 | Systemet ska avgöra när det är dags för köks-, morgon-, dag- och bortabelysning utifrån ljuset, med en lägre gräns för att tända och en högre för att släcka (hysteres). | M |
| FRS-L-LUX-02 | Ljuset ska kunna avgöras både av utegivaren och av köksgivaren. Köksgivaren ska ha passerat gränsen i 2 minuter innan det räknas. | B |
| FRS-L-LUX-03 | Utegivarens värde får inte påverkas av husets och kamerornas egna strålkastare. | M |

### 5.3 Inne

| ID | Krav | Prio |
|---|---|---|
| FRS-L-IN-01 | Hemma mellan 05:00 och 09:00, när det är mörkt nog för morgonljus, ska läget vara **Morgon**. | M |
| FRS-L-IN-02 | Hemma mellan 09:00 och 05:00, när det är mörkt nog för dagljus, ska läget vara **Dag**. | M |
| FRS-L-IN-03 | Hemma mellan 09:00 och 05:00, när det inte behövs dagljus men julläget är på, ska läget vara **Fönster**. | B |
| FRS-L-IN-04 | Borta mellan 08:00 och 22:00, när det är mörkt nog för bortaljus och hemstatus har varit Borta i minst 1 minut, ska läget vara **Borta**. | M |
| FRS-L-IN-05 | Sover: **Natt** när det är rörelse i köket och mörkt, annars **Släckt**. | M |
| FRS-L-IN-06 | I alla andra fall ska innebelysningen vara **Släckt**. | M |
| FRS-L-IN-07 | Lägena **Kväll**, **Förmiddag** och **Arbete** väljs bara manuellt. Kväll ska ligga kvar så länge hemstatus är Hemma. | B |
| FRS-L-IN-08 | Det ska gå att pausa övergången till Dag eller Fönster efter 09:00, så att ett manuellt valt läge ligger kvar. | K |
| FRS-L-IN-09 | TV-ljusläget ska ge dämpat ljus vid TV:n och, när det stängs av, återställa den scen som gäller för aktuellt läge. | B |

### 5.4 Kök

| ID | Krav | Prio |
|---|---|---|
| FRS-L-KO-01 | Köket ska ha tre användarlägen: **Automatisk**, **På** (100 %) och **Av**. På och Av stänger av automatiken; Automatisk slår på den igen. | M |
| FRS-L-KO-02 | Med automatik: släckt när ingen är i köket. Närvaro vid bänken eller diskbänken räknas som närvaro i köket, även om givaren för hela köket ännu inte har rapporterat. | M |
| FRS-L-KO-03 | Sover och någon är i köket: 25 %. | M |
| FRS-L-KO-04 | Hemma eller Borta, någon vid bänken eller diskbänken och mörkt nog för köksljus: 100 %. | M |
| FRS-L-KO-05 | Hemma eller Borta, någon i köket, mörkt nog för morgonljus och lamporna släckta: 50 %. | B |
| FRS-L-KO-06 | När köket blir tomt ska 25 % släckas efter 30 s och 50 % eller 100 % efter 1 min. | B |
| FRS-L-KO-07 | I läge Av ska köket inte gå att tända via nivåväljaren. | B |

### 5.5 Badrum

| ID | Krav | Prio |
|---|---|---|
| FRS-L-BA-01 | Borta, eller ljust i köket (över 150 lx): släckt. | M |
| FRS-L-BA-02 | Hemma och mörkt i köket (under 100 lx): svagt grundljus (20 %), och 80 % vid rörelse. | M |
| FRS-L-BA-03 | Sover: 2 % vid rörelse när det är mörkt, annars släckt. | M |
| FRS-L-BA-04 | Rörelse ska anses upphöra 60 s efter sista rörelsen. | B |

### 5.6 Hall

| ID | Krav | Prio |
|---|---|---|
| FRS-L-HA-01 | Halltaket ska ha nivåerna Släckt, 1 %, 10 %, 50 % och 100 %. | M |
| FRS-L-HA-02 | När hemstatus inte är Hemma ska halltaket släckas. | M |
| FRS-L-HA-03 | Fjärrkontrollen i hallen ska tända på 100 % och släcka. | B |
| FRS-L-HA-04 | Om lampan ändras på annat sätt (t.ex. i appen) ska vald nivå uppdateras så att den visar närmaste nivå. | B |

### 5.7 Trädgård

| ID | Krav | Prio |
|---|---|---|
| FRS-L-TR-01 | Sover, eller ljust ute: släckt. | M |
| FRS-L-TR-02 | Någon hemma (spårning) mellan 21:00 och 06:00: släckt. | M |
| FRS-L-TR-03 | Mörkt ute och Hemma mellan 05:00 och 12:00: tänt. | M |
| FRS-L-TR-04 | Mörkt ute efter 12:00: tänt när någon är hemma och hemstatus är Hemma, eller när ingen är hemma (bortabelysning). | M |

### 5.8 Uterum

| ID | Krav | Prio |
|---|---|---|
| FRS-L-UT-01 | Rumsbelysningen ska tändas mellan 12:00 och 21:45 när någon är hemma, det är mörkt (under 150 lx) och uterummet är varmare än 18 °C. Den ska släckas när det blir kallare än 17 °C, när ingen är hemma eller vid Sover. | M |
| FRS-L-UT-02 | Fönsterbelysningen ska tändas när det är mörkt (under 200 lx) och släckas när det är ljust, vid Sover och när det är Borta utanför 08:00–22:00. Gäller inte vid julbelysning (FRS-L-UT-04). | M |
| FRS-L-UT-04 | Vid julbelysning ska fönsterbelysningen vara tänd när rumsbelysningen (LED och fotogenlampa) är tänd och annars släckt. | M |
| FRS-L-UT-03 | Om någon tänder eller släcker lamporna manuellt ska valt läge följa lamporna. | B |

### 5.9 Spabad

| ID | Krav | Prio |
|---|---|---|
| FRS-L-SP-01 | Tänd mellan 12:00 och 21:45 när det är mörkt (under 5 lx), någon är hemma och det inte är arbetsdag i morgon. | M |
| FRS-L-SP-02 | Släckt vid Sover, när ingen är hemma och efter 22:00 när det är arbetsdag i morgon. | M |

### 5.10 Fasad

| ID | Krav | Prio |
|---|---|---|
| FRS-L-FA-01 | Ljust ute (över 60 lx i 2 min): släckt. | M |
| FRS-L-FA-02 | En person syns på någon av entrékamerorna och det är inte ljust: fullt ljus. Ljuset ska återgå 30 s efter att personen försvunnit. | M |
| FRS-L-FA-03 | Sover och inte ljust: nattläge (dämpat, entré och friggebod släckta). | M |
| FRS-L-FA-04 | Mörkt ute (under 40 lx i 2 min): morgon- och kvällsläge. | M |

## 6. Kvalitetskrav

| ID | Krav |
|---|---|
| FRS-L-KV-01 | Automatik och manuella val får inte hamna i en loop där läget växlar fram och tillbaka. |
| FRS-L-KV-02 | En lampa som är otillgänglig, eller en lampbrygga som tillfälligt tappar anslutningen, ska inte stoppa resten av scenen. |
| FRS-L-KV-03 | En ändring ska kunna verifieras med [TEST_L0.md](TEST_L0.md) innan den tas i drift och med [TEST_L1.md](TEST_L1.md) i drift. |
| FRS-L-KV-04 | När läget ändras flera gånger i snabb följd ska lamporna hamna i det senast valda läget. Valt läge och lampornas faktiska läge får inte glida isär. |
| FRS-L-KV-05 | När en lampa inte svarar på grund av ett tillfälligt fel ska kommandot försökas igen. Lyckas det inte ska det synas för hushållet. |

## 7. Öppna frågor

| ID | Fråga | Påverkar |
|---|---|---|
| FL-01 | Skripten för Dag, Förmiddag och Kväll sätter hemstatus till Hemma. Är det meningen att man ska "vakna" eller "komma hem" genom att välja ett ljusläge? Då behöver FRS-L-ALL-11 ändras. | FRS-L-ALL-11 |
| FL-02 | Ska Kväll väljas automatiskt, t.ex. efter en viss tid? | FRS-L-IN-07 |
| FL-03 | Badrummet använder köksgivaren för att avgöra om det är mörkt. Räcker det, eller behövs en egen givare? | FRS-L-BA-01–03 |
| FL-04 | Ska trädgården lysa hela natten när ingen är hemma (i dag tills det blir ljust på morgonen)? | FRS-L-TR-04 |
| FL-05 | Ska automatiken per område behålla sitt läge (på/av) efter omstart? I dag slås den alltid på igen. | FRS-L-ALL-02 |
