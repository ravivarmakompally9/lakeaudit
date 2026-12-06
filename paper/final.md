# Can Free Satellite Data Reconstruct Notified Lake Boundaries? An Evaluation against HMDA Full Tank Level Records in Hyderabad

Kompally Ravi Varma, Battini Navtej Reddy, Gugulothu Nandini, Dr. Ruqqaiya Begum
Department of Computer Science and Engineering, Vardhaman College of Engineering, Hyderabad, India

## Abstract
In Hyderabad, whether land near a lake can be built on depends on the lake's Full Tank Level (FTL) line, which is notified by the Hyderabad Metropolitan Development Authority (HMDA), and on the statutory buffer around it. HMDA's register lists 2,980 lakes, of which 1,352 carry a final notification. Satellite records are often proposed as a way to draw this line where no notification exists yet. We test that idea directly, treating HMDA's published line as the reference. We transcribed the coordinate tables of 30 HMDA FTL sheets (1,153 vertices), checked each against the side lengths and perimeter printed on the same sheet, and evaluated two reconstruction methods. Method A, the maximum post-monsoon water extent observed by Sentinel-2 in 2019–2025, covered only 32–69 % of the notified area on seven lakes, with median gaps of 40–145 m between the two lines along the tabulated shore. Method B, tracing each sheet's printed FTL level on the 30 m Copernicus height model, agreed with HMDA's line in height (median difference +0.95 m) but did not reproduce it: in 20 of 26 lakes the traced water escaped the lake. We conclude that free satellite data cannot stand in for the notified line, so public tools should use HMDA's line where it exists and decline to answer where it does not. We also show a first step towards linking a GPS position to HMDA's survey-number records: the lake's cadastral map was placed on the ground to within a median of 3.8 m.

Index Terms: full tank level, urban lakes, Sentinel-2, MNDWI, digital elevation model, map digitisation, Hyderabad

## I. Introduction
Hyderabad grew around a network of tanks that stored monsoon water and passed surplus from one tank to the next. News reports of a National Remote Sensing Centre presentation put the loss of the city's lake area at about 61 % between 1979 and 2024 [1, 2]. The legal protection of a lake rests on its Full Tank Level (FTL): the line the water reaches when the lake is full. Under G.O.Ms.No.168, construction is restricted inside this line and within a buffer around it, 30 m wide for lakes of 10 ha or more and 9 m otherwise [3, 4]. HMDA publishes the FTL of each lake as a scanned survey sheet on its lakes portal [5]. Of the 2,980 lakes listed there, 1,352 have a final notification and 1,628 a preliminary one only.

Satellite imagery is an attractive way to extend this coverage. The base work for this study, Shukla et al. [6], mapped surface water in Bengaluru from 1992 to 2020 by computing how often each pixel was observed as water in a year, and classified maximum, year-long and seasonal water bodies following Zou et al. [7]. Methods of this kind describe where water is. They do not say where the legal line is, and their agreement with a notified boundary has, to our knowledge, not been measured for Hyderabad.

This paper asks one question: can free satellite data reproduce HMDA's notified FTL line? It makes four contributions:
1. A transcription of 30 HMDA FTL sheets into coordinates, with a checksum based on each sheet's own printed side lengths.
2. An evaluation of reconstruction from observed water (Method A) against HMDA's line on seven lakes, in metres.
3. An evaluation of reconstruction from each sheet's printed FTL level on a public height model (Method B) on 26 lakes.
4. A first test of placing HMDA's cadastral map on the ground, so that a GPS position can be related to the survey numbers HMDA lists for each lake.

HMDA's line is the reference throughout. The study measures the satellite methods against it, not the other way round.

