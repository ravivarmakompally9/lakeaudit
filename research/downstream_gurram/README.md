# Where does the water go if a lake overflows? First test (exploratory, one event)

Question: from the dam side of HMDA's line and a public height map alone, would we have named the colonies hit when
Gurram Cheruvu (also called Balapur lake in the news) breached on the night of 17-18 Oct 2020?

`flow.py`: Copernicus 30 m height map, 100 runs with random height error (1.5 m), water followed downhill from the dam, zone =
within 400 m of the path and at most 3 m above it. Settings were fixed before looking at the result.
Result: 4 of the 6 places named in the news are in the zone in at least half of the runs, against 4 of the 93 other OpenStreetMap
places within 3.5 km (one-sided Fisher p = 0.0003). Missed: Indira Nagar and Shivaji Nagar (common names; a "Sivaji Nagar" is in the zone).

`s1.py`: Sentinel-1 radar water area. It did NOT work as a fullness gauge here: 6 % of HMDA's full area on 9 Oct 2020, eight days
before the breach. Floating plants probably hide the water.

Limits: one event; news lists are incomplete; places are single points, not areas; the height map includes buildings; no drains,
depth, volume or arrival time. This is not a dam-safety or flood forecast. `places.json` (c) OpenStreetMap contributors, ODbL.
News: thehansindia.com 20 Oct 2020; thenewsminute.com 18 Oct 2020 (two reports).
