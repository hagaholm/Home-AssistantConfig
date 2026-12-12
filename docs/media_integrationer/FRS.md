# FRS – Media, integrationer och notiser

| | |
|---|---|
| Version | 0.1 (utkast) |
| Datum | 2026-11-30 |
| Relaterade dokument | [SRS.md](SRS.md) · [TEST_L0.md](TEST_L0.md) · [TEST_L1.md](TEST_L1.md) |

## 1. Omfattning

**Ingår:** vardagsrummets media (Harmony, Yamaha-receiver, subbas, TV-bänkens ström, WiiM), ringklockor, Oral-B-batterivarning, Volvo-notiser, Zwift i förrådet, sändning av utetemperatur och ljus till Flacksta, MQTT-givare från Raspberry Pi, Tellstick, talsyntes och röstassistentens godnatt-switch.

## 2. Funktionella krav

### 2.1 Media

| ID | Krav | Prio |
|---|---|---|
| FRS-M-ME-01 | Harmony-aktiviteterna (TV, radio, Chromecast, Spotify, Chromecast Ultra, Chromecast Ultra radio, av) ska kunna startas med skript. | M |
| FRS-M-ME-02 | När en aktivitet startas från avstängt läge ska TV-bänkens ström och TV:n slås på och aktiviteten startas om när enheterna har vaknat. Radio ska dessutom spela P3 på WiiM. | M |
| FRS-M-ME-03 | Subbasen ska slås på när en aktivitet startar och av vid PowerOff. Den ska också slås på över ca 59 % volym och av under. | B |
| FRS-M-ME-04 | Före 09:00 ska volymen begränsas till 45 % när en aktivitet startar. | B |
| FRS-M-ME-05 | Rörelse vid TV-bänken ska slå på TV-bänkens ström och TV:n. | K |
| FRS-M-ME-06 | WiiM ska kunna spela P3 och byta till Spotify. | K |

### 2.2 Notiser och larm

| ID | Krav | Prio |
|---|---|---|
| FRS-M-RK-01 | När det ringer på (tvättstuga eller hall) ska ägaren få en notis med bild från närmaste kamera, märkt dag, natt eller borta. | M |
| FRS-M-RK-02 | När någon är hemma ska vitrinskåpet i vardagsrummet blinka när det ringer. | B |
| FRS-M-RK-03 | Ringklockan ska vara avstängd när ingen är hemma och påslagen när någon är hemma. | B |
| FRS-M-OB-01 | Badrummets takspottar ska blinka när en Oral-B-tandborstes batteri går under 12, 8 och 4 %: en gång för den ena borsten, två gånger för den andra. | K |
| FRS-M-VO-01 | Ägaren ska kunna få en notis när bilen startar och stannar. | K |

### 2.3 Integrationer

| ID | Krav | Prio |
|---|---|---|
| FRS-M-ZW-01 | När Zwift startar (Apple TV i förrådet online) ska förrådets värme pausas. Se klimat FRS-FO-04. | B |
| FRS-M-FL-01 | Utetemperatur och ljusstyrka ska skickas till Flacksta när de ändras, högst en gång per minut, och inte när värdet saknas. | K |
| FRS-M-MQ-01 | Ljusgivaren (TSL2591) och 1-Wire-givarna (ute, vind, uterum, sovrum, FTX uteluft/avluft/tilluft/frånluft) ska läsas från MQTT. | M |
| FRS-M-TE-01 | Tellstick-brytare, rullgardiner och 433 MHz-givare ska fungera via Tellstick-tillägget. | B |
| FRS-M-TT-01 | Talsyntes ska finnas (Google Translate). | K |
| FRS-M-GO-01 | Röstassistentens "godnatt" ska köra godnatt-skriptet. Se [Närvaro](../narvaro/FRS.md). | B |

## 3. Kvalitetskrav

| ID | Krav |
|---|---|
| FRS-M-KV-01 | Integrationer får inte styra utrustning som ett annat delsystem redan styr (t.ex. värme och avfuktare). |
| FRS-M-KV-02 | Nycklar och adresser till externa tjänster ska ligga i `secrets.yaml`. |
| FRS-M-KV-03 | Media ska inte slås på när ingen är hemma eller alla sover, utan att någon har bett om det. |

## 4. Öppna frågor

| ID | Fråga |
|---|---|
| FM-01 | Varför slås garagets avfuktare på när Zwift startar? |
| FM-02 | Ska rörelse vid TV-bänken slå på strömmen även nattetid och när ingen är hemma? |
| FM-03 | Ska bilnotiserna gälla varje gång? I dag stänger de av sig själva efter första gången. |
