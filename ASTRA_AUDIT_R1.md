S . E2 . [INFRA]

# ASTRA_R1 independent P2 referee report on the Chinese photographic plates

**28 December 2026 UTC | SkyDex misdated-historical-images | run_05/bundle_p2 | unpublished**

**Decision. Withhold P2 certification and return for correction.** The archive mixes clocks and exposure conventions. The evidence for that conclusion is strong enough to change how a third party would time a plate. The proposed replacement table can itself give a wrong instant to a user who follows its instructions. I found contradictions in real rows, missing public records, corrupt plate identifiers, a historical site error and overstatements of the asteroid counts. None requires abandoning the discovery.

## What earns the grade

I applied `DISCOVERY_CLASSIFICATION_SCALE.md` v1.0 to the following specific claim. A consumer of the two NADC releases must resolve the clock and the exposure event separately before predicting positions or folding time series. In particular, treating the BJ Schmidt and astrograph series uniformly as UT and adding half an exposure to the late Purple Mountain asteroid series gives demonstrably wrong epochs. This is the claim I find internally verified. I would reject a claim of 10,737 individually established replacement start times.

The scale's Stripe 82 / MPC 705 example is the relevant S anchor. There a systematic coordinate convention changes which orbits can be built from a shared reference. Here a systematic time convention changes where a moving body should be found in released images and how a second public product can be combined across observatories. The effect survives counting distinct bodies, excluding the entire fitted June night and testing the published photometry. Even the official worked example uses six midpoints and two local clock readings. These consequences establish the change in shared practice required for S. The number of rows alone would justify no such promotion. A reusable candidate list or correction method without that demonstrated downstream consequence would earn the proposed A fallback.

E2 rests on independent epochs, competing clocks, camera geometry, actual along-track light, moving-object controls, the photometric test and a reproducible frozen calculation. It is conditional on the scope above. The causal history of data entry, precise passbands and many individual assignments remain hypotheses. This review uses the same primary observations. I found no external replication of the correction, acceptance by the archive or deployed repair. E3 is unavailable and S is the infrastructure ceiling in class. An independently timed representative series contradicting the inferred switch, or a demonstration that the products already encode and consistently consume these time conventions, would require reassessment. Keep `published = false` and `certified = false`.

## Custody and cold replay

I applied the scientific and pre-release checks in `PLAYBOOK_PRE_RELEASE_FORENSICS.md`. I read the five root Markdown documents, verdict, entry point, scientific and verification modules, acquisition and export code, frozen protocols, amendments, lists, hashes and receipts. I ran the verifier only on private copies. All working data and independent analysis were in `D:/tmp_astra_cn_plates_r1/`. I did not edit or reseal the target. Paths below are relative to `bundle_p2/`.

| External check | Result |
|---|---|
| `SHA256SUMS.txt` SHA-256 | `40fc040e0428ba5ce0f02faa35b6067bae8afd6b959eceae28d8ab3acced7868` |
| `verify_offline.py` SHA-256 | `87be1b0c87596eb5a6e043aedebe3ef5dc2defd40862cc5303d6884b2b4734ff` |
| Independent whole-tree comparison | 371 payloads plus the manifest, 372 regular files in 17 subdirectories, 67,836,518 bytes, 64.693945 MiB. All names and hashes match. No extras, missing paths, case collisions, reparse points, multiply linked files, bytecode or cache directories. |
| Text and JSON | 208 NPZ files and 164 UTF-8 files, including 28 CSVs, 7 SVGs and 5 JSONs. Zero U+2013 or U+2014 in text. All JSON parses under RFC 8259 with duplicate keys and nonfinite constants rejected. |

For each run I used a fresh verified copy, private temp directories and a new unnamed outer Win32 Job Object. I set `OPENBLAS_NUM_THREADS=1` and used 64-bit Python 3.12.0, NumPy 2.3.5 and SciPy 1.18.0. The command in each copy was

```text
python -I -B verify_offline.py --pin 40fc040e0428ba5ce0f02faa35b6067bae8afd6b959eceae28d8ab3acced7868
```

I created the root suspended with `CreateProcess` flags `0x08000004`, assigned it to the outer job before `ResumeThread`, and polled basic job accounting at 25 ms intervals. Only after `ActiveProcesses == 0` did I query `PeakJobMemoryUsed` in extended limit information. The second launch followed the first drain and inventory check. Cold means new processes and fresh directories. I did not flush the Windows filesystem cache.

| Run | Elapsed s | Total / active at read | Peak bytes | MiB | Exit | stderr bytes | Checks |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 508.531 | 3 / 0 | 355,737,600 | 339.258 | 0 | 0 | 150/150 |
| 2 | 523.593 | 3 / 0 | 349,331,456 | 333.148 | 0 | 0 | 150/150 |

Both pass the 400.0 MiB ceiling. Each produced 14,935 stdout bytes. The two logs contain elapsed times. The rebuilt products matched exactly on both runs, including all ten CSVs and `numbers.json` in `outputs/`, seven SVGs, `VERDICT.json` and the five root Markdown documents. The verifier compares tables and figures as bytes and generated documents as UTF-8 with newline translation disabled. I rehashed the copies after use and the source. These runs establish determinism from the frozen inputs. Acquisition, OCR or human transcription and extraction from all original scans are outside that replay.

## Upstream chain of evidence

### The two public inventories disagree with the claimed census

