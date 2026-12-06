# Captions — annual surface-water frequency vs HMDA FTL (paper/frequency/)

Method for all three: Sentinel-2 L2A (earth-search v1), every scene of the calendar year with scene
cloud cover < 60 %; a pixel observation is *clear* when SCL ∉ {0, 1, 3, 8, 9, 10} and both bands are
valid, and *water* when MNDWI = (B03 − B11)/(B03 + B11) > 0 (Xu 2006). F = water / clear per 20 m pixel
(Zou et al. 2017; Shukla et al. 2025). Each acquisition date counts once per pixel (overlapping MGRS
tiles and reprocessed products are de-duplicated). MWb: F ≥ 0.25; YLWb: F ≥ 0.75; SWb: 0.25 ≤ F < 0.75.
Areas are clipped to HMDA's polygon (pixel-centre rule; the polygon is closed by a straight line across
the dam side, which the sheet does not tabulate). Percentages are of the FTL area printed on the sheet.
These are water witnesses: land that is lake bed but not water in the year is not seen.

**freq_maps.png** — Annual surface-water frequency F for 2025 at seven HMDA-notified lakes, 20 m
Sentinel-2 grid. Pixels with F < 0.25 are drawn grey (clear, not water); white means no clear
observation. Black line: HMDA's tabulated FTL vertices (Gurram Cheruvu longitudes corrected from the
printed 72° to 78°); dotted: the straight closing side across the dam. Each panel has its own scale;
the inset gives MWb and YLWb as % of the printed FTL area and n, the median number of clear
observations inside the polygon.

**freq_bars.png** — Year-long (F ≥ 0.75) and seasonal (0.25 ≤ F < 0.75) water inside HMDA's polygon in
2025, as % of the printed FTL area, for the 30 sheets, sorted by MWb. Bold labels with ▲: the nine
named lakes; the rest are the random sample of 21 sheets. "0": no pixel reached F ≥ 0.25. † would mark a
low-confidence lake-year (median < 12 clear observations). Lakes under ~3 ac span fewer than ~30
pixels, so their percentages move in steps of several per cent.

**freq_change.png** — Maximum (MWb), year-long (YLWb) and seasonal (SWb) water inside HMDA's polygon for
the nine named lakes, 2019 vs 2025, in acres (each panel has its own axis; lakes ordered by printed FTL
area). Numbers at the bar ends are acres.
