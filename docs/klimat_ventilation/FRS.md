# FRS – Klimat och ventilation

**Functional Requirements Specification** för klimat- och ventilationsdelen av Home Assistant-konfigurationen.

| | |
|---|---|
| Version | 0.1 (utkast) |
| Datum | 2026-12-05 |
| Status | Under granskning |
| Relaterade dokument | [SRS.md](SRS.md) · [TEST_L0.md](TEST_L0.md) · [TEST_L1.md](TEST_L1.md) |

## 1. Syfte

Dokumentet beskriver **vad** klimat- och ventilationssystemet ska göra, sett från den som bor i huset och äger det som förvaras i uthusen. Hur kraven uppfylls i konfigurationen beskrivs i [SRS.md](SRS.md). Varje krav har ett ID som SRS och testerna hänvisar till.

## 2. Omfattning

**Ingår**

| Område | Zoner / funktioner |
|---|---|
| Styrda zoner | Förråd (elvärme), Garage (avfuktare med värme), Friggebod (elvärme) |
| Övervakade zoner | Husvagn, Uterum, Ute, Badrum, Tvättstuga, Vind |
| Ventilation | FTX-aggregat: normal/forcerad drift och sommaravstängning |
| Temperaturlarm | Frys, kyl, ackumulatortank, friggebod, uterum |
| Gemensamt | Mögelrisk, diagnostik, energi och kostnad, dashboard (`ui-climate.yaml`) |

**Ingår inte**

- Husets värmesystem (värmepump/ackumulatortank styrs inte, bara larm).
- Ventilationens auto-tuning (`packages/ventilation/ventilation_tuning.yaml`). Filen finns men laddas inte i `packages.yaml`.
- Belysning, närvaro och andra delsystem, utom som indata (t.ex. hemma/borta).

## 3. Begrepp

| Begrepp | Betydelse |
|---|---|
| RH | Relativ luftfuktighet, % |
| Absolut fukt | Vattenmängd i luften, g/m³ |
| Daggpunkt | Temperatur där luften blir mättad; ytor kallare än den blir våta |
| Mögelrisk | Index 0–100 % som beräknas ur temperatur och RH (se SRS) |
| Frostskydd | Värme som alltid går före andra regler när temperaturen är under min |
| Forcerad ventilation | FTX-aggregatet går på hög fart (reläet är på) |
| Notis | Push-meddelande till ägarens telefon |

## 4. Användare och intressenter

| Roll | Behov |
|---|---|
| Ägare | Vill att färg, bil, husvagn och förråd klarar vintern utan frost-, rost- eller mögelskador. Vill bli larmad när något är fel, men inte i onödan. |
| Hushållet | Vill ha bra luft i badrummet efter dusch utan att fläkten står på forcerat i onödan. |
| Den som underhåller | Vill kunna ändra gränser i gränssnittet och förstå varför systemet gör som det gör. |

## 5. Funktionella krav

Prioritet: **M** = måste, **B** = bör, **K** = kan.

### 5.1 Gemensamma krav

| ID | Krav | Prio |
|---|---|---|
| FRS-ALL-01 | Varje zon med givare ska visa temperatur, RH och mögelrisk i klimatdashboarden, med en egen flik per zon. | M |
| FRS-ALL-02 | Mögelrisken ska beräknas med samma formel i alla zoner, så att värdena går att jämföra. | M |
| FRS-ALL-03 | Om mögelrisken är över 50 % i mer än 6 timmar ska ägaren få en notis med temperatur, RH, mögelrisk och en föreslagen åtgärd. Gäller Förråd, Garage, Friggebod, Husvagn och Uterum. | M |
| FRS-ALL-04 | Larmgränser, styrgränser och notismottagare ska gå att ändra i gränssnittet utan att redigera YAML. | B |
| FRS-ALL-05 | En givare som slutar rapportera ska upptäckas inom 2 timmar och ägaren ska meddelas. Styrningen får inte fortsätta på ett gammalt värde som om det vore aktuellt. | M |
| FRS-ALL-06 | Varje zon ska ha en diagnosstatus (OK, Värmer/Avfuktar, Varning eller Data saknas) med orsaken i klartext. En samlad hälsostatus ska visa om någon zon har fel eller varning. | B |
| FRS-ALL-07 | Automatisk styrning ska kunna stängas av per zon. Då ska pluggen lämnas som den är. | M |
| FRS-ALL-08 | Efter omstart av Home Assistant ska styrningen återta rätt läge inom 5 minuter utan manuell åtgärd. | M |
| FRS-ALL-09 | Styrda zoner ska visa aktuell orsak till på/av (t.ex. "PÅ – Frostskydd: under 8 °C"). | B |
| FRS-ALL-10 | Styrda zoner ska visa energiförbrukning och kostnad per dag och månad. | K |

