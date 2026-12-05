# Method B (abstract, Objective 5): trace the printed water level on a height map

Run: `python research/level_contour/level_contour.py` (rules are in the script's docstring, fixed before looking).
26 transcribed sheets print their full tank level as a height above sea level (4 use a local "+100 m" level and are skipped).

Result (5 Dec 2026, Copernicus GLO-30):
- The height map agrees with HMDA: along HMDA's tabulated shore it reads a median of +0.9 m above the printed level
  (middle half +0.3 to +1.4 m). One exception: 2500/10 reads 19.9 m below its printed level.
- Tracing the level does NOT redraw the line: in 20 of 26 lakes the water "spills" out of the 1 km window, because the lake bed
  is only 1 to 9 m below the level and the dam and the land below it are not higher than that on a 30 m height map.
  Of the 6 that did not spill, none came close (IoU 0.00 to 0.33). Shifting the level by the other lakes' median makes it worse (24 spill).
- So, with free 30 m height data, neither method (water seen, or level traced) can stand in for HMDA's line. For lakes with no
  published line, the app should say so rather than draw one.
