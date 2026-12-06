# References and related work (verified 6 Dec 2026)

How each reference was checked:
- **Crossref**: the DOI resolved on api.crossref.org, and title, authors, venue, volume, pages and year match the entry as written.
- **OpenAlex**: the author list or abstract came from api.openalex.org.
- **Read**: the primary document itself was opened and the cited passage read.

Nothing below is cited from memory alone. Items that could not be fully confirmed are marked *partially verified* or listed under section (c).

---

## (a) References (IEEE style)

**Base paper and method**

[1] A. Shukla, E. Rajasekaran, and R. Ramsankaran, "Assessing surface water resilience in India's largest tech city: Remote sensing insights into urbanization and climate change impacts," *J. Indian Soc. Remote Sens.*, vol. 53, no. 12, pp. 4203–4222, 2025, doi: 10.1007/s12524-025-02245-5.
- Verified: Crossref and Semantic Scholar. The local PDF (`~/Downloads/Base Paper.pdf`) was also read: Bengaluru, Google Earth Engine, 1992–2020, annual water-frequency analysis.
- Note: Crossref writes the third author as "RAAJ Ramsankaran".

[2] Z. Zou, J. Dong, M. A. Menarguez, X. Xiao, Y. Qin, R. B. Doughty, K. V. Hooker, and K. D. Hambright, "Continued decrease of open surface water body area in Oklahoma during 1984–2015," *Sci. Total Environ.*, vol. 595, pp. 451–460, 2017, doi: 10.1016/j.scitotenv.2017.03.259.
- Verified: Crossref for the title and venue, OpenAlex for all 8 authors.
- This is the Zou paper that [1] actually uses. The base-paper PDF credits Zou et al. (2017) for:
  - annual water frequency (observations as water ÷ total observations);
  - the F ≥ 0.25 effective-water threshold;
  - the three classes: maximum, year-long and seasonal extent.
- It is not the PNAS paper. Zou et al. also published "Divergent trends of open-surface water body area in the contiguous United States from 1984 to 2016," *PNAS* 115(15):3810–3815, 2018, doi: 10.1073/pnas.1719275115 (Crossref-verified). That paper is 2018 and is not in [1]'s reference list.
- The base paper's own reference list gives 7 authors and leaves out Hooker. The publisher record has 8.

[3] S. K. McFeeters, "The use of the Normalized Difference Water Index (NDWI) in the delineation of open water features," *Int. J. Remote Sens.*, vol. 17, no. 7, pp. 1425–1432, 1996, doi: 10.1080/01431169608948714.
- Verified: Crossref.

[4] H. Xu, "Modification of normalised difference water index (NDWI) to enhance open water features in remotely sensed imagery," *Int. J. Remote Sens.*, vol. 27, no. 14, pp. 3025–3033, 2006, doi: 10.1080/01431160600589179.
- Verified: Crossref.

[5] G. L. Feyisa, H. Meilby, R. Fensholt, and S. R. Proud, "Automated Water Extraction Index: A new technique for surface water mapping using Landsat imagery," *Remote Sens. Environ.*, vol. 140, pp. 23–35, 2014, doi: 10.1016/j.rse.2013.08.029.
- Verified: Crossref. It is also in [1]'s reference list.

[6] N. Otsu, "A threshold selection method from gray-level histograms," *IEEE Trans. Syst., Man, Cybern.*, vol. 9, no. 1, pp. 62–66, 1979, doi: 10.1109/TSMC.1979.4310076.
- Verified: Crossref.

[7] J.-F. Pekel, A. Cottam, N. Gorelick, and A. S. Belward, "High-resolution mapping of global surface water and its long-term changes," *Nature*, vol. 540, no. 7633, pp. 418–422, 2016, doi: 10.1038/nature20584.
- Verified: Crossref. It is also in [1]'s reference list.