### 5.2 Förråd (oanvänd vattenbaserad färg)

| ID | Krav | Prio |
|---|---|---|
| FRS-FO-01 | Temperaturen ska aldrig understiga inställd min (standard 8 °C). Frostskydd går före alla andra regler, även paus. | M |
| FRS-FO-02 | RH ska hållas under inställd startgräns (standard 65 %). När värmen torkar ska den fortsätta tills RH är under stoppgränsen (standard 58 %). | M |
| FRS-FO-03 | Förrådet ska aldrig värmas över inställd max (standard 15 °C). | M |
| FRS-FO-04 | Under Zwift-pass (Apple TV är Online) ska värmen pausas, utom frostskydd. | B |
| FRS-FO-05 | Om temperaturgivaren saknas ska värmen gå när det är kallare än 3 °C ute, eller när utetemperaturen också saknas. | M |
| FRS-FO-06 | Elementet ska vara på minst 15 min och av minst 5 min per cykel. | B |
| FRS-FO-07 | Ägaren ska larmas när: det är mer än 3 °C under min i 15 min; värmen har gått i 3 h utan att nå min − 1 °C; det är mer än 4 °C över max i 30 min fast det är under 10 °C ute; RH är mer än 10 procentenheter över startgränsen i 3 h. | M |

### 5.3 Garage (vinterförvarad sportbil)

| ID | Krav | Prio |
|---|---|---|
| FRS-GA-01 | Temperaturen ska aldrig understiga inställd min (standard 3 °C). | M |
| FRS-GA-02 | RH ska hållas mellan 50 och 58 % (start över 58, stopp under 50). | M |
| FRS-GA-03 | Garaget ska aldrig värmas över inställd max (standard 15 °C). | M |
| FRS-GA-04 | Avfuktaren ska vara på minst 20 min och av minst 10 min per cykel, för att skydda kompressorn och undvika snabba temperatursvängningar som ger kondens på plåten. | M |
| FRS-GA-05 | Om temperaturgivaren saknas ska avfuktaren gå när det är kallare än 0 °C ute, eller när utetemperaturen också saknas. | M |
| FRS-GA-06 | Daggpunkt och kondensmarginal (lufttemperatur minus daggpunkt) ska visas. | B |
| FRS-GA-07 | Ägaren ska larmas när: det är mer än 3 °C under min i 30 min; RH är mer än 10 procentenheter över startgränsen i 3 h; avfuktaren har gått i 6 h utan att RH kommit under startgränsen (full tank, standby efter strömavbrott eller trasig avfuktare); det är mer än 4 °C över max i 30 min fast det är under 10 °C ute. | M |

### 5.4 Friggebod (förvaring av dynor och madrasser)

| ID | Krav | Prio |
|---|---|---|
| FRS-FR-01 | Temperaturen ska inte understiga inställd min (standard 2 °C). Frostskydd går före andra regler. | M |
| FRS-FR-02 | RH ska hållas under inställd startgräns (standard 68 %) så att textilierna inte möglar. När värmen torkar ska den fortsätta tills RH är under stoppgränsen (standard 62 %). | M |
| FRS-FR-03 | Friggeboden ska hållas så sval som möjligt av kostnadsskäl: ingen värme utöver frostskydd och torkning, och aldrig över inställd max (standard 14 °C). | M |
| FRS-FR-04 | Elementet ska vara på minst 15 min och av minst 5 min per cykel. | B |
| FRS-FR-05 | Ägaren ska larmas när: det är mer än 3 °C under min i 30 min; värmen har gått i 3 h utan att nå min − 1 °C; det är mer än 4 °C över max i 30 min fast det är under 10 °C ute; RH är mer än 8 procentenheter över startgränsen i 6 h. | M |
| FRS-FR-06 | Byggnadsfysiska nyckeltal (värmebehov per grad, U-värde, graddagar) ska visas som information. | K |
| FRS-FR-07 | Om temperaturgivaren saknas ska värmen gå när det är kallare än 2 °C ute, eller när utetemperaturen också saknas. | M |

### 5.5 Övervakade zoner

| ID | Krav | Prio |
|---|---|---|
| FRS-OV-01 | Husvagn och Uterum ska visa absolut fukt och mögelrisk och omfattas av FRS-ALL-03. | M |
| FRS-OV-02 | Uterum ska larma när temperaturen är över 35 °C i 10 min. | B |
| FRS-OV-03 | Ute ska visa absolut fukt och mögelrisk. Utevärdena ger bara information, inget larm. | M |
| FRS-OV-04 | Badrum, Tvättstuga och Vind ska visa mögelrisk i dashboarden. | B |
| FRS-OV-05 | Uterummets värmefläkt ska kunna slås av och på manuellt från fliken Uterum. Inga automationer får styra den. | B |

