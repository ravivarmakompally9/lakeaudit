# Can a GPS point be turned into a survey number? First test on Gudem Cheruvu (HMDA lake 1928)

HMDA publishes, for each lake, a "CADASTRAL" map: its FTL line drawn over the village survey map, with survey numbers.
(https://lakes.hmda.gov.in/hmdalake/1928_Gudem%20Cheruvu_CADASTRAL.pdf, scanned image, not stored here.)

1. `geo.py`: the blue FTL line on the scan is matched to the same line's coordinates from the FTL sheet
   (reference/hmda_ftl/vertices/1928.csv) with a scale-rotation-shift fit. Result: 0.343 m per pixel, 4.8° rotation, the blue line
   sits a median 3.8 m (90 % within 14 m) from HMDA's coordinates. So the map can be placed on the ground.
2. `parcels.py` (and a contrast-based variant): cut each survey parcel out of the scan and compare its area with HMDA's survey list.
   Closed parcels came out near the listed area (survey 11: 1.11-1.13x; survey 13: 0.68-0.71x). Parcels 10, 14 and 15 leaked through
   gaps in faint lines. Automatic cutting is not reliable on these scans: parcels should be traced by a person on the placed map.

Limits: one lake; village survey maps are old drawings and are not exact on the ground; near a parcel edge the app must not pick one.