[8] M. Drusch, U. Del Bello, S. Carlier, O. Colin, V. Fernandez, F. Gascon, B. Hoersch, C. Isola, P. Laberinti, P. Martimort, A. Meygret, F. Spoto, O. Sy, F. Marchese, and P. Bargellini, "Sentinel-2: ESA's optical high-resolution mission for GMES operational services," *Remote Sens. Environ.*, vol. 120, pp. 25–36, 2012, doi: 10.1016/j.rse.2011.11.026.
- Verified: Crossref.

[9] P. L. Guth and T. M. Geoffroy, "LiDAR point cloud and ICESat-2 evaluation of 1 second global digital elevation models: Copernicus wins," *Trans. GIS*, vol. 25, no. 5, pp. 2245–2261, 2021, doi: 10.1111/tgis.12825.
- Verified: Crossref, abstract read. It finds the Copernicus DEM outperforms ALOS, ASTER, NASADEM and SRTM against LiDAR.
- This is the peer-reviewed source for GLO-30. Use the handbook [10] only for product specifications.

[10] Airbus Defence and Space, *Copernicus DEM Product Handbook*, GEO.2018-1988-2, Version 5.0, 29 Nov. 2022. [Online]. Available: https://dataspace.copernicus.eu/sites/default/files/media/files/2024-06/geo1988-copernicusdem-spe-002_producthandbook_i5.0.pdf
- Verified: the PDF was downloaded and its cover and page 2 read (Campaign ID GEO.2018-1988-2, Version 5.0, 29 Nov 2022, © Airbus Defence and Space GmbH).

**Hyderabad: floods, lakes and drainage**

[11] C. M. Bhatt and G. S. Rao, "HAND (height above nearest drainage) tool and satellite-based geospatial analysis of Hyderabad (India) urban floods, September 2016," *Arab. J. Geosci.*, vol. 11, no. 19, Art. no. 600, 2018, doi: 10.1007/s12517-018-3952-1.
- Verified: Crossref. The journal is *Arabian Journal of Geosciences* (Springer).

[12] V. A. Rangari, C. M. Bhatt, and N. V. Umamahesh, "Rapid assessment of the October 2020 Hyderabad urban flood and risk analysis using geospatial data," *Curr. Sci.*, vol. 120, no. 12, pp. 1840–1847, 2021, doi: 10.18520/cs/v120/i12/1840-1847.
- Verified: Crossref.

[13] M. Singh and R. Sinha, "Degradation status and water-quality assessment of the lakes in and around Hyderabad (India) using multi-temporal remote sensing data and GIS," presented at the AGU Fall Meeting, New Orleans, LA, USA, Dec. 2021, Abstract H45S-1408. [Online]. Available: https://ui.adsabs.harvard.edu/abs/2021AGUFM.H45S1408S
- *Partially verified*. The ADS bibcode 2021AGUFM.H45S1408S confirms the title, venue, year and abstract ID.
- The abstract text, seen in search-result extracts, describes:
  - 2,815 lakes;
  - FTL boundaries used as a baseline (the abstract does not say "notified");
  - a Sentinel-2 time series;
  - a physical-degradation index and a water-quality index.
- The author names could not be confirmed, because the ADS page did not load for the fetcher. The surname initial "S" in the bibcode is consistent with Singh. The authors are as supplied in the brief.
- No later journal version was found (searched Crossref, OpenAlex and the web, Dec 2026).
- It is a conference abstract, not peer-reviewed in the journal sense. Cite it as such.

[14] V. Yeshaswini, V. Gadiraju, P. Saxena, M. Pola, T. Ghosh, V. Anand, and B. Kumar, "Statistical assessment and spatial analysis of Hyderabad's lakes through Water Quality Indices," *Environ. Earth Sci.*, vol. 85, no. 6, Art. no. 150, 2026, doi: 10.1007/s12665-026-12872-x.
- Verified: Crossref and abstract.
- Scope: water quality of 9 Hyderabad lakes, 2018–2022. It does not measure lake area.
- Written as in Crossref (given name "Veeramachaneni", family name "Yeshaswini"). Check the printed byline before formatting.
- A correction was published: doi 10.1007/s12665-026-13065-2.

