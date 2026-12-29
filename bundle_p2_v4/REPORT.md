# The start time in the Chinese plate archive holds four different things: on 5,888 plates it is the middle of the exposure, on 4,845 it runs on a clock that nobody named

**Proposed class:** S · E2 · [INFRA] for the SkyDex hunt `misdated-historical-images`. If the outside check does not see the reach that S needs, we propose A · E2 · [INFRA]. **State:** sealed locally (revision 4), waiting for the outside check. Nothing has been published or sent, and nobody has been told.

**Core verified claim:** A consumer of the two NADC releases (https://doi.org/10.12149/100742 and https://doi.org/10.12149/103032) must resolve both the clock and the exposure event separately before predicting moving-object positions or folding multi-observatory light curves. Treating the Beijing (Xinglong / pre-1968) Schmidt and astrograph series uniformly as universal time, or adding half an exposure to the late Purple Mountain asteroid series, produces demonstrably wrong epochs. We do **not** claim 10,733 individually proven replacement start times: the table separates per-plate evidence from series-level assignments and keeps unresolved durations and events explicitly open.

**Block, inventory reconciliation, and the `SD2899` source-level crosswalk:** "Digitized Data of China Astronomical Plates" (https://doi.org/10.12149/100742) has **15,696** public scanned plates in both the live FITS and star-list indexes (1901 to 1998, taken at Shanghai, Purple Mountain, Beijing [Xinglong and pre-1968 sites], Yunnan and Qingdao), matching the SHAO release announcement and Protocol 1. Four public keys absent from revision 1 (`BJ8203SD1404001`, `YN8105Y2001`, `YN8105Y5001`, `YN8105Y6001`) are reconciled in `receipts/inventory_reconciliation.csv`. `BJ8203SD1404001` has a refraction minimum chi2 of 49.45 (> 9 quality cut), so it is refraction-unusable and enters as series-only Beijing time without inflating proven counts; the three Yunnan keys are untimed (`-999`). In the photometric release (https://doi.org/10.12149/103032), the live index holds **15,680** single-exposure tables. Under an **exact filename-stem join**, **15,679** match the image census, **17** image plates lack a photometric stem, **1** photometric key (`BJ8703SD2899001`, whose short-key FITS endpoint returns an HTTP 200 NADC HTML warning page) is unmatched by exact string, and **10,718** fall in the repaired batch. However, source-level comparison (`receipts/sd2899_source_crosswalk.csv`) between photometric `BJ8703SD2899001-B.fits` (SHA-256 `0174dbc9f9f849074045bd46ee506d5da9bd60893dc1274e2bd3ef22a3e54f5f`) and image `BJ87003SD2899001.out` (SHA-256 `ee1f02c621313206aff3c0f578ceefa8d9e23896ddb94e48b7c7ff20dc36208e`) proves **12,114/12,114 identical Gaia DR2 IDs and `(RA, Dec, X, Y, mag)` rows** (12,114 distinct IDs, max numeric diff `0.0`). Counting that single demonstrated exposure alias once (with **no** global zero-stripping rule applied), the **exposure-level join** yields **15,680** common exposures, **16** image-only plates, **0** photometry-only plates, and **10,719** exposures in the repaired batch. In total, **13,975** plates have a usable date, time and sky position. Read on 28 December 2026.

**FITS header reconciliation and filter normalization:** In revision 1, comma-shifted CSV extraction corrupted 965 `CD_PLA` and 965 `OBJECT` fields (including 616 telescope 09 rows starting with a parenthesized asteroid number, turning `SN2339`, `SN2893`, `SN3096` into `(1755)`, `(1564)`, `(245)` and `SN2771`, `SN2772`, `T2231` into `1`) and flattened compound exposure/filter fields (such as `SD2024` `10.0,100.0m` / `GG13,UG2`). Checking 1,158 live China-VO FITS primary headers restored exact FITS card values across 1,025 files (`receipts/header_normalization_log.csv`, 2,014 logged entries), while preserving genuine upstream FITS header faults such as `BJ8104DA2923001` (`CD_PLA = DA2993`). Note also that in the original CSV extraction some plates whose primary FITS `FILTER_O`/`FILTER` card literally says `none` (including 34 sampled controls such as `DA30`, `DA31`, `DA33`, `DA35`, and `DA39`) were normalized to blank in `data/plates.csv`; we document this extraction convention rather than extrapolating it to all blank filters.

**Result.** Every scan carries `START_O`, described in sampled primary headers as "Beginning time of the first observation", while `TIMESYS` is `-999` (empty). Asking the stars and asteroids on the plates what `START_O` holds reveals four regimes (figure 1): Beijing time, sidereal time, universal time, and on most Purple Mountain asteroid plates (plus one Qingdao comet series) the **middle** of the exposure rather than its beginning. For **10,733 plates** (strict threshold `|start_ut - START_O| > 0.5 min`, decided clock, non-open event, confidence shown / series+agrees / series), the time is not the start in universal time and nothing in the archive says so:

- On **5,888 plates** the field holds the middle of the exposure in universal time, contradicting the header comment. The true start is half an exposure earlier (12 minutes in the median, up to 67.5). An additional 41 decided UT midpoint plates lack a parsed exposure duration: `outputs/plates_checked.csv` keeps their known `middle_ut` and leaves `start_ut` blank rather than treating them as `right`.
- On **4,845 plates** the clock is Beijing time, a 12-hour Beijing dial, or sidereal time. Leaving `TIMESYS` empty does not assert universal time, but reading the unlabelled number as universal time errs by 8 hours on most of them and by up to ~17 hours on a fixed date for sidereal time (up to -1,920 min net when a day shift crosses midnight, as on `SD2800`).

We found no earlier public report of this in our provisional 28 December 2026 search (`GATE_V0_REPORT.md`). We do not claim absolute priority or that nobody knew.

**Exact partition of all 13,975 timed-and-positioned plates** (zero deficit):

| Category | Plates |
| --- | --- |
| In repaired batch (abs shift > 0.5 min, decided clock & non-open event) | 10,733 |
| Right as recorded (UT start) | 2,123 |
| UT midpoint with unknown/unparsed duration (middle_ut kept, start_ut blank) | 40 |
| UT midpoint with shift exactly 0.5 min (1m exposure tie) | 28 |
| Event open (start or middle undecided, incl. N601-N603 & T1293) | 186 |
| Clock named by the archive itself | 152 |
| Only likely (e.g. date moved by plate-number order only) | 51 |
| Clock known, date open | 9 |
| Suspect record of another plate (timed subset of 24 total) | 21 |
| No clock decided | 632 |
| Total timed-and-positioned universe | 13,975 |

**Coverage and orthogonal evidence columns in `outputs/plates_checked.csv`:** Every decided row preserves the clock-converted recorded instant in `recorded_instant_ut` (13,322 plates) separately from the physical instants `start_ut` (13,107 populated: 13,094 normal + 13 replaced records; 13,047 flagged `usable_start_ut = yes`) and `middle_ut` (13,122 populated; 13,063 flagged `usable_middle_ut = yes`). Both `start_ut` and `middle_ut` are populated together on **13,080** rows (10,716 inside the repaired batch, plus 17 batch rows with `start_ut` only and unknown duration). On all 186 open-event rows (`START_O_is = open`), disputed physical `start_ut` and `middle_ut` are left blank and both rival intervals are listed in `rival_hypotheses_ut`. Orthogonal columns `clock_evidence`, `event_evidence`, `date_evidence`, `duration_status`, and `identity_status` separate the evidence dimensions that the summary `confidence` column compresses:

| Summary confidence in batch | Middle stored as start | Clock not named | Together |
| --- | --- | --- | --- |
| shown on the plate | 1,778 | 3,528 | 5,306 |
| by its series, plate agrees | 2,671 | 514 | 3,185 |
| by its series | 1,439 | 803 | 2,242 |

"Shown on the plate" requires per-plate evidence (a qualifying published asteroid position of this plate, blind asteroid recovery on its scan, a direct envelope clock reading on special nights, or a refraction fit accepting one clock and rejecting all modeled alternatives). Note that uniqueness is relative to the modeled alternatives (e.g., on 71 summer 1986 to 1991 BJ plates marked shown as BT, 3 also fit a 1-hour daylight-saving alternative and 5 fail to reject it). "By its series" is a series-level assignment from other plates of the same telescope and years. At Purple Mountain, 1,755 of 5,894 UT midpoint plates with parsed durations have a direct published position of their own supporting the middle.

## In plain words

The observatories wrote the time of each photograph on its paper envelope: some wrote Beijing time, some sidereal time, some universal time. When the envelopes were digitized into one table, the clock was not recorded in `TIMESYS` (`-999`). On some nights Beijing time appears to have been converted to universal time, on most nights not, with no field indicating which. On most asteroid plates of Purple Mountain the recorded instant is the exposure midpoint rather than the opening of the shutter, yet it occupies `START_O`.

The atmosphere keeps time independently of headers. Differential refraction compresses every plate slightly toward the zenith; the orientation and amplitude of that shear give the local sidereal time of the exposure midpoint from star positions alone, without reading the recorded date or hour (though testing a candidate clock still requires a site, calendar date, and exposure model).

## The archive's own example

The archive's user guide (https://nadc.china-vo.org/article/20251208154507) walks users through plotting the B-band light curve of source `100010654245248128` (`100010654245248128.fits`, SHA-256 `1903541d83b6b09e9243ffd476f0cabd2e0204b4ac34f879d320471b9f16877d`, all 8 rows extracted programmatically in `receipts/guide_example_100010654245248128.csv`). **All eight timestamps lie inside the repaired batch** (3 marked `shown on the plate`, 5 `by its series, plate agrees`). The table below lists reconstructed UT starts and midpoints (for light-curve phase folding, use `middle_ut`). These eight timestamps demonstrate direct exposure of the official worked example to both faults, though the example alone does not establish a changed variability classification:

| Plate | Collection | Date | START_O | Exp | Reconstructed start (UT) | Reconstructed middle (UT) | Start shift (min) | Confidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SN0014 | Purple Mountain | 1964-10-09 | 16:21:00 | 30m | 1964-10-09 16:06:00 | 1964-10-09 16:21:00 | -15 | by its series, plate agrees |
| SN0013 | Purple Mountain | 1964-10-09 | 16:36:00 | 60m | 1964-10-09 16:06:00 | 1964-10-09 16:36:00 | -30 | by its series, plate agrees |
| DA30 | Beijing (pre-1968 site uncertain) | 1965-01-04 | 22:15:00 | 60m | 1965-01-04 14:15:00 | 1965-01-04 14:45:00 | -480 | shown on the plate |
| DA31 | Beijing (pre-1968 site uncertain) | 1965-01-06 | 19:47:00 | 60m | 1965-01-06 11:47:00 | 1965-01-06 12:17:00 | -480 | shown on the plate |
| SN2772 | Purple Mountain | 1981-10-23 | 15:04:48 | 30m | 1981-10-23 14:49:48 | 1981-10-23 15:04:48 | -15 | by its series, plate agrees |
| SN2771 | Purple Mountain | 1981-10-23 | 15:19:48 | 60m | 1981-10-23 14:49:48 | 1981-10-23 15:19:48 | -30 | by its series, plate agrees |
| SN2834 | Purple Mountain | 1981-11-27 | 11:39:55 | 40m | 1981-11-27 11:19:55 | 1981-11-27 11:39:55 | -20 | shown on the plate |
| SN2833 | Purple Mountain | 1981-11-27 | 11:55:25 | 71m | 1981-11-27 11:19:55 | 1981-11-27 11:55:25 | -35.5 | by its series, plate agrees |

Look at the three Purple Mountain double-tube pairs (`SN0014`/`SN0013`, `SN2772`/`SN2771`, `SN2834`/`SN2833`): the recorded times sit 15.0, 15.0, and 15.5 minutes apart, yet in every pair the reconstructed shutter openings coincide (`16:06:00`, `14:49:48`, `11:19:55`), with `SN2833` shifted by **-35.5 minutes** (exact half of 71m, not truncated -35). Meanwhile `DA30` and `DA31` (January 1965, pre-1968 Beijing site) are in Beijing time (-480 minutes).

## The faults, with start and end

| Observatory | START_O holds | Plates | First and last | Right start minus START_O |
| --- | --- | --- | --- | --- |
| Beijing (Xinglong / pre-1968) | Beijing time (8 hours ahead of UT) | 3,721 | 1964-10-06 to 1992-07-31 | -480 min (net +960 on 28 day-shifted rows) |
| Purple Mountain | middle of the exposure, in UT | 5,894 | 1956-10-31 to 1988-11-05 | -0.5 to -67.5 min, median -11.5 |
| Shanghai | sidereal time | 408 | 1904-08-11 to 1998-12-25 | -816.8 to +1033.8 min |
| Shanghai | Beijing time | 294 | 1955-09-11 to 1993-01-17 | -480 min |
| Shanghai | Beijing time on a 12-hour dial | 140 | 1917-06-09 to 1989-12-02 | +240 min |
| Yunnan | Beijing time, on some nights | 381 | 1979-09-21 to 1985-08-09 | -480 min |
| Qingdao | Beijing time, from 1983 | 60 | 1983-05-16 to 1997-01-02 | -480 min |
| Qingdao | middle of the exposure, in UT (H series, comets) | 26 | 1960-10-18 to 1985-10-23 | median -20 min |

The smaller groups (11 plates of 2 June 1986, 6 of 3 May 1986, 8 of November 1990 and others) stand below and in `outputs/plates_checked.csv`. In the exclusive partition above, **2,123** plates are `right_as_recorded` (eligible UT starts after excluding archive-named, only-likely, and open-date rows); a literal `status == 'right'` filter on `outputs/plates_checked.csv` returns **2,135** rows (`2,123` eligible + `7` only likely + `3` named clock + `2` open star-motion dates).

**Where the middle begins.** At Purple Mountain the convention changed telescope by telescope:

- **Telescope 10 (`N` series):** on the night of 31 October 1956. Through plate `N600` the field holds the start (162 direct plates); from `N604` of the same night onward it holds the middle (207 direct plates; figure 4). One later plate, `N1091` (December 1958), shares its MPC line with the middle of `N1092` and is excluded. **Quarantine of `N601` to `N603`:** in revision 1, assigning `N603` (`13:23:13`, 20m) as a start made it end at `13:43:13`, physically overlapping `N604` (`13:44:43`, 11m midpoint -> begins `13:39:13`) by 4 minutes on the single 60 cm refractor. Revision 2 quarantines `N601`, `N602`, and `N603` as `START_O_is = open` with both rival hypotheses documented until observing logs can resolve the sequence.
- **Telescope 11 (`T` series):** between 6 January and 2 April 1957. There are **357** direct start matches through `T1126` (6 January 1957) and **1,054** direct midpoint matches starting with `T1132` (2 April 1957). One later plate, `T1293` (13 November 1957, bringing the raw half-later match count to 358), has a position half an exposure after `START_O`, which fits either a start or the end of a trail; `T1293` is kept `open` (leaving `start_ut` and `middle_ut` blank with rival hypotheses `12:37/12:47` vs `12:27/12:37`) and is never double-counted as both an established start and an extra open case.
- **Double 40 cm telescope 09 (`SN` series):** direct midpoint matches run from 8 October 1964 to 8 November 1985 (extension to 1988 relies on the series). 8 plates have positions at both ends of the asteroid trail, pinning `START_O` to the middle; 8 plates with a solitary half-later match remain `open`. The 18 raw half-later matches are not 18 secure starts. Cluster plates of telescope 09 (series I to IV) hold the start.
- **Qingdao (`H` series & comets):** comet Halley 1985 holds the start through 24 September (3 plates) and the middle from 25 September (8 plates); comet Kohoutek 1973/1974 and H-series plates also hold the middle.

## Historical observing site for Beijing (`BJ`) plates and station `324` vs `327`

The prefix `BJ` identifies the institutional Beijing Astronomical Observatory (now NAOC) collection rather than a single dome. NAOC station history dates Xinglong (`MPC 327`) site selection to 1965 and operation to 1968. All 3 Beijing MPC comet records in the archive (`DA33`, `DA35`, `DA39`, comet `62P/Tsuchinshan 1`, January 1965) carry **MPC station code `324` (Peking Observatory, Shaho Station: `116.3277 E, 40.1009917 N, 0.0396901 km`)**, not `327` (Xinglong). Recomputing `62P` with JPL Horizons `CENTER='324@399'` changes the three time residuals by at most 0.222 min: evaluated directly from `data/horizons_places.csv` (5-decimal coordinates), `DA33`, `DA35`, and `DA39` give **+4.45, -2.92, and +2.97 min** (median **+2.97 min**, max 4.45 min against a 30 min half-exposure; unrounded live Horizons ephemerides give `+4.45, -2.93, and +2.96 min`, median `+2.96 min`, differing by `<= 0.009 min` from 5-decimal coordinate rounding), confirming Beijing time and start.

Across the archive there are **216** dated `BJ` entries before 1968 (44 with usable times, 32 refraction-usable, including guide plates `DA30` and `DA31`). Because plate-by-plate historical dome transfers before 1968 are not encoded in the FITS headers, `outputs/plates_checked.csv` explicitly flags these rows in `site_note` rather than blindly reassigning all `BJ` plates to Shaho. Across three site/pressure sensitivity models (`Xinglong p=0.91`, `Shaho 324 p=0.91`, `Shaho 324 p=1.00`), the pre-1968 exclusive refraction vote stays unchanged at **15 only-BT vs 10 only-UT**: `DA30` gives BT chi2 `2.2 / 4.4 / 1.4` and `DA31` gives `0.4 / 0.6 / 0.4` (UT rejected at `> 9,999` throughout), while `DA39` gives `16.1 / 32.7 / 12.4`, crossing the rejection threshold (`25`) under one pressure assumption without historical meteorology.

## Root cause and what remains inferential

1. **Envelopes (blinding corrected):** In revision 1, three envelopes already viewed in Amendment 1 (`SD2776`, `SD2777`, `SD2784`) were mislabelled `blind` in `data/envelopes.csv`; revision 2 relabels them `later, archive value in sight`. Of the **53** genuinely blind general envelopes, **37** have a readable hour and archive time: **25** match the archive number literally, **3** (May/June 1986) remove 1 hour of summer time while remaining in Beijing time, **5** remove 8 hours (yielding UT), and **4** differ for other reasons. Purple Mountain envelopes write "U.T." and sometimes give one time without stating start vs middle. Crucially, the public archive provides **no envelope images for Purple Mountain asteroid telescopes 09 and 10**, and **no archive data-entry logs** exist publicly; hence we cannot prove which transcription step introduced the midpoints or who converted specific nights.
2. **Header design:** `TIMESYS` is `-999` across sampled primary headers. In the sister archive of Ulugh Beg Astronomical Institute plates scanned by the same laboratory with the same header schema, `TIMESYS` reads `"UT"` (`MNRAS 547, stag335`, Table A1), confirming that the header field was intended to carry the time system.
3. **Downstream propagation:** The photometric release (https://doi.org/10.12149/103032) propagates the exact same date and time information across all 14,879 compared source-plate pairs (350 stars, 3,969 plates: 13,458 literal matches plus 1,421 `-999` values normalized to blanks). Joining the inventories places **10,718** of 15,679 exact-stem matches (**10,719** of 15,680 exposures once the demonstrated `SD2899` alias is counted once) inside the repaired batch.

## Five kinds of evidence

**1. Differential refraction (the air).** From each plate's `.out` star list we fit the sky shear and infer the sidereal time of the exposure midpoint without using the recorded date or time (retaining site and filename-year astrometric propagation). 13,899 timed plates were measured and 10,254 pass quality cuts (`>= 60` stars, `min chi2 <= 9`, allowed width `< 180 deg`).

| Group | Accept exactly one of BT family and UT | Of these BT family | Of these UT |
| --- | --- | --- | --- |
| Beijing (60/90 cm Schmidt) | 1,498 | 1,497 | 1 |
| Beijing (40 cm astrograph) | 1,612 | 1,587 | 25 |
| Purple Mountain | 4,128 | 40 | 4,088 |

Beijing and Purple Mountain act as each other's control: one column, one program, two opposite peaks (figure 3). In Shanghai (held-out from `protocol/dev_list.json` per Protocol 2 D4), the V series accepts UT (`163/165`, `210/214` all), the S series (`27/27`, `35/35` all) and 1.56 m telescope (`40/44`, `56/60` all) accept sidereal time, and the G series (`118/118`, `148/148` all) accepts Beijing time. Do not generalize a single clock across Shanghai, Qingdao, or Yunnan.

**2. Published asteroid and comet positions (MPC + JPL Horizons).** Purple Mountain, Qingdao, and Beijing sent astrometric positions in universal time to the Minor Planet Center.

- *At `START_O` itself:* 487 plates on telescope 09, 207 on telescope 10, and 1,054 on telescope 11 match `START_O` within 0.6 min. Protocol 3's telescope-by-year breakdown (`outputs/protocol3_by_year.csv`, 38 telescope-years) and unified delimited numbered-`OBJECT` census (`5,675` confirmed minor-planet plates / `10,408` pairs out of `5,948` raw plates / `10,681` pairs, with `4,068` linked plates / `6,912` linked pairs, `0` linked pairs omitted, plus the directly verified JPL Horizons field mismatch on **`ZT5711T1930001`** at `67.76` and `69.05 deg` vs `3.894 deg` bound, flagged `identity_status = target_field_mismatch`) are documented in `RED_TEAM_AUDIT.md`.
- *Second exposures on telescope 09:* Most telescope 09 MPC times sit `E/2 + 25` min after `START_O` for `E <= 45` min and `E/2 - 5` min for longer plates (corresponding to a 10m trailing mark opened 20m after the shorter tube closed). Under the midpoint hypothesis, 4,243 distinct MPC lines on 1,554 plates fit this schedule (`-0.46 +/- 0.07 min`), vs 1 under the start hypothesis. `MULTIEXP` is `-999` in sampled headers. This retrospective schedule does not prove a second mark on every long plate.
- *Accuracy of published times:* Orbit residuals are +0.25 +/- 0.19 min (09), -1.79 +/- 0.40 min (10), and -1.23 +/- 0.18 min (11), against 10 to 15 min half-exposures. Independent JPL Horizons queries give -0.11 +/- 0.76 min (40/40 drawn 1954 to 1985 positions) and -1.54 +/- 0.86 min (50/60 usable 1950 to 1952 positions).
- *Comets (qualifying direct links only):* On Qingdao, **11** qualifying direct fast comet midpoints (on 10 plates; `Ha16` contributes twice) match `START_O` with median Horizons residual **+0.133 min** (two Kohoutek lines on `73f-004` and `73f-008` at `-10.00` and `-24.50 min` do not match directly and are excluded from this direct count). On Beijing station `324` (Shaho), the **3** `62P` plates (`DA33`, `DA35`, `DA39`) give `+4.45, -2.92, and +2.97 min` from `data/horizons_places.csv` (median `+2.97 min`; unrounded Horizons `+4.45, -2.93, +2.96 min`, median `+2.96 min`).

**Shutter timing from pixels** (figure 7, `outputs/shutter_from_pixels.csv`). Along each known asteroid track, pixel brightness directly shows when the shutter was open. On the 5 blind test scans of telescope 09 (`SN3474` is development material and excluded from the test count), best midpoints lie at +0, -1, +6, +1 and +0 min from `START_O`, with `ln L(middle - start)` of 87, 78, 56, 76 and 40 (note `ln L` is a profile contrast, not a calibrated global detection significance). On the 3 short test scans (`SN0595`, `SN1034`, `SN3096`), the 10m second exposure appears directly (`+50, +44, +21`). On telescope 11, summed `ln L(middle - start)` is -32.9 on 3 scans before 1957 and +16.7 on 3 scans after. Two frozen limits were missed: `SN2339` sits at `+6 min` (> 5 min limit, keeping 1,320 second-exposure-only plates at `by its series, plate agrees`), and `T2249` has a side-path score of `24.1` exceeding its on-path score of `17.8` (10 of 11 test scans beat all 4 side paths).

**Telescope 10, best minute (`outputs/best_minute_on_scans.csv`):** After `N604`, 3 plates give fraction 0.18 +/- 0.17 (0 = middle, 1 = start), vs 0.74 +/- 0.28 (1 plate) and 0.75 +/- 0.31 (3 plates) before the change.

**Plates without a published position of their own:** Using exact integer-second comparisons on telescope 09 double-tube pairs with different exposures, **938** pairs share their middle, **3** share their start, and **52** neither. Among 658 consecutive different-field pairs within 100 min, **361** physically overlap as starts vs **16** as middles. Differential refraction likewise shows consistent offsets between plates with and without published positions:

| Telescope | Refraction - START_O (with position) | Plates without position | Difference | Expected diff if others held start | Formal exclusion |
| --- | --- | --- | --- | --- | --- |
| 09 | +2.9 +/- 0.5 (355) | +3.6 +/- 0.2 (1,739) | +0.7 +/- 0.5 min | +18.9 min | 33.3 sigma |
| 10 | +10.1 +/- 2.9 (93) | +5.6 +/- 2.4 (144) | -4.5 +/- 3.8 min | +9.2 min | 3.6 sigma |
| 11 | -1.0 +/- 0.8 (236) | +0.0 +/- 0.6 (341) | +0.9 +/- 1.0 min | +9.6 min | 8.3 sigma |

**3. Blind asteroid searches on scans (`outputs/asteroid_test.csv`).** We searched 33 scans: 23 ordinary Beijing scans, 6 Purple Mountain controls, and 4 targeted identity scans. On the 23 ordinary BJ and 6 ZT scans, the search window is 2 years shifted randomly around the recorded date; on the 4 targeted identity scans (Amendment 6), the search window used a star-year prior (so `DA4138`, `DA2093`, and `SD1454` have recorded times outside the search window and are explicitly marked **untested** at the recorded time rather than zero-match controls). The scoring rule follows Color Blind Date++ (Bloom 2026), implemented independently.

On the 23 ordinary BJ scans, 15 report a best night, 13 lie within 20 min of the pretest midpoint (11 independent after excluding shift calibrators `SD2776`/`SD2777`), and 0 match the recorded time as UT. On `DA3718`, the search recovers 14 May (`+1,442.5 min` from the 13 May pretest target): the prospective miss is retained in `found_minus_pretest_min`, separate from the final post-scan table value (`final_table_middle_ut`). All 6 Purple Mountain controls recover the recorded midpoint. Because multiple scans can contain the same asteroid (e.g., 674 Rachele appears 8 times) and non-reporting scans can still contain matches, we report **object-scan matches**, **distinct bodies**, and **scans with matches** separately:

| Ordinary BJ 23-scan comparison | Scans | Object-scan matches | Distinct bodies | Scans with matches |
| --- | --- | --- | --- | --- |
| Recorded time as UT start + E/2 (+/-15 min) | 23 | 0 | 0 | 0 |
| Pretest comparison midpoints (+/-15 min) | 23 | 66 | 45 | 18 |
| Pretest comparison midpoints (exact) | 23 | 65 | 44 | 18 |
| +/-15 min, excluding shift calibrators (SD2776/SD2777) | 21 | 56 | 44 | 16 |
| +/-15 min, excluding entire 2/3 June 1986 night | 19 | 49 | 42 | 14 |
| Exact, excluding entire 2/3 June 1986 night | 19 | 48 | 41 | 14 |
| +/-15 min, reporting scans only | 15 | 59 | 38 | 13 |

Even after excluding the entire fitted 2/3 June 1986 night (all 4 scans) and evaluating exact timestamps, **48 object-scan matches of 41 distinct bodies on 14 scans** appear at the proposed epochs versus **0** at the recorded times read as UT.

**4. Pulsating stars (RR Lyrae, figure 5, `outputs/pulsating_stars_curve.csv`).** Using Gaia DR3 periods and epochs on released B-band photometry across the full `-720` to `+720` min grid (289 five-minute steps):

- **Beijing (206 stars, 6,645 points, 1,514 plates):** grid maximum at **-500 min** (conditional local likelihood-weighted mean `-499.5 +/- 9.8 min`), model likelihood contrast `205` over UT (`1.996` over `-480 min`; a secondary feature at `+265 min` reaches `+54.6` vs `+125.5` above the curve mean). We treat `+205.0` as a model likelihood contrast rather than a calibrated global Gaussian sigma.
- **Purple Mountain (97 stars, 1,267 points, 997 plates):** grid maximum at **+25 min** (local mean `+27.6 +/- 23.6 min`), `48.7` over BT (missed the 20 min and 50 log-unit predictions).
- **Multi-observatory overlap (29 stars, 665 points):** applying corrected BT starts and ZT midpoints improves the joint fit by `169` in ln L, improving **26 of 29** stars (22 of 24 with `|delta ln L| > 2`).

**5. After-midnight envelopes.** Of 54 drawn post-midnight Xinglong envelopes, 53 have a readable hour: 51 match the archive hour literally and 2 (summer 1986) show that hour plus 1 hour of summer time, confirming civil clock recording after midnight.

## Smaller faults with causes of their own

**24 suspect records of other plates** (`outputs/records_of_other_plates.csv`; **13 of 24** supply a replacement `start_ut`, organized by evidence tier rather than claiming 24 uniform whole-record transfers):

- *Crossed star-motion epoch pairs (8 plates, 4 pairs):* `DA2093`/`DA4138` (TT Ari, 1979/1985; blind asteroid search on `DA4138` recovers 4 asteroids at 1979-10-29 16:44:41 UT, `+0.7 min` from the `DA2093` prediction, while its recorded 1985 night is outside the A6 window), the two `SD2891` files (1987/1990), and Shanghai pairs `G56018`/`G59038` and `56051`/`G57035` (Shanghai epochs support transposition, while their hours stay open).
- *Copied metadata / duplicate records (6 plates):* `SD1454` to `SD1457` are exact metadata copies of `SD1854` to `SD1857` (strong field, star-year ~1982.3, refraction, and envelope support). `SD1458` shares the 1983-06-06 night and 1982.4 star epoch but has no envelope image and no `SD1858` counterpart in the archive, so its donor label is an extrapolation and no replacement time is assigned. `BJ8104DA2923001` carries FITS header `CD_PLA = DA2993` and mismatches its field/object (`M3` on envelope vs `NGC 6633`); identical metadata also appears on `DA2992` with no separate `DA2993` key, so the exact copy path is not proven even though the envelope yields the replacement time.
- *Reciprocal colour/emulsion pairs (10 plates, 5 pairs):* `SD629`/`SD630`, `SD875`/`SD876`, `SD877`/`SD878`, `SD2854`/`SD2855`, plus the explicitly exceptional pair `SD1642`/`BJ8204DA1643001` (repaired FITS plate `SD1643`, outside the standard telescope rule). Time exchange is supported by refraction on `SD877`/`SD878` (summed chi2 `90.8 -> 3.5`) and `SD1642`/`SD1643` (`46.9 -> 1.1`). The other three pairs remain colour/emulsion discrepancies with unresolved timing.

**Two nights and 15 single plates with anomalous effective colour response** (`outputs/filters_checked.csv`, figure 6). Across 1,880 Xinglong 60/90 cm plates with a class and colour term, 50 of 52 whole-plate outliers pass the four-quarter consistency check (13 overlap the suspect-record table above, leaving 22 in two runs and 15 single plates). On 21/22 January 1983 (12 plates, 22:50 to 02:59, `k = 0.58..0.66`, all 4 quarters `< 0.69`; 14/14 comparison plates on neighboring dates on both sides pass) and 11/12 September 1980 (10 plates, 23:05 to 02:19, `k = 0.65..0.73`, all 4 quarters `< 0.75`; 4/4 **preceding** comparison plates pass, with no following controls on that night), plates recorded as blue (`GG13` + `103a-O`, central 90% `1.01..1.39`, envelopes matching archive) show intermediate effective colour response across all four quarters. Star colours establish anomalous effective passband/response but cannot uniquely distinguish a misloaded filter, emulsion box, processing, or calibration change.

**Special dates and smaller groups:**

- 2 June 1986 (11 BJ plates): summer-time 1-hour subtraction disagrees with the sky; `SD2776` and `SD2777` set a measured shift of `+47.5 min` (net `-432.5 min`), checked independently by `SD2783`/`SD2784` (`-0.2` and `+1.6 min`) and refraction (`+48.2 +/- 6.0 min`); the 12.5-minute residual from 60 min remains unexplained.
- 3 May 1986 (6 BJ plates): 15h written for 3h at night, converted as UT into BT (-240 min net, confirmed by refraction on 3 scans).
- November 1990 (8 Shanghai plates): 8 hours subtracted from sidereal time.
- 42 machine-readable date shifts in `date_moved_days` (29 by plate-number order marked `only likely`, 8 by twins, 3 by envelope, 1 by asteroid recovery, and 1 on `BJ8603SD2800001` with `date_moved_days = -1`, `date_basis = summer time crossed midnight`, applied once so `SD2800` round-trips directly from clock and calendar columns).
- `ZT5711T1930001` (`T1930`, `1959-12-21`, `(598)Octavia / (171)Ophelia`): verified against JPL Horizons (`receipts/t1930_horizons_check.csv`) at `67.76` and `69.05 deg` from header centre `(160.608, -6.490)` vs `3.894 deg` max SIP field corner bound (contrasting with `ZT5911T1930001` at `0.91` and `0.79 deg`). Its time was already withheld as impossible; revision 3 flags `identity_status = target_field_mismatch` without asserting a swap, new date, or 25th proven transfer.
- `sn255` (`ZT6511SN255001`): archive says 1 April 1965 (field 16 deg below horizon), envelope says `1 VI` (June, accepted by refraction).
- 13 plates with unexplained star-motion epoch discrepancies (`G63062, CL31, CL56, CL53, Q358, DA694, 61077, T1368, T2829, 57003, V64094, 249, DA1119`).

**Swapped colour columns in the `.out` star lists.** Archive `.out` star lists use Gaia DR2 astrometry (reference epoch `2015.5`). Comparing 8 stars from `BJ8203SD1460001` against live Gaia DR3 via VizieR `I/355` (`receipts/gaia_colour_columns.csv`) as an external cross-check shows median `|archive phot_r_mean_mag - Gaia DR3 BP| = 0.021 mag` and `|archive phot_b_mean_mag - Gaia DR3 RP| = 0.010 mag`, versus `0.821` and `0.790 mag` under the literal column names, demonstrating that `phot_r_mean_mag` and `phot_b_mean_mag` are swapped (while real DR2-to-DR3 inter-release differences remain, e.g. `G = 12.5335` vs `12.7528` on source `627840621431774080`).

## What does not fit

Our audit ledger (`RED_TEAM_AUDIT.md`) records 72 frozen entries: **42 held, 18 missed, 12 not tested** (separating prospective tests, mixed/post-hoc rules, and questions; dependent tests preclude a binomial success rate). Key misses and caveats:

- **`DA1885` false dating:** passed the blind search rule on 1 asteroid (`476 Hedwig`, 312 days off). Single-asteroid reports are unsafe; we rest no claim on a single asteroid.
- **Purple Mountain refraction:** deciding acceptance is 91.7% (below 95%); 272 contradicting plates remain open.
- **Telescope 10 (`N`) and early `T` refraction:** both `N` groups have formal errors exceeding `0.20` before rounding (`0.92 +/- 0.201` early, `0.76 +/- 0.202` late), and early `T` overshoots `1.0` (`1.61 +/- 0.16`); published positions and pixels, not refraction alone, decide those transitions (figure 2).
- **Merged-spot failure & polarity bug:** Amendment 9's initial spot-based trail test failed (`6a` missed at 3/4, `6b` missed at 4/11 short and 0/0 untested long), and a light/dark polarity bug affected the initial pixel cut before `strips.py` was fixed and re-run on new scans.
- **Pixel shutter exceptions:** `SN2339` (`+6 min` > 5 min limit) and `T2249` (side score `24.1` > on-path `17.8`).
- **Telescope 10/11 MPC residuals (-1.23 to -2.20 min)** exceed the 1-min prediction, and Purple Mountain RR Lyrae (`+27.6 +/- 23.6 min`, `+48.7` over BT) missed both the 20-min and 50-log-unit thresholds.

## What we do not claim

- Not every line of `outputs/plates_checked.csv` is individually proven; 2,242 batch rows rest on series-level assignment alone and 3,185 on series plus plate agreement.
- For 4,845 unlabelled-clock rows, the archive omits `TIMESYS` rather than writing a false label.
- About 3.7% of post-midnight plates may carry the evening date (2/54 envelopes, exact 95% CI 0.5% to 12.7%); 1,397 such plates are flagged unchecked in `date_basis` and `date_evidence`.
- 632 timed plates have no decided clock, 186 have open start/middle semantics, and 41 UT midpoints lack a parsed exposure duration.
- Published MPC positions are accurate; the convention fault sits in the digitized plate archive and its photometric derivative.
- Protocol 6's colour rule was frozen after inspecting ~7,700 colour terms (the 4-quarter check, surrounding controls, envelopes, and 77 reserved plates came after).
- `code/second_count.py` is an independent internal re-count in this bundle, not an external replication.

## What it is good for

Before: searching for a moving body or transient on a Beijing plate at `START_O` looks 8 hours off; folding multi-observatory light curves (as in the archive's own worked example) mixes two clocks and two exposure events. At Purple Mountain, an asteroid moves **8.73 arcsec** (median) and **17.97 arcsec** (~18 arcsec, 90th percentile) in half an exposure across 13,724 qualifying associations (**10.53** and **14.99 arcsec** weighted once per 7,572 unique MPC line), far larger than the archive's 0.3 to 1.0 arcsec astrometry. After: `outputs/plates_checked.csv` provides 13,322 clock-converted recorded instants, 13,047 usable UT starts, and 13,063 usable UT midpoints with explicit orthogonal evidence columns and zero silent fabrication on open events or missing durations.

**Why we propose S (with A fallback):** These 15,696 plates are the entire public star-list and photometric plate release of China-VO (`10.12149/100742` & `10.12149/103032`). The time-convention fault directly changes moving-object recovery (`48` exact matches of `41` distinct bodies on `14` independent scans excluding the entire 2/3 June 1986 night vs `0` at recorded UT), improves `26/29` shared RR Lyrae light curves, and affects all 8 points of the official worked example. What argues against S: 4,845 plates omit the clock rather than misnaming it, 2,242 rely on series assignment alone, and no external team or archive operator has yet deployed the repair.

**Smallest archive-side repair:** Populate `TIMESYS` explicitly, record exposure midpoint vs start unambiguously for Purple Mountain (`09`, `10` from `N604`, `11` from 2 April 1957) and Qingdao comet series, fix the `phot_r_mean_mag`/`phot_b_mean_mag` header swap in `.out` star lists, reconcile the `BJ8703SD2899001` vs `BJ87003SD2899001` filename alias, and fix CSV header-extraction workflows so comma-bearing `CD_PLA`/`OBJECT`/`EXP_O`/`FILTER_O` FITS cards are not column-shifted (the primary FITS cards themselves already hold the unshifted values).

## Thanks and sources

- The observers, Shanghai Astronomical Observatory (SHAO), Sheshan Plate Archive, and the National Astronomical Data Center (China-VO / NADC) for digitizing and publicly releasing the plates, star lists, photometry, and envelope scans: Shang et al. (2024, RAA 24, 055010, `arXiv:2403.09094`), **Ma et al.** (`arXiv:2507.10270`, single-exposure photometric calibration and catalogues), Yu et al. (2025, `arXiv:2510.08643`), and Xu et al. (`arXiv:2604.04714`, astrometric registration).
- Joshua S. Bloom (`Color Blind Date++`, https://github.com/profjsb/blinddate) for the hunt and moving-object plate-dating framework, building on earlier image-dating work including Barron et al. All code in this bundle was written independently; no file was copied.
- Minor Planet Center (MPC) for published historical observations (separate from orbital ephemerides), JPL Horizons for topocentric ephemerides (including station `324` Shaho), ESA/Gaia and DPAC (Gaia DR2 astrometric reference epoch `2015.5` in the archive star lists, separate from Gaia DR3 comparison photometry and RR Lyrae parameters), VizieR (`I/355`), and MAST. None of these data providers has reviewed or endorsed the repairs proposed here.

## Files

`README.md` explains offline verification, `COLUMNS.md` documents every table and column, `RED_TEAM_AUDIT.md` holds objections, Protocol 3 yearly and unified delimited numbered-OBJECT results, Revision 2 through 4 repairs, and the 72-row prediction ledger, and `GATE_V0_REPORT.md` documents the live novelty screen.
