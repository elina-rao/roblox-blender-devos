---
title: Norwegian Weather Sea and Seasons
date: 2026-12-28
tags: [roleplay, weather, norway, environment]
status: researched
---

# Norwegian Weather Sea and Seasons

Numbers and words for believable Norwegian weather. Checked 2026-12-28.

## Wind
The `force` column is what the kit's `Sea.state` and the wind script take.

| Force | Name | m/s | On land and at sea |
|---|---|---|---|
| 1 | flau vind | 0.3–1.5 | smoke drifts |
| 2 | svak vind | 1.6–3.3 | leaves rustle |
| 3 | lett bris | 3.4–5.4 | flags move |
| 4 | laber bris | 5.5–7.9 | small white tops |
| 5 | frisk bris | 8.0–10.7 | small trees sway |
| 6 | liten kuling | 10.8–13.8 | small boats should stay in |
| 7 | stiv kuling | 13.9–17.1 | hard to walk against |
| 8 | sterk kuling | 17.2–20.7 | ferries may stop |
| 9 | liten storm | 20.8–24.4 | loose things fly |
| 10 | full storm | 24.5–28.4 | trees fall |
| 11 | sterk storm | 28.5–32.6 | rare on land |
| 12 | orkan | over 32.6 | big damage |

The names and speeds are from the source; the last column is design help.

## Water and light
- Surface water in February: about 5 °C at Stad and 3.5 °C in Nordland and Finnmark. In August: about 14 °C and 9 to 12 °C. Long-term averages read from graphs.
- Tromsø has no sun from late November to mid-January, but some blue light around noon. *(Dates not confirmed from a primary source.)*
- A clear night with northern lights is worth a server event.

## Weather plan for a server day

| Share of time | Weather |
|---|---|
| 55 % | force 2–4, changing clouds |
| 25 % | force 5–6, rain showers |
| 12 % | fog or snow, little wind |
| 8 % | force 8+, warned 5 minutes before |

The warning is the game: skippers go home, volunteers go on duty, the dispatcher gets ready.

## How to do it
The server owns the state and changes it slowly. See [[Wind Weather and Vehicle Constraints]] for the script and [[Weather System Architecture - State Machine, Transitions and Replication]] for the full system.

## Common mistakes
- Rain straight down in a storm. Tilt it with the wind.
- Night so dark on a phone that nothing is visible. Test at half brightness.
- Snow on the ground at once. Blend the ground material over minutes.

## How to test
Stand on one quay and step through force 2, 5 and 9, by day and by night, on a phone screen. **Design only; not built.**

## References
- [Beaufort scale, Norwegian names](https://snl.no/Beauforts_vindskala) — encyclopedia
- [Douglas sea scale](https://en.wikipedia.org/wiki/Douglas_sea_scale) — encyclopedia
- [Coastal sea temperatures (PDF)](https://hi.no/resources/publikasjoner/fisken-og-havet/74739/nr._13-2001._havforskningsinstituttets_termografstasjoner.pdf) — research institute · averages

See also: [[Norwegian RP Considerations]] · [[Lighting and Atmosphere]]

Links: [[Roleplay Systems MOC]] · [[00 Home]]