[15] P. Wagh, J. M. Sojan, S. J. Babu, R. Valsala, S. Bhatia, and R. Srivastav, "Indicative lake water quality assessment using remote sensing images—Effect of COVID-19 lockdown," *Water*, vol. 13, no. 1, Art. no. 73, 2021, doi: 10.3390/w13010073.
- Verified: Crossref.
- Scope: Hussain Sagar, Sentinel-2 water-quality proxies.
- Crossref dates it 31 Dec 2020 online. The journal issue is 2021.

[16] P. Vidyapogu and I. Jonnalagadda, "From contested commons to ornamental ecologies: Environmental casteism and the blocked dialectic of urban lakes in Hyderabad," *Environ. Plan. E: Nature Space*, 2025 (online first), doi: 10.1177/25148486251383808.
- Verified: Crossref and abstract.
- Scope: social science, on the governance of Hyderabad lake commons. It is not remote sensing.
- Volume and pages are not yet assigned in Crossref.

**Satellite extent against legal or cadastral lake boundaries**

[17] S. Kuikel, S. Subedi, and T. P. P. Sharma, "Evaluating lakes boundary change: A case study from Ward Number 26 of Pokhara Metropolitan City," *The Himalayan Review*, vol. 45, no. 1, pp. 74–87, 2024, doi: 10.3126/hr.v45i1.68170.
- Verified: Crossref and OpenAlex (abstract read).
- It finds that Sentinel-2/NDWI lake boundaries were smaller than those on cadastral maps and ground surveys. It concludes that remote sensing alone is insufficient for small-lake boundary change.
- This is the closest peer-reviewed analogue found, and it is from Nepal, not India.

[18] R. Kulranjan and V. Srinivasan, "Cascading urban lakes: how spatial, temporal, and anthropogenic characteristics control lake behavior," *Front. Water*, vol. 8, Art. no. 1778071, 2026, doi: 10.3389/frwa.2026.1778071.
- Verified: Crossref and the publisher page.
- It covers 44 lakes of Bengaluru's Hebbal–Nagavara valley cascade.
- It mentions full-tank levels only in a sensitivity analysis, and does not treat legal extents.
- The article number is taken from the DOI suffix.

**Digitising and georeferencing scanned maps**

[19] R. Petitpierre and P. Guhennec, "Effective annotation for the automatic vectorization of cadastral maps," *Digit. Scholarsh. Humanit.*, vol. 38, no. 3, pp. 1227–1237, 2023, doi: 10.1093/llc/fqad006.
- Verified: Crossref and abstract (neural-network vectorization of historical cadastres).

**Positioning accuracy**

[20] K. Merry and P. Bettinger, "Smartphone GPS accuracy study in an urban environment," *PLOS ONE*, vol. 14, no. 7, Art. no. e0219890, 2019, doi: 10.1371/journal.pone.0219890.
- Verified: Crossref.

**Legal and official sources**

[21] Government of Andhra Pradesh, Municipal Administration & Urban Development (M) Dept., "Andhra Pradesh Building Rules, 2012," G.O.Ms.No.168, 7 Apr. 2012.
- *Partially verified*. The G.O. text was not opened.
- Its existence, number, date and department are confirmed by HMDA's notification [22], which reproduces the lake rule "as per Building Rules issued vide G.O. 168 MA&UD (M) Dept., dt.07.04.2012 and G.O.Ms.No.7, dated 05.01.2016."
- It is an Andhra Pradesh order because it predates Telangana. It continues to apply in the HMDA area.

