# FRS – Närvaro och hemstatus

| | |
|---|---|
| Version | 0.2 (utkast) |
| Datum | 2026-12-24 |
| Relaterade dokument | [SRS.md](SRS.md) · [TEST_L0.md](TEST_L0.md) · [TEST_L1.md](TEST_L1.md) |

## 1. Omfattning

Hemstatus (`input_select.home_status`: Borta, Hemma, Sover) är den viktigaste indatan i systemet. Belysning, kameralarm, ventilation och media läser den.

**Ingår:** personer och spårade telefoner, hur hemstatus sätts (telefoner, rörelse i köket, godnatt-skript, tillfällig närvaro via ansiktsigenkänning), jobba hemifrån och diagnostik.

**Ingår inte:** vad andra delsystem gör när hemstatus ändras (beskrivs i respektive delsystem).

## 2. Funktionella krav

| ID | Krav | Prio |
|---|---|---|
| FRS-N-HS-01 | Hemstatus ska bli **Borta** när ingen av de boendes telefoner är hemma. | M |
| FRS-N-HS-02 | Hemstatus ska bli **Hemma** när någon av de boendes telefoner kommer hem. | M |
| FRS-N-HS-03 | När hemstatus är Sover och någon rör sig i köket mellan 05:00 och 21:00 ska den bli Hemma, om någon telefon är hemma. | M |
| FRS-N-HS-04 | Godnatt-skripten ska sätta hemstatus till **Sover** och släcka inne, kök, trädgård, spabad och uterum samt sätta fasaden i nattläge, direkt eller efter 10 minuter. | M |
| FRS-N-HS-05 | Godnatt ska kunna startas från dashboarden och via röstassistent. | B |
| FRS-N-HS-09 | Godnatt ska kontrollera att det som ska vara släckt faktiskt blev släckt, och släcka igen om en lampa inte svarade första gången. | M |
| FRS-N-HS-06 | När hemstatus blir Borta ska Harmony (TV och ljud) stängas av. | B |
| FRS-N-HS-07 | Hemstatus ska behållas vid omstart. | M |
| FRS-N-HS-08 | Hemstatus får bara ändras av närvarologiken och av godnatt. Andra delsystem ska läsa den, inte skriva den. | M |
| FRS-N-TP-01 | När Micke eller Annelie känns igen med minst 95 % säkerhet av entrékamerorna (cam8, cam9, cam10) två gånger medan det är Borta, ska hemstatus bli Hemma i 5 minuter så att man slipper bortalarm innan telefonen anslutit till wifi. | B |
| FRS-N-TP-02 | Om ingen telefon har anslutit efter 5 minuter ska hemstatus återgå till Borta, och ägaren få en notis. | B |
| FRS-N-TP-03 | Funktionen ska fungera varje gång man kommer hem, inte bara första gången. | M |
| FRS-N-JH-01 | När man jobbar hemifrån en arbetsdag och jobbdatorn kommer online ska skrivbords- och rumsbelysningen i arbetsrummet tändas, och skrivbordslampan släckas när datorn går offline. | K |
| FRS-N-JH-02 | Vid jobb hemifrån ska ringklockan och en knapp blinka med lamporna i arbetsrummet i stället för att bara ringa. | K |
| FRS-N-DI-01 | Diagnostiken ska visa hemstatus och varför den har det värdet. | B |

## 3. Kvalitetskrav

| ID | Krav |
|---|---|
| FRS-N-KV-01 | Att någon kommer hem eller rör sig i köket får inte stänga av något som används (t.ex. TV). |
| FRS-N-KV-02 | Gäster ska inte påverka om huset räknas som tomt, om de inte bor där. |

## 4. Öppna frågor

| ID | Fråga |
|---|---|
| FN-01 | Vilka telefoner ska räknas för Borta och Hemma? `group.track_for_home_devices` och `group.persons` innehåller olika personer (se AVV-N-03). |
| FN-02 | Ska TV, stereo och subbas stängas av vid Borta (som Harmony)? I dag stängs de av efter varje trigger (AVV-N-01). |
| FN-03 | Behövs fem nästan identiska godnatt-skript? |