## II. Related Work
Satellite mapping of open water rests on simple spectral indices. NDWI [8] contrasts green and near-infrared reflectance. MNDWI [9] replaces near-infrared with shortwave infrared to suppress built-up noise. AWEI [10] was designed for scenes with shadow and dark urban surfaces. A water/non-water threshold is commonly set per scene by Otsu's method [11]. At global scale, Pekel et al. [12] classified three decades of Landsat into permanent and seasonal water. Zou et al. [7] defined annual water frequency, the share of clear observations in which a pixel is water, and derived maximum, year-long and seasonal extents from it. Our base paper, Shukla et al. [6], applied this frequency framework to Bengaluru for 1992–2020 on Google Earth Engine and linked the decline of surface water bodies to rainfall and urbanisation. Sentinel-2 [13] gives free 10–20 m imagery every few days, and Copernicus GLO-30 [14, 15] is among the most accurate free DEMs.

For Hyderabad, satellite and elevation data have been used to analyse the 2016 and 2020 urban floods [16, 17]. Lake studies have focused on water quality [18, 19] and on the governance of lake commons [20]. The closest prior work is a conference abstract [21] that took FTL boundaries as a fixed baseline. It used them to score the degradation of about 2,800 lakes with Sentinel-2. In Bengaluru, Kulranjan and Srinivasan [22] modelled a 44-lake cascade from satellite-observed surface areas.

Outside India, Kuikel et al. [23] compared Sentinel-2 lake outlines with cadastral maps and ground surveys in Pokhara. They found the satellite outlines smaller. A limited search (Crossref, OpenAlex and web search, December 2026) found no study that measures how closely satellite-observed water extent reproduces notified FTL lines in Hyderabad. The register's lake-wise FTL and cadastral sheets [5], read with the statutory buffer rules [3, 4], make such a measurement possible. Digitising those sheets draws on work on vectorising scanned cadastral maps [24].

## III. Data
A. HMDA records. For each lake the portal provides up to three scanned documents: the FTL sheet (a drawing with a vertex table of latitude, longitude and the distance from the previous vertex, plus a "Lake details" box giving the FTL level, FTL area, perimeter and dam length), a cadastral map (the FTL line drawn over the village survey map), and, for finally notified lakes, a statement of the survey numbers inside the FTL and buffer. We fetched 30 FTL sheets on 3 December 2026: nine lakes from our project's lake list (the "named" group) and 21 drawn at random with a fixed seed from the register, 14 with a final notification and 7 with a preliminary one only. Rates are reported for the random group only. Fig. 1 shows the locations and Fig. 2 part of one sheet.

