# L1-test – Närvaro och hemstatus

**Funktionell verifiering i drift.** Hemstatus ändras, vilket påverkar belysning, kameralarm och media.

| | |
|---|---|
| Version | 0.2 (utkast) |
| Datum | 2026-12-24 |
| Verifierar | [SRS.md](SRS.md) och [FRS.md](FRS.md) |

## 1. Förutsättningar

- L0 godkänd.
- De flesta testerna görs med riktiga händelser: lämna huset, kom hem, gå och lägg dig. Sätt aldrig grupperna eller spårarna med Utvecklarverktyg, eftersom det startar alla borta-automationer.
- Testa tillfällig närvaro när alla boendes telefoner har wifi avstängt eller är borta.

## 2. Testfall

| Test | Krav | Steg | Förväntat |
|---|---|---|---|
| L1-N-01 | SRS-N-HS-01 · FRS-N-HS-01, HS-06 | Alla lämnar huset | Hemstatus Borta inom någon minut, Harmony av |
| L1-N-02 | FRS-N-HS-02 | En person kommer hem | Hemstatus Hemma |
| L1-N-03 | FRS-N-KV-01 | Hemma, TV på. Gå in i köket | Enligt FRS: TV förblir på. **Känd avvikelse AVV-N-01:** stereo, TV och subbas stängs av efter 15 s |
| L1-N-04 | FRS-N-HS-03 | Sover, 05–21. Gå in i köket | Hemma |
| L1-N-05 | FRS-N-HS-03 | Sover, efter 21:00. Gå in i köket | Fortfarande Sover |
| L1-N-06 | SRS-N-HS-02 · FRS-N-HS-04, HS-09 | Tryck "Godnatt" | Sover; inne, kök, trädgård, spabad och uterum släckta; fasad i nattläge; media av efter 15 s. Spårningen av `script.goodnight_verify` visar en körning cirka 15 s senare utan fel |
| L1-N-06b | SRS-N-HS-02 · FRS-N-HS-09 | Som L1-N-06, men dra ur strömmen till DIRIGERA strax innan och sätt tillbaka efter cirka 10 s | Allt som ska vara släckt är släckt inom cirka 1 min. Annars notisen "Ljus svarade inte" (belysning L1-L-GE-09) |
| L1-N-07 | FRS-N-HS-04 | Kör `script.goodnight_10_min` | Ingenting i 10 min, sedan som L1-N-06 |
| L1-N-08 | FRS-N-HS-05 | Säg godnatt till röstassistenten (eller slå på `switch.ha_godnatt`) | Som L1-N-06; switchen av efter 5 s |
| L1-N-09 | FRS-N-HS-07 | Starta om HA | Hemstatus samma som före |
| L1-N-10 | SRS-N-TP-01 · FRS-N-TP-01 | Borta, wifi av. Gå mot entrén så att ansiktet syns två gånger | Hemma, notis "Hemkomst Detekterad", flaggan på |
| L1-N-11 | SRS-N-TP-02 · FRS-N-TP-02 | Fortsätt med wifi av i 5 min | Borta igen, notis "Hemstatus Revert", flaggan av |
| L1-N-12 | FRS-N-TP-03 | Upprepa L1-N-10 men slå på wifi inom 5 min. Lämna sedan huset och kom tillbaka igen med wifi av | Enligt FRS: andra hemkomsten ger Hemma igen. **Känd avvikelse AVV-N-02:** flaggan står kvar på och ingenting händer |
| L1-N-13 | FRS-N-JH-01 | Arbetsdag, `working_at_home` på. Starta jobbdatorn, stäng den | Skrivbord, fönster och golvlampa tänds; skrivbordet släcks |
| L1-N-14 | FRS-N-JH-02 | Som L1-N-13 med datorn på. Slå på `camera_light_control` | Skrivbord och vitrinskåp blinkar |
| L1-N-15 | FRS-N-DI-01 | Under L1-N-10 | `sensor.diagnostics_presence` → `reason` = tillfällig närvaro |

## 3. Efter testet

- [ ] Hemstatus stämmer med verkligheten.
- [ ] `input_boolean.frigate_temp_presence` av och räknaren 0.
- [ ] `working_at_home` och `camera_light_control` har sina tidigare värden.

## 4. Testprotokoll

| Test | Utfall | Kommentar |
|---|---|---|
| L1-N-01 – 15 | | |

Branch/commit: ______ Datum: ______ Utförd av: ______
