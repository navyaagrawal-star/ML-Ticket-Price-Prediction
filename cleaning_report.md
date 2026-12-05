# Cleaning report (Navya: Sports + Theater)

## Theater/theater-2026-07.csv
- Rows: 665 raw -> 374 after keeping cheapest price per day | Events: 61
- Duplicates: 0 full-row in raw file, 0 event+day in cleaned
- Missing: venue_size 374 (100%)
- Prices: min $60, median $114, max $344 (Absinthe - Las Vegas, 6 days out)
- days_before_event: 0 mismatches, 0 recorded after the event
- Days tracked per event: median 7, 13 events with < 5 days
- category: {'Theater': np.int64(374)}
- country: {'US': np.int64(374)}
- marketplace: {'Ticket Squeeze': np.int64(190), 'HelloTickets': np.int64(184)}
- Venues: 12 | venue_size found for 0% of venues, 0% of rows
- venue_type (share of events): theater 100%
- Saved cleaned table to cleaned/theater-2026-07.csv

**Flags**
- 3 events have missing days in their price history

## Theater/theater-2026-08.csv
- Rows: 5,317 raw -> 2,361 after keeping cheapest price per day | Events: 529
- Duplicates: 0 full-row in raw file, 0 event+day in cleaned
- Missing: venue_size 1,646 (70%)
- Prices: min $10.0, median $105, max $1,356.0 (The Whoopi Monologues - New York, 2 days out)
- days_before_event: 0 mismatches, 0 recorded after the event
- Days tracked per event: median 4, 285 events with < 5 days
- category: {'Theater': np.int64(2361)}
- country: {'US': np.int64(2361)}
- marketplace: {'HelloTickets': np.int64(1409), 'Ticket Squeeze': np.int64(857), 'TicketNetwork': np.int64(95)}
- Venues: 66 | venue_size found for 38% of venues, 30% of rows
- venue_type (share of events): theater 95%, casino/hotel 3%, arena 1%, other 1%, amphitheater 1%, music venue 0%
- Saved cleaned table to cleaned/theater-2026-08.csv

**Flags**
- 43 events have missing days in their price history