I compared the live [image release](https://doi.org/10.12149/100742), [FITS index](https://casdc.china-vo.org/archive/China-Astronomical-Plates/fits/), [star-list index](https://casdc.china-vo.org/archive/China-Astronomical-Plates/out/), [photometric release](https://doi.org/10.12149/103032) and [photometric file index](https://casdc.china-vo.org/archive/CAP-PhotometricCatalogs/table/). Each of the first two file indexes contains the same 15,696 plate keys. The [SHAO announcement](https://shao.cas.cn/2020Ver/xwdt/kyjz/202403/t20240328_7059274.html) and Protocol 1 also give 15,696. All 15,692 keys in `data/plates.csv` exist online. Four public keys are absent from both that input and `outputs/plates_checked.csv`.

| Missing key | FITS date | START_O | EXP_O |
|---|---|---|---|
| `BJ8203SD1404001` | 1982-01-01 | 18:15:00 | 15m |
| `YN8105Y2001` | 1981-05-01 | -999 | -999 |
| `YN8105Y5001` | 1981-05-07 | -999 | -999 |
| `YN8105Y6001` | 1981-05-07 | -999 | -999 |

All four also have B photometry. SD1404 has a usable header and [star list](https://nadc.china-vo.org/data/data/legacyplate-image/file?path=scan&ext=out&id=BJ8203SD1404001). My independent fit kept 2,736 stars, but minimum loss was about 49.45, above the quality limit of 9. Do not silently add one to the correction count. Reconcile all four and document selection or exclusion.

The photometric index agrees with all 15,680 frozen filename and band pairs, ignoring the volume listing. Exact joins yield 15,675 common keys, 17 image-table keys without a photometric match and five photometric keys absent from the image table. The fifth is `BJ8703SD2899001`, absent from both live image indexes. Its attempted FITS retrieval returned a warning page. The 10,722 intersection below is real for the frozen selection. Its completeness is unresolved.

### Header and extraction checks

I retrieved 45 usable primary header samples across all five prefixes including the four omissions. All 45 have `TIMESYS = -999` and `MULTIEXP = -999`. The 41 common samples carry the beginning-of-first-observation comment and agree in date and recorded time with the frozen rows. A missing clock tag does not assert UT. These are sample checks of header bytes, insufficient to establish a universal FITS property or that only one exposure was made.

Six of those 41 common `CD_PLA` values disagree with the frozen plate identifiers. The [SN2339 FITS header](https://nadc.china-vo.org/data/data/legacyplate-image/file?path=scan&ext=fits&id=ZT7909SN2339001) gives `SN2339` and object `(1755),(859),(655)`. The extract gives plate `(1755)` and object `(655)`. SN2893 and SN3096 become `(1564)` and `(245)`. SN2771, SN2772 and T2231 become `1`. This affects the worked example, shutter table and Fig. 7. In total, 616 telescope 09 rows have a parenthesized number at the start of the identifier. That count identifies rows to check. It cannot measure the error rate. The FITS header for `BJ8104DA2923001` itself says DA2993, a different failure upstream of the frozen row.

`provenance_code/1_star_lists/ch_load.py` and `export.py` use heuristic repairs of excess commas and field substitutions. For SD2024, `10.0,100.0m` and `GG13,UG2` become `10.0+100.0m` and `two filters`. Other filters stored as `none` become blanks. Preserve original query rows, header cards and a normalization log. Reconcile malformed records against FITS before inferring an archive fault or counting object-name matches. The evidence does not establish which stage lost the four rows.

### Star lists, envelopes and Gaia

Of 15,606 squeeze and 15,608 year rows, all 15,603 common star-list hashes agree. I downloaded full `.out` bytes for these 14 shared examples and matched SHA-256 to both tables in every case.

```text
BJ7904DA1885001 BJ7904DA2093001 BJ8003SD900001 BJ8203SD1454001
BJ8203SD1460001 BJ8303SD1728001 BJ8504DA4138001 BJ8603SD2776001
ZT5511T837001 ZT5610N600001 ZT5610N604001 ZT6409SN13002
ZT6509SN187001 ZT7909SN2339001
```

I independently refit the sampled lists from their text rows, using the documented stride, quality cuts and seed-1 cap of 6,000. I propagated catalogue positions with the cos(dec) convention for RA proper motion from 2015.5 to the filename year plus 0.5. I iterated the tangent centre, fitted pixel coordinates against tangent-plane coordinates with magnitude and colour terms, clipped by magnitude bin and obtained shear from the determinant-normalized Jacobian metric. All 14 retained star counts match. The largest component difference was under 0.0036 of the quoted fit error.

All 36 sampled envelope JPEG hashes matched `data/envelopes.csv`, including the 22 plates in the anomalous runs. Visual spot readings included SD1454, 24/25 February 1982, 20:38 to 20:43, and SD1728, 21/22 January 1983, 00:23 to 00:38 with GG13. Hash agreement authenticates the image used. It cannot certify every handwritten reading or blinding.

For the eight IDs in `receipts/gaia_colour_columns.csv` I checked the [SD1460 list](https://nadc.china-vo.org/data/data/legacyplate-image/file?path=scan&ext=out&id=BJ8203SD1460001) against live [Gaia DR3 via VizieR I/355](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/355/gaiadr3). Median absolute differences in mag for archive `phot_r_mean_mag` against BP and `phot_b_mean_mag` against RP were 0.0208 and 0.0103. Reading the labels literally gives 0.8207 and 0.7902. For source 627089728005017088 the listed 13.2176 and 12.4075 compare with BP 13.196536 and RP 12.398387. The inversion is convincing in this sample. The astrometric input uses the Gaia DR2 reference epoch 2015.5. DR3 is a cross-check, with real inter-release differences. For 627840621431774080 the G values are 12.5335 and 12.752817. Do not describe every column as an exact DR3 copy.

## Reconstructing the clocks

I wrote separate numerical routines using the frozen data, without importing or calling `code/` or `provenance_code/`. I compared results to output tables after calculating them. Where a test uses a supplied orbit interpolation, an extracted strip, a chosen time or a fitted summary, the independent result starts at that level. I did not repeat the scan reductions of the entire archive.

### Differential refraction

For hour angle H, latitude p and field declination d, I formed `C = sin(p)sin(d) + cos(p)cos(d)cos(H)` and the complex projected vertical `u = [sin(p)cos(d) - cos(p)sin(d)cos(H) - i cos(p)sin(H)]/C`. I compared `e1 + i e2` with `1.4e-4 a u^2 [1 - 0.00115(2 + 3|u|^2)]`, using the site pressure factor a. I scanned a quarter-degree sidereal grid above 8 degrees elevation. The loss is squared complex residual divided by variance plus the logarithm of the variance ratio. The variance includes the 1.3e-5 floor, 1.4 times the fit error and 4 percent of the predicted shear in quadrature.

I recover 13,898 measured and 10,254 usable plates after the 60-star, minimum loss at most 9 and allowed width under 180 degrees cuts. For a clock to pass, excess loss must be below 9. Rejection starts at 25. I converted the recorded date and candidate hour to local sidereal time, adding half the exposure for starts. On qualified rows with a comparable UT value my loss agrees to the printed precision. Only the initial shear-to-sidereal-time fit is blind to the calendar day and recorded hour. It still uses site and a filename-year propagation. The clock test also needs date and exposure assumptions.

| Group | Usable | Only BT family | Only UT | Expected clock accepted / deciding |
|---|---:|---:|---:|---:|
| BJ 03, 60/90 cm | 1,730 | 1,497 | 1 | 1,497 / 1,559 |
| BJ 04, 40 cm | 1,710 | 1,587 | 25 | 1,587 / 1,660 |
| ZT, Purple Mountain | 4,898 | 40 | 4,088 | 4,114 / 4,486 |

The two BJ rows exclude two unclassified instruments. The exclusive pair comparison allows a 12-hour alternative for eligible BT hours. Plain BT alone gives 7 versus 4,113 at ZT. Forcing all exposures to be starts still gives 36 versus 3,671 there. This mutual control is compelling. ZT's deciding fraction is only 91.7 percent, below 95 percent. The 272 cases contradicting a telescope clock should stay unresolved. Of 71 summer 1986 to 1991 BJ rows called shown with BT in my check, three also fit a one-hour daylight alternative and five fail to reject it. Uniqueness is relative to the modeled alternatives.

I recover Shanghai V favoring UT, S and the 1.56 m favoring sidereal time and G favoring BT in their specified intervals. Protocol 2 D4 describes a development exclusion. Applying it changes the four published exclusive fractions from 210/214, 35/35, 56/60 and 148/148 to 163/165, 27/27, 40/44 and 118/118. All still pass. Report the held-out counts. For 130 usable Shanghai sidereal labels I find 93 unique agreements, 28 agreements admitting alternatives and nine disagreements. Do not generalize a site-wide clock across Shanghai, Qingdao or Yunnan.

I re-estimated the robust mean displacement of the inferred centre from the recorded time in units of half an exposure. Zero predicts a midpoint and one predicts a start.

| Series | Plates | Fraction and formal error |
|---|---:|---:|
| SN | 2,101 | 0.190 +/- 0.011 |
| T from 2 April 1957 | 578 | -0.040 +/- 0.049 |
| T through 6 January 1957 | 192 | 1.612 +/- 0.157 |
| Clusters I to IV | 203 | 0.828 +/- 0.066 |
| N early | 168 | 0.918 +/- 0.20081 |
| N late | 237 | 0.755 +/- 0.20238 |

Both N errors exceed 0.20 before rounding. Late N refraction alone would be a poor argument for the change. With published midpoint support versus the rest, the ZT 09 offsets in minutes are +2.93 versus +3.61, 10 gives +10.07 versus +5.56 and 11 gives -0.97 versus -0.05. Selection on fit quality, shared fields, scanner distortions, meteorology and correlated nights limit the interpretation of formal errors. The strong eight-hour test does not calibrate minute accuracy for each plate.

### Live moving-object check and the historical observatory

I retrieved OBS80 records from the [Minor Planet Center](https://data.minorplanetcenter.net/api/get-obs). I matched 37 frozen lines exactly across the sampled objects, one each for 3048 and 4048, 21 for 1P, 11 for C/1973 E1 and three for 62P. I queried [JPL Horizons](https://ssd.jpl.nasa.gov/api/horizons.api) independently with observer tables, topocentric geodetic coordinates, JD decoded from the MPC fractional day, quantities 1 and 3, extra precision, degrees and rates divided by 60. All four fields agree at the stored precision for these examples when using the bundle's coordinates.

| Object | MPC date UT | Astrometric RA, Dec in degrees | East, north in arcsec/min |
|---|---|---|---|
| 2 Pallas | 1950-05-16.56449 | 228.99740, 25.69373 | -0.4750, +0.1974 |
| 3048 | 1964-10-08.71806 | 19.27282, 9.12692 | -0.5916, -0.2683 |
| 4048 | 1964-10-08.65139 | 13.56757, 8.37948 | -0.6279, -0.1091 |
| C/1973 E1 | 1973-11-13.88001 | 184.11867, -12.53949 | +2.1999, -0.9544 |
| 1P | 1985-09-18.81696 | 93.98075, 19.65709 | +0.0284, +0.0586 |
| 62P | 1965-01-06.68004 | 101.90020, 27.06453 | -0.0802, +0.8756 |

**The 62P topocentre is wrong.** Counting station codes on the 15,811 candidate associations gives 15,771 at 330, 37 at 334 and three at 324. None is at 327. The [MPC observatory list](https://minorplanetcenter.net/iau/lists/ObsCodes.html) distinguishes 324 Peking, Shaho from 327 Xinglong. `provenance_code/2_published_positions/horizons_comets.py` puts 324 at 117.577 E, 40.396 N, 0.2 km. Horizons with `CENTER='324'` identifies Shaho at 116.3277 E, 40.1009917 N, 0.0396901 km. For DA33, DA35 and DA39 on 6, 7 and 11 January 1965, projecting observed minus computed onto velocity changes +4.55, -2.78 and +3.18 min to +4.45, -2.93 and +2.96 min. Maximum change is 0.222 min. The 62P positions still support a BT start followed by a half-hour interval to the measured epoch.

The [NAOC station history](https://www.bao.ac.cn/ncb/kp/202203/t20220331_6417253.html) dates Xinglong site selection to 1965 and operation to 1968. BJ identifies an institutional collection. I count 216 dated BJ entries before 1968, 44 with usable times, including DA30 and DA31 in the guide. Resolve actual observing sites by instrument and epoch where possible, recompute affected geometry, pressure and sidereal corrections and mark unknown locations. Do not reassign the entire BJ series to Shaho either.

As a sensitivity test, putting the guide's DA30 and DA31 at Shaho changes the BT excess losses from 2.2 and 0.4 to 4.4 and 0.6 at the original 0.91 pressure factor, or 1.4 and 0.4 at 1.00. All favor BT over UT. For DA39 the corresponding sequence is 16.1, 32.7 and 12.4. This crosses the rejection boundary in one scenario. The two pressure factors bound a sensitivity test. I have no measurement of the historical weather.

### Published instants, transitions and overlap

I projected tangent-plane residuals onto the velocity as `(O-C) dot v / |v|^2`. With speed above 0.25 arcsec/min and separation under 30 arcsec the 40 orbit checks give -0.110 +/- 0.764 min. For the pre-1953 sample, 50 of 60 give -1.543 +/- 0.860 min, with eight distance and two speed failures. The estimates use the median and a MAD-based formal error. Historical positions may enter the orbit solution. Multiple rows can represent one observation, and even a perfect along-track result tests a measured epoch. Establishing shutter opening requires additional evidence.

I compared the MPC fractional day to `START_O` and to `START_O + E/2` within 0.6 min for E at least 10 min. I rejected lines compatible with both roles on different candidate plates. Each count below is of distinct plates within that test. The two residual columns are in minutes.

| Telescope | At START_O | At START_O + E/2 | Residual at first | Residual at second |
|---|---:|---:|---:|---:|
| 09 | 487 | 18 | +0.251 +/- 0.193 | +0.264 +/- 0.569 |
| 10 | 207 | 162 | -1.788 +/- 0.400 | -2.196 +/- 0.685 |
| 11 | 1,054 | 358 | -1.227 +/- 0.177 | -1.802 +/- 0.565 |

* **10.** On 31 October 1956 N600 is the last direct start and N604 the first direct midpoint. N1091 at +10 min shares the line with N1092 at zero and is excluded correctly. The transition is bracketed. N601 to N603 are assigned by series. N603 on (786) at 13:23:13 plus 20 min ends 13:43:13. N604 on (786) at 13:44:43 minus 5.5 min begins 13:39:13. Those reconstructed exposures overlap by four minutes on the 60 cm refractor. Resolve the sequence with logs or mark it uncertain. This is a physical conflict under the ordinary single-camera interpretation.
* **11.** I find 357 half-later matches through T1126 on 6 January 1957 and the midpoint regime starting with T1132 on 2 April. The 358th half-later match is T1293 on 13 November, explicitly ambiguous. Counting 358 established starts and describing T1293 as an additional open case counts it twice in prose. The cluster sequences require separate treatment.
* **09.** The direct midpoint sample starts on 8 October 1964 and ends on 8 November 1985. Extension to 1988 relies on the series. Eight plates with both ends support a midpoint and eight solitary half-later cases are open. The 18 half-later matches are not 18 secure starts. Shifting the candidate time by -31, -17, +23 or +41 minutes gives at most 75, 9 and 27 midpoint matches for 09, 10 and 11, respectively. These controls are conditional on the supplied association windows.
* **Qingdao.** The 1985 Halley matches support three starts through 24 September and eight midpoints from 25 September. `published.comets()` attaches a plate interpretation to all its candidate lines. I find 11 direct fast midpoint matches versus 13 associated positions in that calculation. The C/1973 E1 lines of 13 and 19 November have offsets of -10.002 and -24.502 min on `73f-004` and `73f-008`. Both fail direct matching. Restrict validation to the qualifying links. The median remains +0.133 min.

For the 09 double tube, if openings coincide, recorded midpoints should differ by half the exposure difference. With the bundle's floating-day arithmetic I reproduce 940 pairs fitting that prediction, three simultaneous recorded starts and 56 neither. For 658 consecutive different-field pairs, 369 would overlap under the start interpretation versus 16 under the midpoint interpretation. Repeating strict inequalities with time in exact seconds gives 938, 3, 52 and 361 versus 16. The difference comes from roundoff at 40-minute and one-minute boundaries. Standardize the comparisons. The geometric conclusion is robust.

After removing lines already explained at the centre or either end, the second-exposure relation is `E/2 + 25` min for E at most 45 min and `E/2 - 5` for longer plates. This gives +40 and +25 min for a 30/60 pair. I count 7,629 associations, 4,243 distinct MPC lines and 1,554 plates versus one under the corresponding start formula. The 4,126 usable unique residuals centre on -0.461 +/- 0.069 min. The paired schedule is a persuasive retrospective interpretation. It does not show a second exposure on every long plate. The reduction of 1,320 second-only cases to series plus agreement after the pixel miss is warranted.

I also recover 8.73 and 17.97 arcsec for the median and 90th percentile of half-exposure motion in 13,724 qualifying associations. Those are association-weighted. Giving each of 7,572 distinct MPC lines one median motion gives 10.53 and 14.99 arcsec. The comparison with subarcsecond to arcsecond astrometry remains consequential. Label the weighting and round the upper decile to about 18 arcsec.

## Direct tests on the images and released light curves

### Shutter timing from pixels

I independently processed all 55 strips from 12 scans in `data/strips.npz`. The zero points recomputed from MPC times agree within 3.4e-7 min and the speeds agree to floating precision. I formed seven-pixel mean profiles less the median beyond nine pixels, clipped at the 2nd and 98th percentiles and correlated with Gaussian-blurred shutter boxes at one-minute intervals from -40 to +60. I used the 2 arcsec width, effective resolution 2.355 times that width and positive-correlation log score. I compared maxima within four minutes of each hypothesis, repeated with a 10-minute mark after a 20-minute pause and repeated the off-path fits at +/-14 and +/-26 pixels. I recover every numerical timing and likelihood field, including the four side scores, to printed precision in `outputs/shutter_from_pixels.csv`.

| Test plate | Best middle minus START_O, min | Middle minus start score | With minus without second mark |
|---|---:|---:|---:|
| SN595 | 0 | +86.7 | +49.7 |
| SN1034 | -1 | +78.3 | +44.4 |
| SN2339 | +6 | +56.4 | -24.9 |
| SN2893 | +1 | +76.2 | -29.1 |
| SN3096 | 0 | +39.7 | +20.9 |

The additional SN3474 is development material. The five 09 tests favor midpoints and all three short exposures favor the second mark. SN2339 misses the five-minute limit. For T837, T848 and T872 the sum is -32.9. For T1280, T1525 and T2249 it is +16.7. T2249 has a side score of 24.1 against 17.8 on path. Thus 10 of 11 test scans beat all side paths. Changing the blur to 1.6 or 2.5 arcsec preserves the direction of the timing evidence. These are correlated, preselected tracks. The profile score has no demonstrated calibration as a global detection significance. The earlier merged-spot failure, polarity error and subsequent pixel test must remain separate.

### Asteroid dating and the meaning of 66

I searched all 33 frozen image-test inputs independently. I interpolated each five-node trajectory by solving for polynomial coefficients, matched detections spatially, scored orientation, length and brightness with both drift choices where applicable, and scanned each night on a ten-minute grid. I refined the leading separated peaks over +/-8 min at one-minute spacing. I repeated the 15 reflected and translated fields with 20 refined peaks per drift for controls as well as data. The bundle refines only six on controls. Equalizing the search leaves the best scrambled scores and classifications unchanged. I recover the stored best times, counts and rounded scores. This checks the search from the saved detections and ephemeris nodes. A new search starting from full pixels and independently integrated orbits would test another layer.

There are 23 ordinary BJ tests, six ZT controls and four targeted identity tests. Of the 23, 15 report a best night, 13 are within 20 min of the proposed middle, and 11 of those remain after excluding SD2776 and SD2777 used to fit their own night. In the 15 drawn BJ tests, 10 report and nine agree. All six ZT controls recover the recorded midpoint. SD1890 could not be matched and SD306 lacked a complete comparison catalogue. The draw log matters to the denominator. The four targeted searches used a star-year prior under A6. The description of all windows as randomly displaced around the recorded date is incorrect.

| BJ comparison | Matches | Distinct objects | Scans with matches |
|---|---:|---:|---:|
| Recorded time treated as a UT start plus half the exposure, +/-15 min | 0 | 0 | 0 |
| Proposed comparison midpoints, +/-15 min | 66 | 45 | 18 |
| Proposed comparison midpoints, exact | 65 | 44 | 18 |
| +/-15 min, withholding both shift calibrators | 56 | 44 | 16 |
| +/-15 min, excluding the whole 2/3 June 1986 night | 49 | 42 | 14 |
| +/-15 min, only the 15 scans reporting a night | 59 | 38 | 13 |

The exact recorded comparison is also zero. After excluding all four tested scans from the fitted night, the exact comparison gives 48 matches of 41 bodies versus zero on the remaining 19 scans. The 66 are object-scan associations at the best score within each time window. Seven occur on scans failing the reporting rule. Repeated bodies include 674 Rachele eight times. A count of 66 independently dated asteroids would be false. For DA3718 the search is +1,442.5 min from the pretest target of 13 May 1983 17:38:12 UT. The final plate table uses 14 May after seeing that scan. Retain the prospective miss and explicitly distinguish the two time columns.

* **DA4138.** I recover 565 Marbachia, 1769 Carlostorres, 3148 Grechko and 3171 Wangshouguan at 1979-10-29 16:44:41 UT, +0.69 min from the DA2093 prediction. Best, other-night and largest scrambled scores are 28.288, 9.340 and 14.168. Combined with proper motions and the reciprocal metadata, the 1979 identity is convincing. Its recorded 1985 night is outside the search. Recorded-time zeros for DA4138, DA2093 and SD1454 must be marked untested or separately evaluated. These three do not enter the ordinary 23.
* **DA1885.** The algorithm genuinely selects 1978-07-18 18:04:42 UT, -449,204.5 min from prediction, on 476 Hedwig alone. Scores are 10.239, 5.795 and 9.586. The small excess over the largest scramble survives the rule. This is a false dating result. Keep the miss. Refraction favors BT and the asteroid search cannot settle the day. Fifteen controls per scan do not establish a survey-wide false-positive rate.

### RR Lyrae

I rebuilt the likelihood from `data/pulsating/stars.csv` and `points.csv`. I used the released B measurements with uncertainty at most 0.4 mag, the stated exposure, series and special-night exclusions, at least five observations for each single-site fit and at least four per site for the paired fit. I applied the solar light-time projection and approximate 60-second offset, used Gaia periods, epochs, amplitude and harmonic ratios and phases, sampled 7,200 phases to locate the extremum, then evaluated 240 phase bins. I marginalized seven amplitude factors and 41 offsets with Student t residuals of four degrees of freedom and a 0.1 mag floor. I convolved circularly with the propagated period error plus the 0.03-day floor and retained a 10 percent uniform component.

All 289 five-minute samples from -720 to +720 min in each mean-subtracted curve agree within 0.005 log units. The reported centres and widths are local likelihood-weighted moments within 120 min of the peak. They are conditional model widths.

| Selection | Stars / points / plates | Grid peak, min | Local shift, min | Gain over UT | Gain over -480 |
|---|---|---:|---:|---:|---:|
| BJ | 206 / 6,645 / 1,514 | -500 | -499.499 +/- 9.767 | 204.985 | 1.996 |
| ZT | 97 / 1,267 / 997 | +25 | +27.555 +/- 23.602 | 0.616 | 48.683 |

The BJ signal favors an approximately eight-hour correction. The extra 19.5 minutes do not establish a second correction. In 206 leave-one-star-out fits the peak is -500 on 199 and -495 on seven. ZT fails both the 20-minute and the 50-log-unit prediction. Repeating the ten seed-5 within-star permutations gives maximum excursions of 29.355 and 17.650 against real excursions of 125.534 and 34.123. Both exceed their one-fifth limits. Shared plates, period evolution, timing conventions, aliases and selection remain sources of dependence. Treat +205 as a model likelihood contrast and avoid a global sigma claim.

On 29 common stars and 665 points I obtain a gain of 169.042 in log likelihood for fixed BT starts and ZT midpoints versus treating both as UT starts. Exactly 26 improve. Of 24 with absolute change above two, 22 improve. Individual changes range from -7.76 to +18.07. This is a selected overlap test and has a different baseline from the BJ-only curve.

The 14,879 released source-plate pairs cover 350 stars and 3,969 plates. Dates and bands agree. There are 13,458 literal start matches and 1,421 missing `-999` entries represented as blanks. All agree after missing-value normalization. Describe this as propagation of the same information. I matched full live variable-file hashes for sources 1220281989267624192, 1229973600149795456 and 1300670926507147008. The 10,722 figure is an inventory join. Directly comparing 14,879 points does not check every photometric file.

### Official example

I checked the live [China-VO user guide](https://nadc.china-vo.org/article/20251208154507) and [source 100010654245248128](https://casdc.china-vo.org/archive/CAP-PhotometricCatalogs/vars/100010654245248128.fits) against the time table. The downloaded example FITS SHA-256 was `1903541d83b6b09e9243ffd476f0cabd2e0204b4ac34f879d320471b9f16877d`. All eight B points are in the batch, three marked shown and five by series with agreement. The proposed UT starts below are reconstructed. For phase work use the corresponding midpoint.

| Date | Plate order | Recorded times | Proposed starts UT | Changes in minutes |
|---|---|---|---|---|
| 1964-10-09 | SN14, SN13 (002) | 16:21, 16:36 | 16:06, 16:06 | -15, -30 |
| 1965-01-04 | DA30 | 22:15 | 14:15 | -480 |
| 1965-01-06 | DA31 | 19:47 | 11:47 | -480 |
| 1981-10-23 | SN2772, SN2771 | 15:04:48, 15:19:48 | 14:49:48, 14:49:48 | -15, -30 |
| 1981-11-27 | SN2834, SN2833 | 11:39:55, 11:55:25 | 11:19:55, 11:19:55 | -20, -35.5 |

The printed -35 for SN2833 loses 30 seconds. The common openings of the three pairs are informative. Eight affected timestamps establish exposure to the fault. The example alone establishes neither a changed classification nor a visibly altered long-baseline plot. Bundle the eight source rows or a digest and verifiable extraction, since `make_docs.TUTORIAL` fixes the sample by hand.

## Other archive faults and their limits

**Star-motion dating.** I recomputed the robust telescope scale, date residuals and split-sample consistency tests. Of 15,587 eligible years, 15,554 agree within the larger of one year and four scaled errors. Of 33 initial outliers, 26 survive the internal checks. Thirteen of these are in the identity list. The remaining 13, including G63062, CL31 and T1368, remain unexplained. A year estimate cannot recover an hour.

I independently fitted the epoch on the available suspect samples by projecting tangential proper motion and position onto the complement of a cubic spatial and magnitude/colour model, iteratively reducing the weights of large residuals. For DA2093 and DA4138 I get approximately 1985.71 and 1979.99 against frozen 1985.764 and 1979.812. Own-header refraction excesses are 15.3 and 14.9, both between acceptance and rejection. Crossed records give 0.0 and 0.1. The failed rejection prediction matters even though the asteroid and epoch evidence resolves the exchange.

**The 24 entries are heterogeneous.** I reproduce the grouping in `outputs/records_of_other_plates.csv` as follows.

| Rows | Evidence and adjudication |
|---:|---|
| 8 | Four crossed epoch pairs. DA2093/4138, the two SD2891 files, G56018/G59038 and 56051/G57035. The Shanghai epochs support transposition but leave the hours open. |
| 6 | Four exact metadata duplicates SD1454 to SD1457 versus SD1854 to SD1857 have strong support from field, year and envelopes. My independent estimates for SD1454 to SD1458 span 1981.94 to 1982.87. SD1458 has no envelope or SD1858 counterpart here. The proposed donor is an extrapolation. For DA2923, header DA2993 and field versus object are genuinely inconsistent. The same date, time, duration, target and filter also occur on DA2992. There is no separate DA2993 key to prove the precise copying history. |
| 10 | Four reciprocal colour pairs SD629/630, SD875/876, SD877/878 and SD2854/2855, plus the explicitly exceptional SD1642 and filename DA1643. The second member of the exception lies outside the standard telescope rule. For SD877/878 the summed refraction loss changes from 90.8 to 3.5. Time exchange also has support for the exception. Retain the other three as colour or emulsion discrepancies with unresolved timing. |

Only 13 of the 24 rows supply replacement times. A one-digit transcription error, a mislabeled scan and an exchanged observing record can have similar signatures. Describe 24 suspect records with different levels of support and distinguish measured conflicts from proposed donors. Counting 24 proven whole-record transfers overstates the data.

**Passband test.** I recovered the measured sample of 1,879 BJ 03 plates, comprising 1,278 blue, 384 yellow and 217 ultraviolet by the recorded combinations. I applied the star-count and fit cuts, the class-specific colour limits and the four-quarter rule. Of 52 candidates, 50 survive. I refitted the whole-plate coefficient for all 50 from the saved stellar arrays, using the brighter 75 percent, a cubic spline in instrumental magnitude, a quadratic spatial term, corrected BP minus RP and robust clipping. Largest difference from the table was 0.000493. Thirteen overlap the identity table, leaving 22 in two runs and 15 singles. This avoids counting those 13 twice.

| Local night and interval | Plates | Whole-plate k | Highest quarter k | Passing comparison plates |
|---|---:|---:|---:|---:|
| 21/22 January 1983, 22:50 to 02:59 | 12 | 0.579 to 0.664 | 0.683 | 14/14 |
| 11/12 September 1980, 23:05 to 02:19 | 10 | 0.652 to 0.729 | 0.747 | 4/4 |

The recorded blue central 90 percent spans 1.010 to 1.387, yellow 0.200 to 0.544. The two runs sit between them, well below the blue threshold of 0.80 across every quarter. The envelope transcriptions agree with the reported GG13 and 103a-O. This establishes anomalous effective response. It cannot identify a wrong filter, emulsion box or a unique telescope-side cause. Processing, calibration, field mix and scan association require controls. The 15 singles need individual caveats. Protocol 6 discloses prior inspection of about 7,700 colour terms. Of 79 reserved plates, 77 qualify and zero flag. The January comparison spans neighboring dates. September has a preceding control only. Correct the statement about both sides of both nights.

### Envelopes, date and cause

The first reading set has 56 entries and 40 comparable written hours. The split is 25 identical, six shifted by one hour, five by eight hours and four other discrepancies. Amendment 1 explicitly says SD2776, SD2777 and SD2784 were seen previously. All three are labeled blind in `data/envelopes.csv`. Correct those labels and the root-cause paragraph. The independent midnight draw gives 53 readable hours in 54, with 51 matches and two summer-hour differences. Two evening-date cases in 54 give 3.7 percent with a wide exact 95 percent interval of about 0.5 to 12.7 percent. Do not apply that rate deterministically across observatories.

The 41 day changes comprise 29 by number order, eight by twins, three by envelope and one by asteroid recovery. The table flags 1,397 unchecked after-midnight cases, 1,389 in the batch. A well-determined clock may still give a wrong date. The reported special groups are recognizable, including six four-hour shifts in May 1986, eleven shifts of -432.5 min in the June night, eight Shanghai LST-8 cases in November 1990 and SD2800 across midnight. SD2776 and SD2777 set the +47.5 min adjustment relative to the ordinary BT conversion. SD2783 and SD2784 check it at -0.17 and +1.63 min. The residual 12.5 min from a whole hour remains unexplained. The 3,720 ordinary BJ cases include 3,692 net -480 and 28 net +960 after day changes. The single largest net example SD2800 is -1,920 min. The quoted roughly 17 hours describes clock shifts on a fixed date.

The [Ulugh Beg archive paper, Table A1](https://doi.org/10.1093/mnras/stag335) indeed gives a UT value for `TIMESYS` in a related header. This supports the intended role of the field. The subset of envelopes and the numeric patterns support a mixture of transcription and selective conversion. No data-entry logs establish who converted each series or why. In particular the missing 09 and 10 asteroid envelopes prevent dating the stage at which midpoints acquired a start label. Qualify `VERDICT.json.root_cause` accordingly.

## Row-level release blockers

The following arithmetic is reproducible directly from `data/plates.csv` and `outputs/plates_checked.csv`. I counted a batch row when the absolute reported start displacement exceeds 0.5 min and confidence is shown, series with agreement, or series alone. The result is a rule-based candidate set.

| Evidence in the current table | UT midpoint | Other clock | Total |
|---|---:|---:|---:|
| Shown on the plate | 1,778 | 3,528 | 5,306 |
| Series and plate agrees | 2,671 | 519 | 3,190 |
| Series only | 1,439 | 802 | 2,241 |
| Total | 5,888 | 4,849 | 10,737 |

By prefix these are ZT 5,867, BJ 3,718, SH 690, YN 375 and QD 87. Exactly 10,722 join the photometric inventory. The other-clock group is BT 4,429, LST 275, BT12 125, BT0 12 and LST-8 eight. The counting categories are disjoint. The physical faults can coincide. `QD61&&H21001` is BT0 and a midpoint. Five other-clock rows have unknown event semantics.

1. **The reported coverage is wrong.** Of 13,974 timed and positioned rows, 13,321 have an assigned clock and 653 do not. Among the 13,321 only 13,227 have both UT fields. Across the whole CSV there are 13,334 populated starts and 13,240 populated pairs because 13 exchanged or copied records carry a replacement without an original clock determination. Even inside the batch, 17 midpoint cells are empty. The statement that 13,321 plates have both instants fails on the supplied data.
2. **An unresolved event becomes an asserted start.** All 183 rows with `START_O_is = open` have `start_ut` filled, 158 also have `middle_ut` and five enter the batch. This includes 172 ZT and 11 QD. In `code/table.py:finish` non-middle defaults to start. For T1293 on 13 November 1957 the CSV gives 12:37 and 12:47 for a 20-minute exposure explicitly called open. The rival pair is 12:27 and 12:37. Preserve the converted recorded instant separately and withhold the disputed physical times or give both labeled hypotheses.
3. **Missing duration creates false correctness.** Forty-one UT rows marked middle have `status = right`, zero shift, the recorded midpoint in `start_ut` and an empty midpoint. Of these, 29 even say shown. Examples verified against FITS include `ZT6509SN261001` with `19m.5m`, `ZT8609SN3818001` with `80sm` and `ZT6011T2001` with `-999`. `table.finish` substitutes zero for unknown duration and `build.confidence` makes midpoint handling conditional on a truthy duration. Retain the known middle and leave the start unknown. Resolve seconds and compound exposures from evidence. Of the 2,179 called right, only 2,138 are classified UT starts.
4. **The exclusions do not balance.** There are 3,237 timed rows outside the batch. The five `not_in_the_batch` counts in `VERDICT.json` total 3,032. The deficit of 205 is 177 open UT events and 28 shifts of exactly half a minute. Of 5,920 UT midpoints with parsed durations, 5,894 are ZT and 26 QD. Removing 28 threshold ties, two named and two date-open cases gives 5,888. ZT alone has 1,747 direct position labels and eight dual-end labels among 5,894. Its inferred half-exposures run from 0.5 to 67.5 min with median 11.5. State the strict threshold and every exclusion explicitly.
5. **Confidence merges distinct decisions.** A scan can establish a clock while the event comes from a series and the date remains unchecked. Separate clock, event, date, duration and identity evidence, then derive usable-start and usable-midpoint flags from the required components. Preserve the original value alongside any replacement. Regenerate the counts after these changes. I would not derive a revised certified total by subtracting a few examples from 10,737.

## Prediction audit

I counted 72 rows in the generated ledger. **42 held, 18 missed and 12 not tested** is an exact transcription of that ledger. Its scientific interpretation needs qualification. The tests share data. Some rules were written after a first look. The counts combine questions, conjunctive predictions and abstentions. Local SHA-256 files establish consistency with a stored version. They cannot independently timestamp what was known when a rule was written.

| Protocol | Held | Missed | Untested | Reconciliation of exceptions |
|---|---:|---:|---:|---|
| 1 | 1 | 2 | 0 | The 20-error filename prediction lacks support. Four of six selected conflicts favor the date and two the name. The envelope prediction fails. |
| 2 | 12 | 2 | 1 | D2 deciding share fails. D3 gets 19/22 UT and zero BT-only. No Shanghai scan qualifies for the F draw. D4 remains positive with the required development exclusion. |
| 3 | 6 | 4 | 0 | Both one-minute residual predictions fail on each of 10 and 11. The broader discrimination and double-tube result survive. |
| 4 | 4 | 1 | 3 | DA1885 misses. DA1884, DA1318 and SD1782 abstain. SD2800, DA2861, DA2862 and SD2776 satisfy the targeted comparisons. |
| A2 | 3 | 1 | 2 | Early T misses. Both N precision cuts fail before rounding. |
| 5 | 2 | 3 | 0 | ZT peak criterion and both permutation criteria fail. BJ and the joint improvement pass. |
| A5 | 3 | 1 | 1 | Own-header rejection fails on DA2093/4138. No G63062 envelope. Only four of five SD envelopes exist. |
| A6 | 1 | 0 | 3 | DA4138 succeeds. SD1454, SD1455 and DA2093 abstain, including the tempting unreported SD1454 peak. |
| 6 | 6 | 0 | 0 | Four-quarter retention, both stretches, envelopes, qualifying exchange and reserved sample meet the stated numerical tests. |
| A7 | 0 | 0 | 1 | A frequency question without a predicted value. |
| A9 | 2 | 2 | 1 | 6a gives 3/4 with median +3.8 min. 7b gives 0.56 +/- 0.27. The displaced control gives 1/152. See 6b below. |
| A10 | 2 | 2 | 0 | 8a fails on SN2339 and 8d on T2249. 8b and 8c pass. |

Four discrepancies in the adjudication matter.

* `code/predictions.py` uses `a + b >= 20 and None` for 1.2. That expression can never return success and the small selected subset cannot test the count of true errors in all 92 conflicts. For 1.3 the code omits the formal error below 0.3 years. Applying it gives three repeats among seven using the same proxy, versus five among ten. The prediction still fails. An envelope repeating an incorrect date also need not vindicate the plate.
* The original protocol 2E large clock shifts cannot serve as comparable nulls once candidate associations have been restricted in time. Keep the explicit replacement controls and the change in conditioning. Protocol 3 already knew the broad split from 19 percent of the MPC file. Its orbit test adds evidence. Its telescope-by-year 10:1 and five-error decision is not certified by pooled totals. In 1985 telescope 09 has 10 versus two plates and no qualifying residuals in my direct groups. In 1980 the ratio is 62:8 by association but 35:1 by plate. State the unit and publish a yearly pass or exception table, including the mixed year 1956. I found no complete outcome list for the promised numbered-OBJECT test.
* A9.6b's short prediction fails at 4/11. Long is 0/0 and untestable. Amendment 10 calls 6b missed. The generated ledger calls the whole row untested because the long denominator is zero. With the original conjunction scored as failed on the observed short result alone, the tally would be 42/19/11 before other changes. Report both components and reconcile the historical ledger. Retain the failed spot method alongside its replacement.
* Neither the amendments nor the drawn subset make the whole analysis prospective. Explicitly label the previously viewed envelopes, added clocks, special dates, hand-added pair, star-year prior, inspected colour distribution and development scan. Retain a trace from every original prediction to a test, replacement or reason for omission. Treat the totals as an audit trail. The dependence between tests precludes a common binomial success rate.

## Live Gate V0 and attribution

**No specific earlier public fault report located in the scope searched on 28 December 2026 UTC.** I would pass novelty screening provisionally for the identified Chinese series. Claims of absolute priority or verified zero physical overlap go beyond this search.

I read the [SkyDex hunt](https://skydex.org/hunts/misdated-historical-images), [brief](https://skydex.org/hunts.txt?id=misdated-historical-images), [index](https://skydex.org/llms.txt) and eight linked entries. The hunt, brief and eight entry bodies match their receipt digests. The live index had 1,050,174 bytes versus 1,045,893 in the receipt. The guide HTML also differed in hash at the same length. I checked the current content directly. I examined the [repository](https://github.com/macrogrants/skydex/tree/851ec8d57d1e1668c7244139c2c1e41eb4a4fbdc) and refreshed [open and recent pull requests](https://github.com/macrogrants/skydex/pulls), finding zero open and 200 distinct recent submissions by creation date from #4844 back through #4642. I screened titles and bodies for the DOIs, archive names, observatories, field names and example identifiers. The other hunt results concern different holdings. My review covers visible claims. I did not inspect every file in every branch.

I independently queried [arXiv](https://arxiv.org/search/), [Crossref](https://api.crossref.org/works), [DataCite](https://api.datacite.org/dois) and [Zenodo](https://zenodo.org/search). The initial seven query families covered Chinese astronomical plates, the digitization title, Xinglong timing, Purple Mountain mid-exposure, both DOIs and China-VO filters. I added five searches using `phot_r_mean_mag`, wrong filter, time system, `START_O` and the publication title with erratum. Zenodo also received the release-name and Xinglong wrong-time variants. The smaller Zenodo requests succeeded after retries, including the DOI searches. Crossref was bounded to 35 ranked titles per query, 420 result slots with repeats. I also used targeted English and Chinese web searches. Indexing gaps, nonpublic logs, mutable pages, translated descriptions and incomplete coverage of paper bodies limit the negative result.

* [Shang et al. 2024](https://arxiv.org/abs/2403.09094) and the [journal version](https://www.raa-journal.org/issues/all/2024/v24n5/202405/P020240523544807767403.pdf) establish the digitization, telescope mapping, Gaia reference and astrometric work. The printed PDF matches the receipt. Credit the observers, SHAO and Sheshan Plate Archive for collection and reduction, and China-VO / NADC for access to the releases and envelopes.
* Name **Ma et al.** for [arXiv:2507.10270](https://arxiv.org/abs/2507.10270) and the single-exposure photometric calibration and catalogues. General concerns about missing or ambiguous filters reduce novelty of the broad concern. I did not find these dates, exchanges or coefficients reported there. [Yu et al. 2025](https://arxiv.org/abs/2510.08643) describes the SHAO digitization work. I checked the texts of all three papers, including the printed Shang version.
* The [multi-exposure catalogue](https://zenodo.org/records/23262731) discusses limitations on dates for a different plate sample. A [star-pattern dataset](https://zenodo.org/records/21403901) is also unrelated to this timing diagnosis. The guide and [release note](https://nadc.china-vo.org/article/20240319110129) provide context, with no warning I could identify covering these repairs.
* Credit Joshua S. Bloom's [Color Blind Date++ manuscript and code](https://github.com/profjsb/blinddate/blob/main/paper/blinddate.tex) for the moving-object dating approach, with earlier image-dating work including Barron et al. The comparison material is Harvard and DSS. The implementation and Chinese application here are separable contributions. I identified no shared target series. An exhaustive cross-archive plate-ID intersection was not established.
* Keep MPC observation provenance separate from JPL orbital predictions, and the historical Gaia astrometric epoch separate from Gaia DR3 comparison photometry and RR Lyrae parameters. Credit ESA/Gaia and DPAC, VizieR and MAST as applicable. I found no endorsement of these proposed repairs by the data providers.

## Visual review of all seven SVGs

I rendered and inspected each complete SVG at its declared width of 860 or 900 pixels and checked the plotting selections against the numerical results. I saw no cut-off title, unreadable overlap or text running out of the viewport. The smaller labels require native width. I found several scientific presentation issues.

| Figure | Findings |
|---|---|
| 1, field contents | Segment sums give 13,977 against the subtitle's 13,974 timed rows. Three Shanghai identity exceptions, G56018, G57035 and G59038, pass the status filter despite missing times. Filter on input eligibility before classifying. Correct the 41 false right labels and the BJ site name. |
| 2, start or middle | The group positions and uncertainties agree with the fractions above. N straddles the formal information limit and early T overshoots one. Temper the title and mark inconclusive groups. |
| 3, two clocks | In the narrow single-interval sample I recover 1,642 of 2,097 in the BJ -8 h peak bin and 2,285 of 3,236 in the ZT zero bin. The two vertical scales differ. The peak comparison is valid. |
| 4, change | The N600/N604 step is real. Only N540 to N670, exposures at least 10 min and fractions strictly between -0.4 and 1.4 enter. Plate and rounded fraction are deduplicated. Disclose the cuts and bracket the unresolved plates. |
| 5, pulsators | Peaks agree. The display ends at +240 min while the search ends at +720, omitting 96 bins. The BJ feature at +265 reaches 54.56 above the mean, below the main 125.53 peak. Show the full scan or flag the crop. Distinguish the grid maximum from the local mean. |
| 6, nights | Both sequences, midnight wrapping, 22 highlighted points and percentile bands agree. Use effective colour mismatch in the legend. The controls outside the plotted hours belong in the caption. |
| 7, shutter | Brackets and profiles support the comparison. I reconstructed all 12 displayed traces. No value hits the -0.2 or 1.25 display clamp. The caption says mean of all asteroids, but T848 retains three of four profiles and stacks with more than four trim the high and low values at each sample. Identify SN3474 as development, correct three plate labels and mark the SN2339 and T2249 exceptions. |

## Scientific integrity of the verifier

`verify_offline.py` provides meaningful external-pin custody and a verified private execution copy. `code/schema.py` checks types, domains, joins, shapes, hashes and several cross-record contradictions. `code/checks.py` tests damaged copies, refits the 164 saved star lists, checks 53 complete epoch samples, refits colour on 100 lists, repeats the image searches and compares generated products. Its planted controls include shifted clocks, exchanged shears, swapped colours, reversed strips and a wrong twin date. I saw 22 of 422 still accepting an eight-hour perturbation, 155/161 exchanged neighbours recovered and 6/6 changed 09 profiles recognized. These are useful measures of sensitivity.

`code/second_count.py` supplies a different sidereal interval and association calculation. Its BJ counts are 3,085/24 against 3,084/26 and ZT 7/4,109 against 40/4,088. N gives 163/208 against 162/207, T 358/1,053 against 358/1,054, second exposures 1,568 versus 1,554 and midpoint pairs 953 versus 940. The clock tolerance of 3 percent of the combined count plus three can absorb a large relative change in the minority outcome. These checks verify the dominant pattern. They do not adjudicate every exception. Use matched definitions and list discordant keys before treating this as exact corroboration.

The decisive verifier gaps are demonstrated by the unchanged bundle passing both runs. Its documents are regenerated by the same logic that assigns instants. The schema can accept a valid timestamp in the wrong physical column, a shifted identifier, a wrong historical station or a count of the wrong unit. In `schema.together` an MPC-line dictionary selects one association per key. There are 8,721 distinct lines in 15,811 rows with up to six candidate links per line. Check all associations and require the specific one used for a timing claim to meet the role test. Internal hash agreement cannot authenticate upstream extraction. Receipt consistency cannot rerun novelty searches. No broader software attack exercise is necessary to reach these findings.

## Conditions for a new P2 review

1. Reconcile the public inventories, preserve raw identifiers and compound fields, resolve station 324 and document historical site uncertainty. Recompute affected rows and expose all exclusions.
2. Enforce the physical meaning of each output column, including the unknown duration and open-event cases. Resolve or quarantine the N603 conflict. Require counts to partition the eligible universe and round-trip each resolved event to the original clock and date.
3. Separate pretest predictions from corrections learned from the same observation. Mark unavailable comparisons, label match units and windows, preserve misses, reconcile the protocol ledger and document exclusions by year. Correct the guide, plots, causal wording and confidence labels.
4. For a successor prepared by the authors, repeat the scientific checks, live priority screen and two drained replays under new external pins. The present pins should remain an immutable record of this review.

The timing discovery survives. The present correction product is unsafe to ingest as a table of established UT starts and midpoints. The defects are specific and repairable.

VERDICT: ASTRA_NEEDS_FIX