![Locations of the 30 transcribed HMDA FTL sheets (centroid of each vertex table), by sample group and register status. Gurram Cheruvu's sheet prints its longitude as 72° E and is drawn at 78° E.](figures/fig1_locations.png)

![wide|Part of a published HMDA FTL sheet (Pethala Kunta, ID 1306): (a) the drawn FTL line with its hatched 9 m buffer and the dam along the bottom, (b) the printed vertex table (latitude, longitude, side length), (c) the lake-details box with printed area, level, perimeter and dam length.](figures/fig2_sheet_example.png)

B. Sentinel-2. Level-2A [13] surface reflectance from the public AWS archive, accessed through the earth-search STAC catalogue. For each year from 2019 to 2025 we used one post-monsoon scene (15 October to 31 December), the clearest whose lake window had at most 15 % cloud, cloud shadow or cirrus in the scene classification layer.

C. Height model. The Copernicus GLO-30 digital surface model (30 m) [14, 15], read from its public cloud archive. It is a surface model: it includes buildings and trees.

## IV. Methods
A. Transcription and checks. Tables were read by the macOS Vision text recogniser on enlarged crops and by eye on the original scans. Wherever a sheet prints side lengths, every side computed from the transcribed coordinates was compared with the printed one; a mismatch above 0.35 m sent the row back for reading. Where a digit was ambiguous between look-alike characters (5/6, 3/8/9), the choice that matched the printed side was kept and logged. Values were stored exactly as printed. Each sheet was then checked for internal consistency: all vertices inside the region, a simple closed polygon, printed sides within 5 m (or 5 %) of the computed ones, and printed perimeter within 2 % of the computed one. The dam (bund) side of most sheets is drawn as a curve without coordinates, so the perimeter was accepted if it matched either the straight closing side or the printed dam length.

B. Method A: maximum observed water extent. For each scene we computed the Modified Normalised Difference Water Index, MNDWI = (G − SWIR1)/(G + SWIR1) [9], on a 20 m grid, and chose a threshold by Otsu's method [11] inside a window of 600 m around the lake, with a floor of 0. Connected water touching the lake was kept. The yearly masks were combined into the maximum observed extent.

C. Method B: printed level on the height model. For the 26 sheets whose FTL level is a height above sea level, we started at the lowest height-model cell inside HMDA's line and filled every connected cell at or below the printed level, within a window 1 km beyond the line. A fill reaching the window edge was counted as spilled. These rules were fixed before any result was seen. A variant shifted each lake's level by the median height difference of the other lakes.

D. Comparison. Because the dam side has no coordinates, distances were measured only along the tabulated shore: points every 5 m along HMDA's line, distance to the nearest edge of the reconstructed area. We report the median and 95th percentile, the share of shore within 30 m, and the reconstructed area as a share of the area printed on the sheet.

E. Placing the cadastral map. The blue FTL line on the cadastral scan was matched to the same line's coordinates from the FTL sheet with a scale-rotation-shift fit, refined by iterative closest point with a robust loss.

## V. Results
### A. Transcription and sheet consistency
The 30 sheets gave 1,153 vertices: 796 read by text recognition, 332 by eye, and 25 where a look-alike digit was settled by the printed side length (each change logged). Twenty-eight sheets print side lengths. Of their 1,082 sides, 1,058 (97.8 %) match the transcribed coordinates within 0.35 m (median difference 0.03 m). Leaving out the sides whose digits were settled using the printed length, 1,015 of 1,039 match within 0.35 m and 1,027 within 5 m. All 12 sides that differ by more than 5 m are on one sheet.

Table I summarises the consistency checks. In the random group, none of the 14 finally notified sheets and 3 of the 7 preliminary sheets were flagged. Before the dam side was allowed for, 8 of the 21 random sheets failed the perimeter check, which shows how much a straight closing line can mislead. One named sheet prints a longitude of 72° instead of 78° on all of its 53 vertices; with 78°, it passes all three checks.

Table: Sheets flagged by the consistency checks
| Group | Status | Sheets | Flagged |
|---|---|---|---|
| Random | Final | 14 | 0 |
| Random | Preliminary | 7 | 3 |
| Named | Final | 1 | 1 |
| Named | Preliminary | 8 | 3 |

### B. Method A: observed water
Table II and Fig. 3 compare the maximum observed water extent with HMDA's line on the seven named lakes. The satellite water covered a median of 50 % of the area printed on the sheet (range 32–69 %). Along the tabulated shore, the median distance to the water edge was 40–145 m, and only 0–40 % of the shore lay within 30 m of it. In every lake, 96–100 % of HMDA's tabulated shore lay outside the observed water: the water sits inside the notified line. These lakes were chosen by us, so they illustrate the pattern but do not give a rate.

Table: Method A against HMDA's line (seven named lakes)
| Lake | Area seen (% of printed) | Median gap (m) | Shore within 30 m (%) |
|---|---|---|---|
| Pedda Cheruvu, Ramanthapur | 37 | 119 | 18 |
| Mir Alam Tank | 69 | 56 | 21 |
| Gurram Cheruvu | 32 | 145 | 0 |
| Nalla Cheruvu, Kukatpally | 49 | 65 | 0 |
| Durgam Cheruvu | 50 | 40 | 40 |
| Nalla Cheruvu, Uppal | 58 | 58 | 17 |
| Pedda Cheruvu, Ameenpur | 63 | 82 | 6 |

![wide|Method A on the seven named lakes: HMDA's tabulated shore (black; dotted = dam side, drawn but not tabulated) and the maximum post-monsoon water extent observed by Sentinel-2 in 2019–2025 (blue), with the observed area as a share of the printed area and the median gap along the tabulated shore. *Gurram Cheruvu's longitude printed as 72° and read as 78°.](figures/fig3_methodA.png)

### C. Method B: printed level on the height model
Twenty-six sheets print their FTL level as a height above sea level; four use a local datum and were skipped. Along HMDA's tabulated shore, the height model read a median of +0.95 m above the printed level (middle half +0.35 to +1.38 m; Fig. 5); one sheet was an outlier at −19.9 m. Tracing the level, however, did not reproduce the line (Fig. 4). In 20 of the 26 lakes the fill spilled out of the window, one produced no region, and the remaining five reached an IoU of only 0.00–0.33 (median 0.12). Shifting each level by the other lakes' median difference made it worse: 24 of 26 spilled.

![wide|Method B on the Copernicus GLO-30 height model (colour: height minus printed FTL level) within about 1 km of the lake: (a) Pedda Cheruvu, Ramanthapur, where the fill stays in the window but covers 0.35 times the printed area (IoU 0.33); (b) Gudem Cheruvu, where the fill spills out of the window, as it did for 20 of the 26 lakes.](figures/fig4_methodB.png)

![Height-model height along HMDA's tabulated shore minus the printed FTL level for 26 sheets: median +0.95 m, middle half +0.35 to +1.38 m (shaded). One sheet (−19.9 m) is off scale.](figures/fig5_heights.png)

### D. Placing a cadastral map on the ground
For Gudem Cheruvu, the drawn FTL line on the cadastral map was fitted to the line through the sheet's 17 tabulated vertices, with a scale of 0.343 m per pixel and a rotation of 4.8°. The drawn line then lay within a median of 3.8 m of HMDA's vertices (90 % within 14 m; Fig. 6), so the survey parcels drawn on the map can be related to ground positions. An automatic attempt to cut out individual parcels was only partly successful: two closed parcels came out at 1.11–1.13 and 0.68–0.71 times their listed areas, while three others merged through gaps in faint lines. Parcels therefore need to be traced by hand on the placed map.

![HMDA's cadastral map of Gudem Cheruvu (ID 1928) placed on the ground by fitting its drawn FTL line (blue) to the sheet's tabulated vertices (yellow). Fit: 0.343 m per pixel, 4.8° rotation; drawn line within a median 3.8 m of the vertices (90 % within 14 m). Single lake.](figures/fig6_cadastral.png)

## VI. Discussion
Observed water is not the lake. The FTL marks the lake when full; many years are not full, parts of lake beds are silted, covered by plants or built on, and one post-monsoon scene per year can miss the highest water. In our seven lakes the satellite water lay almost entirely inside HMDA's line, so Method A is a lower bound on the lake, not an estimate of its legal edge. The 9 m and 30 m buffers are smaller than every median gap we measured, so a tool that treated observed water as the lake would misjudge land within the buffer and well beyond it.

The height model and HMDA agree on level but not on line. That the model reads close to the printed FTL along HMDA's shore suggests the sheets and the model share a datum. The failure is one of resolution: lake beds lie only a few metres below the FTL, and at 30 m the model does not resolve the dams that hold the water in, so a level fill escapes. A finer surface model might change this; with free 30 m data it does not work.

Digitising the sheets needs checks, as in other work on vectorising scanned cadastral maps [24]. The sheets' own side lengths make a strong checksum, and they caught both reading errors and a small number of internal inconsistencies, for example a longitude printed as 72° instead of 78° on all vertices of one sheet. A digitisation pipeline should apply such checks before any line is used, and should refer the person to HMDA when a sheet cannot be resolved.

Implications for public tools. Where HMDA has published a line, a tool should use it. Where it has not, the honest answer is "no notified line yet", not a satellite estimate. A position-based answer should also decline when the GPS uncertainty, which is often several metres in cities [25], is larger than the distance to the line.

Limitations. All transcriptions are a single reading by the authors and await an independent second reading. The samples are small: seven lakes for Method A, 26 for Method B and one lake for the cadastral test. Method A used one scene per year for 2019–2025. The height model is a 30 m surface model. Nothing in this study is a legal determination.

## VII. Conclusion and Future Work
Free satellite data, used either as observed water or as a traced level, did not reproduce HMDA's notified FTL lines. The notified line should remain the basis of any public answer, with a refusal where it does not exist. Future work will (i) add the base paper's water-frequency analysis from 2004 to show each lake's history alongside the notified line, (ii) complete the second reading and extend the sample, and (iii) place more cadastral maps on the ground so that a GPS position can be related to HMDA's survey-number records.

## Acknowledgement
We thank our guide, Dr. Ruqqaiya Begum, and the Department of Computer Science and Engineering, Vardhaman College of Engineering. HMDA's documents are used as published on its lakes portal.

## References
[1] A. C. Williams, "Hyderabad lakes shrink by 61% from 1979 to 2024: NRSC," NewsMeter, 12 Aug. 2024. [Online]. Available: https://newsmeter.in/top-stories/hyderabad-lakes-shrink-by-61-percent-from-1979-to-2024-nrsc-734065
[2] N. Bommala, "Hyderabad's shrinking lakes trigger HYDRAA action plan," Deccan Chronicle, 18 Mar. 2026. [Online]. Available: https://www.deccanchronicle.com/southern-states/telangana/hyderabads-shrinking-lakes-trigger-hydraa-action-plan-1944775
[3] Government of Andhra Pradesh, Municipal Administration & Urban Development (M) Dept., "Andhra Pradesh Building Rules, 2012," G.O.Ms.No.168, 7 Apr. 2012.
[4] Hyderabad Metropolitan Development Authority, Lake Protection Committee, "Preliminary notification of Full Tank Level boundaries and buffer zones of lakes/water bodies in Hyderabad Metropolitan Region (6th phase, outside ORR)," No. 613/HMDA/Dev/EE L&P/2015/Noti 6th Phase(ORR), 16 Jul. 2016. [Online]. Available: https://hmda.gov.in/wp-content/uploads/2020/07/Preliminary-Notification-of-Lakes-Outside-ORR-under-6th-Phase.pdf
[5] Hyderabad Metropolitan Development Authority, "HMDA Lakes" register. [Online]. Available: https://lakes.hmda.gov.in/ (accessed 6 Dec. 2026).
[6] A. Shukla, E. Rajasekaran, and R. Ramsankaran, "Assessing surface water resilience in India's largest tech city: Remote sensing insights into urbanization and climate change impacts," J. Indian Soc. Remote Sens., vol. 53, no. 12, pp. 4203–4222, 2025, doi: 10.1007/s12524-025-02245-5.
[7] Z. Zou, J. Dong, M. A. Menarguez, X. Xiao, Y. Qin, R. B. Doughty, K. V. Hooker, and K. D. Hambright, "Continued decrease of open surface water body area in Oklahoma during 1984–2015," Sci. Total Environ., vol. 595, pp. 451–460, 2017, doi: 10.1016/j.scitotenv.2017.03.259.
[8] S. K. McFeeters, "The use of the Normalized Difference Water Index (NDWI) in the delineation of open water features," Int. J. Remote Sens., vol. 17, no. 7, pp. 1425–1432, 1996, doi: 10.1080/01431169608948714.
[9] H. Xu, "Modification of normalised difference water index (NDWI) to enhance open water features in remotely sensed imagery," Int. J. Remote Sens., vol. 27, no. 14, pp. 3025–3033, 2006, doi: 10.1080/01431160600589179.
[10] G. L. Feyisa, H. Meilby, R. Fensholt, and S. R. Proud, "Automated Water Extraction Index: A new technique for surface water mapping using Landsat imagery," Remote Sens. Environ., vol. 140, pp. 23–35, 2014, doi: 10.1016/j.rse.2013.08.029.
[11] N. Otsu, "A threshold selection method from gray-level histograms," IEEE Trans. Syst., Man, Cybern., vol. 9, no. 1, pp. 62–66, 1979, doi: 10.1109/TSMC.1979.4310076.
[12] J.-F. Pekel, A. Cottam, N. Gorelick, and A. S. Belward, "High-resolution mapping of global surface water and its long-term changes," Nature, vol. 540, no. 7633, pp. 418–422, 2016, doi: 10.1038/nature20584.
[13] M. Drusch, U. Del Bello, S. Carlier, O. Colin, V. Fernandez, F. Gascon, B. Hoersch, C. Isola, P. Laberinti, P. Martimort, A. Meygret, F. Spoto, O. Sy, F. Marchese, and P. Bargellini, "Sentinel-2: ESA's optical high-resolution mission for GMES operational services," Remote Sens. Environ., vol. 120, pp. 25–36, 2012, doi: 10.1016/j.rse.2011.11.026.
[14] P. L. Guth and T. M. Geoffroy, "LiDAR point cloud and ICESat-2 evaluation of 1 second global digital elevation models: Copernicus wins," Trans. GIS, vol. 25, no. 5, pp. 2245–2261, 2021, doi: 10.1111/tgis.12825.
[15] Airbus Defence and Space, Copernicus DEM Product Handbook, GEO.2018-1988-2, Version 5.0, 29 Nov. 2022. [Online]. Available: https://dataspace.copernicus.eu/sites/default/files/media/files/2024-06/geo1988-copernicusdem-spe-002_producthandbook_i5.0.pdf
[16] C. M. Bhatt and G. S. Rao, "HAND (height above nearest drainage) tool and satellite-based geospatial analysis of Hyderabad (India) urban floods, September 2016," Arab. J. Geosci., vol. 11, no. 19, Art. no. 600, 2018, doi: 10.1007/s12517-018-3952-1.
[17] V. A. Rangari, C. M. Bhatt, and N. V. Umamahesh, "Rapid assessment of the October 2020 Hyderabad urban flood and risk analysis using geospatial data," Curr. Sci., vol. 120, no. 12, pp. 1840–1847, 2021, doi: 10.18520/cs/v120/i12/1840-1847.
[18] V. Yeshaswini, V. Gadiraju, P. Saxena, M. Pola, T. Ghosh, V. Anand, and B. Kumar, "Statistical assessment and spatial analysis of Hyderabad's lakes through Water Quality Indices," Environ. Earth Sci., vol. 85, no. 6, Art. no. 150, 2026, doi: 10.1007/s12665-026-12872-x.
[19] P. Wagh, J. M. Sojan, S. J. Babu, R. Valsala, S. Bhatia, and R. Srivastav, "Indicative lake water quality assessment using remote sensing images—Effect of COVID-19 lockdown," Water, vol. 13, no. 1, Art. no. 73, 2021, doi: 10.3390/w13010073.
[20] P. Vidyapogu and I. Jonnalagadda, "From contested commons to ornamental ecologies: Environmental casteism and the blocked dialectic of urban lakes in Hyderabad," Environ. Plan. E: Nature Space, 2025 (online first), doi: 10.1177/25148486251383808.
[21] M. Singh and R. Sinha, "Degradation status and water-quality assessment of the lakes in and around Hyderabad (India) using multi-temporal remote sensing data and GIS," presented at the AGU Fall Meeting, New Orleans, LA, USA, Dec. 2021, Abstract H45S-1408. [Online]. Available: https://ui.adsabs.harvard.edu/abs/2021AGUFM.H45S1408S
[22] R. Kulranjan and V. Srinivasan, "Cascading urban lakes: how spatial, temporal, and anthropogenic characteristics control lake behavior," Front. Water, vol. 8, Art. no. 1778071, 2026, doi: 10.3389/frwa.2026.1778071.
[23] S. Kuikel, S. Subedi, and T. P. P. Sharma, "Evaluating lakes boundary change: A case study from Ward Number 26 of Pokhara Metropolitan City," The Himalayan Review, vol. 45, no. 1, pp. 74–87, 2024, doi: 10.3126/hr.v45i1.68170.
[24] R. Petitpierre and P. Guhennec, "Effective annotation for the automatic vectorization of cadastral maps," Digit. Scholarsh. Humanit., vol. 38, no. 3, pp. 1227–1237, 2023, doi: 10.1093/llc/fqad006.
[25] K. Merry and P. Bettinger, "Smartphone GPS accuracy study in an urban environment," PLOS ONE, vol. 14, no. 7, Art. no. e0219890, 2019, doi: 10.1371/journal.pone.0219890.