[22] Hyderabad Metropolitan Development Authority, Lake Protection Committee, "Preliminary notification of Full Tank Level boundaries and buffer zones of lakes/water bodies in Hyderabad Metropolitan Region (6th phase, outside ORR)," No. 613/HMDA/Dev/EE L&P/2015/Noti 6th Phase(ORR), 16 Jul. 2016. [Online]. Available: https://hmda.gov.in/wp-content/uploads/2020/07/Preliminary-Notification-of-Lakes-Outside-ORR-under-6th-Phase.pdf
- Verified: the PDF was opened and its text read. Clause (ii) states:
  - 30 m from the FTL boundary for lakes, tanks and kuntas of 10 ha and above;
  - 9 m for those of less than 10 ha or shikam lands.
- **Cite this, together with [21], for the 30 m / 9 m buffer rule.**

[23] Hyderabad Metropolitan Development Authority, "HMDA Lakes" register. [Online]. Available: https://lakes.hmda.gov.in/ (accessed 6 Dec. 2026).
- Verified: the portal is reachable (HTTP 200) and lists, per lake: preliminary and final notification dates, FTL map and cadastral map.
- The counts of 2,980 rows and 1,352 with a final notification come from the project's own scrape, `paper/register_counts.json`, fetched 2026-12-06 15:15 UTC. They were not re-counted by hand here.

**News (label as news in the paper)**

[24] A. C. Williams, "Hyderabad lakes shrink by 61% from 1979 to 2024: NRSC," *NewsMeter*, 12 Aug. 2024. [Online]. Available: https://newsmeter.in/top-stories/hyderabad-lakes-shrink-by-61-percent-from-1979-to-2024-nrsc-734065
- Verified: the page was read. It attributes the figure to a presentation by the NRSC director, Prakash Chauhan: "between 1979 and 2024, the extent of lakes in Hyderabad has reduced by 61 per cent."

[25] N. Bommala, "Hyderabad's shrinking lakes trigger HYDRAA action plan," *Deccan Chronicle*, 18 Mar. 2026. [Online]. Available: https://www.deccanchronicle.com/southern-states/telangana/hyderabads-shrinking-lakes-trigger-hydraa-action-plan-1944775
- Verified: the page was read. It gives the same NRSC figure, "61 per cent between 1979 and 2024."

**Fact check: the ~61% decline.** Both sources that could be opened give **1979–2024**, not 1979–2023. Both are news reports of an NRSC presentation. No primary NRSC report or paper was found.

Suggested wording: "News reports of an NRSC presentation put the loss of lake area in Hyderabad at about 61 % between 1979 and 2024 [24], [25]."

---

## (b) Related work (draft, 337 words)

Satellite mapping of open water rests on simple spectral indices. NDWI [3] contrasts green and near-infrared reflectance. MNDWI [4] replaces near-infrared with shortwave infrared to suppress built-up noise. AWEI [5] was designed for scenes with shadow and dark urban surfaces. A water/non-water threshold is commonly set per scene by Otsu's method [6]. At global scale, Pekel et al. [7] classified three decades of Landsat into permanent and seasonal water. Zou et al. [2] defined annual water frequency, the share of clear observations in which a pixel is water, and derived maximum, year-long and seasonal extents from it. Our base paper, Shukla et al. [1], applied this frequency framework to Bengaluru for 1992–2020 on Google Earth Engine and linked the decline of surface water bodies to rainfall and urbanisation. Sentinel-2 [8] gives free 10–20 m imagery every few days, and Copernicus GLO-30 [9], [10] is among the most accurate free DEMs.

For Hyderabad, satellite and elevation data have been used to analyse the 2016 and 2020 urban floods [11], [12]. Lake studies have focused on water quality [14], [15] and on the governance of lake commons [16]. News reports of an NRSC presentation put the loss of the city's lake area at about 61 % between 1979 and 2024 [24], [25]. The closest prior work is a conference abstract [13] that took FTL boundaries as a fixed baseline. It used them to score the degradation of about 2,800 lakes with Sentinel-2. In Bengaluru, Kulranjan and Srinivasan [18] modelled a 44-lake cascade from satellite-observed surface areas.