## Theater/theater-2026-09.csv
- Rows: 36,341 raw -> 12,223 after keeping cheapest price per day | Events: 1,030
- Duplicates: 0 full-row in raw file, 0 event+day in cleaned
- Missing: venue_size 8,678 (71%)
- Prices: min $2.0, median $90, max $981.0 (Disney's Beauty and the Beast - Las Vegas, 14 days out)
- days_before_event: 0 mismatches, 0 recorded after the event
- Days tracked per event: median 11, 74 events with < 5 days
- category: {'Theater': np.int64(12223)}
- country: {'US': np.int64(12223)}
- marketplace: {'HelloTickets': np.int64(10136), 'TicketNetwork': np.int64(1625), 'Ticket Squeeze': np.int64(462)}
- Venues: 79 | venue_size found for 19% of venues, 29% of rows
- venue_type (share of events): theater 93%, casino/hotel 6%, other 1%, arena 0%, club 0%, music venue 0%
- Saved cleaned table to cleaned/theater-2026-09.csv

**Flags**
- 3 rows are >5x their event's median price (spikes, maybe valid), across 2 events
- 41 events have missing days in their price history

## Theater/theater-2026-10.csv
- Rows: 66,992 raw -> 25,788 after keeping cheapest price per day | Events: 3,568
- Duplicates: 0 full-row in raw file, 0 event+day in cleaned
- Missing: venue_size 23,249 (90%), state 347 (1%)
- Prices: min $2.0, median $86, max $1,585.18 (Widespread Panic - 3 Day Pass, 20 days out)
- days_before_event: 0 mismatches, 0 recorded after the event
- Days tracked per event: median 6, 1561 events with < 5 days
- category: {'Theater': np.int64(25788)}
- country: {'US': np.int64(25441), 'GB': np.int64(169), 'CA': np.int64(130), 'ES': np.int64(27), 'FR': np.int64(10), 'NL': np.int64(7), 'SG': np.int64(4)}
- marketplace: {'HelloTickets': np.int64(14900), 'TicketNetwork': np.int64(5808), 'Ticket Squeeze': np.int64(5080)}
- Venues: 585 | venue_size found for 2% of venues, 10% of rows
- venue_type (share of events): theater 81%, arena 10%, casino/hotel 3%, other 2%, stadium 2%, club 1%, music venue 0%, amphitheater 0%
- Saved cleaned table to cleaned/theater-2026-10.csv

**Flags**
- 24 rows are >5x their event's median price (spikes, maybe valid), across 13 events
- 524 events have missing days in their price history
- 347 rows (1%) are outside the US (no state/region)

## Theater/theater-2026-11.csv
- Rows: 46,987 raw -> 17,546 after keeping cheapest price per day | Events: 1,676
- Duplicates: 0 full-row in raw file, 0 event+day in cleaned
- Missing: venue_size 16,290 (93%), state 861 (5%)
- Prices: min $5.78, median $80, max $809.0 (Blueys Big Play - Fresno, 5 days out)
- days_before_event: 0 mismatches, 0 recorded after the event
- Days tracked per event: median 8, 573 events with < 5 days
- category: {'Theater': np.int64(17546)}
- country: {'US': np.int64(16685), 'CA': np.int64(565), 'GB': np.int64(247), 'BE': np.int64(35), 'ES': np.int64(14)}
- marketplace: {'HelloTickets': np.int64(9791), 'Ticket Squeeze': np.int64(4256), 'TicketNetwork': np.int64(3499)}
- Venues: 365 | venue_size found for 3% of venues, 7% of rows
- venue_type (share of events): theater 80%, arena 13%, casino/hotel 3%, stadium 2%, other 2%, music venue 0%, amphitheater 0%
- Saved cleaned table to cleaned/theater-2026-11.csv

**Flags**
- 4 event_ids are not plain numbers, e.g. G5eVZ_fhIGzIz
- 3 rows are >5x their event's median price (spikes, maybe valid), across 1 events
- 388 events have missing days in their price history
- 861 rows (5%) are outside the US (no state/region)

## Sports/sports-2026-07.csv
- Rows: 859 raw -> 544 after keeping cheapest price per day | Events: 56
- Duplicates: 0 full-row in raw file, 0 event+day in cleaned
- Missing: act 544 (100%), venue_size 544 (100%)
- Prices: min $7, median $26, max $237 (Yankees at Cubs, 9 days out)
- days_before_event: 0 mismatches, 0 recorded after the event
- Days tracked per event: median 9, 0 events with < 5 days
- category: {'Sports': np.int64(544)}
- country: {'US': np.int64(544)}
- marketplace: {'Ticket Squeeze': np.int64(314), 'HelloTickets': np.int64(230)}
- Venues: 21 | venue_size found for 0% of venues, 0% of rows
- venue_type (share of events): stadium 96%, theater 4%
- Saved cleaned table to cleaned/sports-2026-07.csv

**Flags**
- none

## Sports/sports-2026-08.csv
- Rows: 9,175 raw -> 4,705 after keeping cheapest price per day | Events: 342
- Duplicates: 0 full-row in raw file, 0 event+day in cleaned
- Missing: act 4,705 (100%), venue_size 4,705 (100%)
- Prices: min $3.45, median $34, max $858.0 (Phillies at Twins, 8 days out)
- days_before_event: 0 mismatches, 0 recorded after the event
- Days tracked per event: median 12, 36 events with < 5 days
- category: {'Sports': np.int64(4705)}
- country: {'US': np.int64(4705)}
- marketplace: {'Ticket Squeeze': np.int64(3493), 'HelloTickets': np.int64(1177), 'TicketNetwork': np.int64(35)}
- Venues: 55 | venue_size found for 0% of venues, 0% of rows
- venue_type (share of events): stadium 95%, theater 4%, arena 1%, other 0%
- Saved cleaned table to cleaned/sports-2026-08.csv

**Flags**
- 11 events have missing days in their price history

## Sports/sports-2026-09.csv
- Rows: 33,706 raw -> 13,108 after keeping cheapest price per day | Events: 443
- Duplicates: 0 full-row in raw file, 0 event+day in cleaned
- Missing: act 13,108 (100%), venue_size 13,108 (100%)
- Prices: min $3.0, median $33, max $972.0 (TBD at Red Sox - AL Wild Card (HG 2), 33 days out)
- days_before_event: 0 mismatches, 0 recorded after the event
- Days tracked per event: median 25, 8 events with < 5 days
- category: {'Sports': np.int64(13108)}
- country: {'US': np.int64(13108)}
- marketplace: {'Ticket Squeeze': np.int64(6096), 'HelloTickets': np.int64(4759), 'TicketNetwork': np.int64(2253)}
- Venues: 85 | venue_size found for 0% of venues, 0% of rows
- venue_type (share of events): stadium 84%, arena 12%, theater 4%, other 0%
- Saved cleaned table to cleaned/sports-2026-09.csv

**Flags**
- 13 rows are >5x their event's median price (spikes, maybe valid), across 6 events
- 49 events have missing days in their price history
- 25 events are TBD / 'if necessary' playoff games (may never be played; consider excluding)

## Sports/sports-2026-10.csv
- Rows: 95,771 raw -> 36,289 after keeping cheapest price per day | Events: 1,427
- Duplicates: 0 full-row in raw file, 0 event+day in cleaned
- Missing: act 35,957 (99%), venue_size 36,289 (100%), state 2,143 (6%)
- Prices: min $1.15, median $50, max $70,070.0 (TBD at Philadelphia Phillies - World Series (Home Game 2), 60 days out)
- days_before_event: 0 mismatches, 0 recorded after the event
- Days tracked per event: median 16, 226 events with < 5 days
- category: {'Sports': np.int64(36289)}
- country: {'US': np.int64(34209), 'CA': np.int64(1355), 'GB': np.int64(318), 'IT': np.int64(142), 'ES': np.int64(106), 'DE': np.int64(90), 'PT': np.int64(33), 'FR': np.int64(27), 'SG': np.int64(9)}
- marketplace: {'HelloTickets': np.int64(22349), 'Ticket Squeeze': np.int64(7837), 'TicketNetwork': np.int64(6103)}
- Venues: 478 | venue_size found for 0% of venues, 0% of rows
- venue_type (share of events): arena 47%, stadium 45%, other 5%, theater 1%, amphitheater 1%, music venue 0%, casino/hotel 0%
- Saved cleaned table to cleaned/sports-2026-10.csv

**Flags**
- 4 event_ids are not plain numbers, e.g. vv1AOvPo8GAu930o
- 63 US rows have no state (city not found). Top cities: {'Saint Louis': np.int64(18), 'Chestnut Hill': np.int64(16), 'Allston': np.int64(11), 'Dekalb': np.int64(6), 'Winnipeg': np.int64(4)}
- Very high max price $70,070.0 (TBD at Philadelphia Phillies - World Series (Home Game 2)), check it is real
- 13 rows are >5x their event's median price (spikes, maybe valid), across 5 events
- 536 events have missing days in their price history
- 77 events are TBD / 'if necessary' playoff games (may never be played; consider excluding)
- 2,080 rows (6%) are outside the US (no state/region)

## Sports/sports-2026-11.csv
- Rows: 76,189 raw -> 27,246 after keeping cheapest price per day | Events: 874
- Duplicates: 0 full-row in raw file, 0 event+day in cleaned
- Missing: act 26,979 (99%), venue_size 27,246 (100%), state 1,940 (7%)
- Prices: min $1.15, median $39, max $1,998.0 (Greenville Swamp Rabbits vs. Orlando Solar Bears, 38 days out)
- days_before_event: 0 mismatches, 0 recorded after the event
- Days tracked per event: median 26, 76 events with < 5 days
- category: {'Sports': np.int64(27246)}
- country: {'US': np.int64(25412), 'CA': np.int64(1099), 'GB': np.int64(231), 'ES': np.int64(210), 'IT': np.int64(84), 'IE': np.int64(48), 'DE': np.int64(42), 'BR': np.int64(41), 'PT': np.int64(35), 'NL': np.int64(29), 'AU': np.int64(8), 'CZ': np.int64(7)}
- marketplace: {'HelloTickets': np.int64(16975), 'Ticket Squeeze': np.int64(5931), 'TicketNetwork': np.int64(4340)}
- Venues: 443 | venue_size found for 0% of venues, 0% of rows
- venue_type (share of events): arena 61%, stadium 31%, other 4%, amphitheater 2%, theater 1%, casino/hotel 0%
- Saved cleaned table to cleaned/sports-2026-11.csv

**Flags**
- 8 event_ids are not plain numbers, e.g. vvG1VZ_fUxBg07
- 106 US rows have no state (city not found). Top cities: {'Chestnut Hill': np.int64(42), 'Orchard Park': np.int64(29), 'U.S.A.F. Academy': np.int64(14), 'Dekalb': np.int64(12), 'Lorman': np.int64(8)}
- 9 rows are >5x their event's median price (spikes, maybe valid), across 5 events
- 466 events have missing days in their price history
- 1,834 rows (7%) are outside the US (no state/region)
