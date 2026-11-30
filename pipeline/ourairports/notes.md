# OurAirports: source notes

I am using the OurAirports dataset for my part of our flight delay project. I downloaded the `airports.csv` file from the [OurAirports data page](https://ourairports.com/data/) on November 9, 2026, at 18:20 UTC. The file is around 12 MB and contains 86,350 rows and 19 columns. The columns are `id`, `ident`, `type`, `name`, `latitude_deg`, `longitude_deg`, `elevation_ft`, `continent`, `iso_country`, `iso_region`, `municipality`, `scheduled_service`, `icao_code`, `iata_code`, `gps_code`, `local_code`, `home_link`, `wikipedia_link`, and `keywords`. For me, this dataset is important because it gives us the airport codes and coordinates needed to connect flight records with weather data, which will help us understand how much weather actually contributes to flight delays.

Source file: https://davidmegginson.github.io/ourairports-data/airports.csv

## Airport bridge (Milestone 3, #98)

`bridge.sql` builds `integrated.airport_bridge`, one row for each of the six study airports (ATL, DEN, DFW, JFK, ORD, PIT). It links the key each dataset uses: the IATA code for BTS, the GHCND station for NOAA daily weather, and the state FIPS plus county FIPS or forecast zone for Storm Events.

Where each value comes from (looked up November 30, 2026):

| Value | Source |
| --- | --- |
| Name and coordinates | `clean.airports` (OurAirports) |
| GHCND station | Henry's NOAA notes (`pipeline/noaa_weather/notes.md`), checked against the station IDs in `clean.noaa_daily` |
| County and forecast zone | The National Weather Service points API at each airport's coordinates, `https://api.weather.gov/points/<lat>,<lon>`, fields `county` and `forecastZone` |
| State FIPS | US Census state FIPS codes, https://www.census.gov/library/reference/code-lists/ansi.html |

| Airport | GHCND station | State FIPS | County (FIPS) | Forecast zone |
| --- | --- | --- | --- | --- |
| ATL | USW00013874 | 13 | Clayton (063) | GAZ055 |
| DEN | USW00003017 | 08 | Denver (031) | COZ040 |
| DFW | USW00003927 | 48 | Tarrant (439) | TXZ118 |
| JFK | USW00094789 | 36 | Queens (081) | NYZ178 |
| ORD | USW00094846 | 17 | Cook (031) | ILZ104 |
| PIT | USW00094823 | 42 | Allegheny (003) | PAZ021 |

I checked each key against NCEI's 2026 Storm Events details file (dated Nov 19, 2026). Every county and zone appears there with the expected name, for example Cook County (366 events) and zone ILZ104, "Central Cook County" (13 events). ATL and DFW each sit in two counties. The bridge uses the county at the airport's OurAirports coordinates (Clayton for ATL, Tarrant for DFW), which means Fulton County (ATL) and Dallas County (DFW) events are not matched. This is logged in the quality log.

The script reruns cleanly. It stops with an error if any airport is missing from `clean.airports` or has a blank key.