Outside India, Kuikel et al. [17] compared Sentinel-2 lake outlines with cadastral maps and ground surveys in Pokhara. They found the satellite outlines smaller. A limited search (Crossref, OpenAlex and web search, December 2026) found no study that measures how closely satellite-observed water extent reproduces notified FTL lines in Hyderabad. The register's lake-wise FTL and cadastral sheets [23], read with the statutory buffer rules [21], [22], make such a measurement possible. Digitising those sheets draws on work on vectorising scanned cadastral maps [19].

Word count: 337 (`wc -w` on the three paragraphs above). Reference [20] (smartphone GPS accuracy) belongs in the Methods section, where the abstention rule is described. It is not cited here.

---

## (c) UNVERIFIED, partially verified, and searched-but-not-found

**Partially verified (usable, with care)**
- [13] Singh & Sinha, AGU 2021. Title, venue, abstract ID and content are confirmed. The author names are not, because the ADS page was not readable by the fetcher. Open https://ui.adsabs.harvard.edu/abs/2021AGUFM.H45S1408S in a browser and confirm the byline.
- [21] G.O.Ms.No.168 (2012). Confirmed only through HMDA's notification [22], which quotes it. The G.O. text itself was not opened.
- [14] The first-author name order is ambiguous in Crossref (see the note under [14]).

**UNVERIFIED (do not cite as written)**
- The NCAER / Hans India op-ed "Hyderabad's dying lakes: A wake-up call for urban reform" (https://ncaer.org/?p=28022). It is said to give 1979–**2023** and 40.35 → ~16 km². The page returned HTTP 403, so these figures come only from search-engine snippets. They disagree on the end year with the two sources actually read, [24] and [25].
- Any primary NRSC publication for the 61 % figure. None was found.
- Rajawat et al., "Spatio-temporal analysis of LULC changes around Himayat Sagar Lake, Hyderabad (2021–2025)," *Int. J. Drug Delivery Technology* 16(65s), 2026, doi 10.25258/ijddt.16.65s.63. The DOI exists in OpenAlex, but the venue (a pharmacy journal publishing land-use/land-cover work) is a red flag. Not recommended.
- "Impact of urban growth on water bodies: the case of Hyderabad" (Ramachandraiah & Prasad, a CESS working paper per ResearchGate). Grey literature, and its details were not checked.
- IISc Energy & Wetlands Research Group ENVIS technical reports (ETR 122, ETR 134) and the 2015 Karnataka CAG audit, chapter 4. These compare revenue-record lake extents with satellite-observed extents in Bengaluru. They are grey literature, not opened in full, and not peer-reviewed.

**Item 16: peer-reviewed study comparing satellite water extent with legal/cadastral lake boundaries in India.** None found.
- Searches run:
  - Crossref and OpenAlex keyword queries on Hyderabad lakes with urbanization, encroachment, GIS and shrinkage;
  - an OpenAlex title search for "hyderabad" + "lake" from 2020 onward (25 hits, almost all water-quality or biology papers);
  - web searches for "satellite derived water extent compared with full tank level FTL boundary lakes India" and "remote sensing lake encroachment cadastral boundary revenue map comparison India Bengaluru Chennai".
- Closest results:
  - [13], which uses FTLs as a baseline but does not test agreement with them (conference abstract);
  - [17], a satellite versus cadastral comparison, but in Nepal;
  - IISc ENVIS reports and the Karnataka CAG audit (grey literature, Bengaluru);
  - Central Water Commission reservoir sedimentation reports, which relate water-spread area to reservoir level (a different question).
- **Peer-reviewed 2020–2026 papers quantifying Hyderabad lake-area loss: none found.** The peer-reviewed Hyderabad lake papers found are on water quality [14], [15], floods [11], [12] and governance [16]. Say this plainly in the paper rather than overstating [14]–[16].