### 5.6 Ventilation (FTX)

| ID | Krav | Prio |
|---|---|---|
| FRS-VE-01 | När fukten i badrummet stiger snabbt (minst 4 procentenheter mellan två mätningar) ska ventilationen gå forcerat. | M |
| FRS-VE-02 | När RH i badrummet är över 70 % och stiger (minst 2 procentenheter) ska ventilationen gå forcerat. | M |
| FRS-VE-03 | Forcering på grund av fukt ska inte ske när det är −8 °C eller kallare ute. | B |
| FRS-VE-04 | Forcerad drift ska återgå till normal när: RH är under 69 %; RH har legat stabilt inom 70–90 % i 20 min; det är nästan lika fuktigt i vardagsrummet som i badrummet (högst 8 procentenheter skillnad); eller forceringen har pågått i 90 min. | M |
| FRS-VE-05 | Alla gränser och tider i FRS-VE-01–04 ska gå att ändra i gränssnittet och återställas till standard med en knapp. | B |
| FRS-VE-06 | Om reläet blir otillgängligt och kommer tillbaka i läge forcerad utan pågående maxtid ska ventilationen återgå till normal. | B |
| FRS-VE-07 | På sommaren ska aggregatet stängas av när ingen är hemma, det är över 24 °C ute, RH i badrummet är under 60 % och det är över 23 °C inne. Det ska starta igen när någon kommer hem, det blir under 23 °C ute eller inne, eller RH i badrummet blir över 60 %. | B |
| FRS-VE-08 | Ägaren ska larmas när: ventilationen forceras och ingen är hemma; frånluften är under 17 °C eller över 35 °C; tilluften är under 12 °C eller över 35 °C (bara när aggregatet är på). | M |
| FRS-VE-09 | FTX-aggregatets verkningsgrad ska visas. | K |
| FRS-VE-10 | Temperatur, relativ och absolut fukt i utgående luft före värmeväxlaren samt fukttillskottet jämfört med ute ska visas. | K |
| FRS-VE-11 | Husets luftkvalitet ska visas jämfört med det normala, och hur den ändras över tid. | B |
| FRS-VE-12 | Ägaren ska larmas när luftkvaliteten försämras mer än normalt. Känsligheten ska gå att ändra i gränssnittet. | B |
| FRS-VE-13 | Om badrummets givare slutar rapportera ska fläkten ändå forceras vid tydlig fuktökning, med frånluftsgivaren som reserv. Reservläget ska synas som varning i diagnostiken. | B |

### 5.7 Temperaturlarm för kyl, frys och ackumulatortank

| ID | Krav | Prio |
|---|---|---|
| FRS-TL-01 | Frysen ska larma i två nivåer när den är varmare än −15 °C respektive −13 °C i 10 min, och när den är kallare än −25 °C i 10 min. | M |
| FRS-TL-02 | Kylen ska larma när den är varmare än 10 °C eller kallare än 3 °C i 10 min. | M |
| FRS-TL-03 | Ackumulatortanken ska larma när den är kallare än 20 °C eller varmare än 55 °C i 10 min. | M |
| FRS-TL-04 | Larmen i 5.7 ska inte utlösas när givaren saknar värde. | M |

## 6. Kvalitetskrav

| ID | Krav |
|---|---|
| FRS-KV-01 | Frostskydd ska fungera även när andra delar av systemet (paus, fuktgivare, utegivare) har fel. |
| FRS-KV-02 | Larm ska inte upprepas oftare än vad som behövs för att uppmärksamma ägaren. Ett pågående tillstånd ska ge en notis, inte en per mätning. |
| FRS-KV-03 | Inga hemligheter (lösenord, tokens) får finnas i klimat- eller ventilationspaketen. |
| FRS-KV-04 | En ändring ska kunna verifieras med testerna i [TEST_L0.md](TEST_L0.md) innan den tas i drift och med [TEST_L1.md](TEST_L1.md) i drift. |

## 7. Öppna frågor

| ID | Fråga | Påverkar |
|---|---|---|
| F-01 | Avgjord 2026-12-05: friggeboden förvarar textilier och hålls sval (min 2 °C, torkning på RH). Larmen följer nu inställningarna. | FRS-FR-05 |
| F-02 | Ska ventilationslarmen (frånluft, tilluft, fukt när borta) nollställas automatiskt när värdet är normalt igen? I dag nollställs de bara manuellt eller vid omstart. | FRS-VE-08 |
| F-03 | Ska Badrum, Tvättstuga och Vind också ge mögelvarning (FRS-ALL-03)? | FRS-OV-04 |
| F-04 | Ska ventilationens auto-tuning tas i drift eller tas bort? | Omfattning |
