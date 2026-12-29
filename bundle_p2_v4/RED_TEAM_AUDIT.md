# Red team audit

We tried to break our own result. What broke is documented here and in `REPORT.md` under "What does not fit".

## Objections

| Objection | Answer |
| --- | --- |
| The archive never says that the times are universal time, so nothing is wrong. | For 5,888 plates (+ 41 unknown-duration midpoints) the header comment itself is contradicted: `START_O` is the midpoint, not the beginning. For the other 4,845 plates the archive omits `TIMESYS`. We count both apart, and the archive's own worked example and photometric release mix both regimes on one time axis. |
| The refraction clock was invented here; maybe it always outputs Beijing time. | The exact same routine yields universal time on Purple Mountain and sidereal time on Shanghai S and 1.56 m series. On 130 usable Shanghai plates labelled `(ST)` by the archive itself, refraction agrees uniquely on 93, agrees with an alternative on 28, and disagrees without a single alternative on 9. |
| Most plates are assigned by series rather than proven individually. | Yes: 5,427 of 10,733 batch rows (`3,185` with plate agreement, `2,242` series-only). Orthogonal columns `clock_evidence` and `event_evidence` separate per-plate proof from series assignment explicitly, and we do not claim 10,733 individually proven timestamps. |
| The published MPC positions could have been computed from the same wrong times. | Then the asteroids would not match independent orbits. Our orbits and JPL Horizons recover the published times within ~2 min (against 10 to 15 min half-exposures), and the pixel shutter profiles show the shutter open around `START_O` (figure 7). |
| Matching thousands of MPC positions with plates produces chance hits. | Shifting the clock by -31, -17, +23, or +41 min leaves at most 75, 9, 27 midpoint plates on telescopes 09, 10, and 11, versus 487, 207, and 1,054. Note these controls are conditional on the supplied candidate association windows. |
| Most published times of telescope 09 fit neither START_O nor START_O + E/2. | True: they belong to a 10m trailing mark opened 20m after the shorter tube closed. Under the midpoint hypothesis 4,243 distinct MPC lines on 1,554 plates fit this schedule versus 1 under the start hypothesis. The schedule was formulated retrospectively and then confirmed in pixels on drawn short scans (figure 7). |
| The asteroid test used hand-picked plates or inflated object counts. | One group was targeted by date and one by star-motion epoch (A6, using a star-year prior rather than a recorded-date window); the remaining 15 BJ and 6 ZT scans were drawn by filename SHA-256 (`data/image_test/draw.csv`, including excluded `SD1890` and `SD306`). `REPORT.md` distinguishes object-scan matches (66) from distinct bodies (45) and scans with matches (18), and shows 48 exact matches of 41 distinct bodies on 14 scans after excluding the entire fitted 2/3 June 1986 night. |
| DA1885 gave a false blind date. | Yes: 1 asteroid (`476 Hedwig`) passed the rule 312 days off. We preserve the miss and rest no claim on any single-asteroid report. |
| Pre-1968 Beijing plates were not taken at Xinglong. | Correct: Xinglong (`327`) opened in 1968, and `62P` (`DA33`, `DA35`, `DA39`) carries MPC code `324` (Peking, Shaho). Revision 2 recomputes `62P` at station `324`, flags all 216 pre-1968 BJ rows in `site_note`, and reports site/pressure sensitivity (`15` only-BT vs `10` only-UT across all 3 scenarios). |
| The filter rule was frozen after inspecting ~7,700 colour terms. | Yes, disclosed in Protocol 6. Prospective post-freeze checks are the 4-quarter uniformity test, neighboring controls (Jan both sides, Sep preceding only), envelope readings, refraction of exchanged pairs, and 77 reserved plates (0 flagged). We claim anomalous effective colour response, not a uniquely proven emulsion/filter cause. |
| Protocol timestamps come from one local machine. | True. Local `.sha256` files prove internal consistency against the stored protocol text, not an independent external timestamp; we label each ledger row by design (`prospective`, `mixed / post-hoc rule`, or `question`). |

## Revision 4 repairs (addressing ASTRA_R3 Section 10 bounded conditions)

1. **Unified zero-loss numbered-`OBJECT` census & zero hardcoded counts:** Replaced the v3 separator regex (which dropped genuine targets following letters, `)`, `?`, or `[`, omitting 218 linked pairs including `asteroid Eros(433)`, `(111)` & `(167)` on `T872`, `(1097)` on `N78`, and `(269)/(1425)/(885)/(1148)` on `SN1577`) with a single unified `(filename, number)` classifier (`code/build.py:classify_numbered_object_tokens`) partitioning all `5,948` raw plates (`10,681` pairs) into `5,675` confirmed minor-planet target plates (`10,408` pairs; `4,068` linked plates / `6,912` linked pairs; `0` linked pairs omitted), `167` non-asteroid field annotations (`Coma Galaxies ClusTir(1)`, `PN(N)`, `Z Cam(22)`, `Degree1 (N)`, etc.; `0` linked), and `106` ambiguous parenthesized tokens (`Purple(1)`, `track SN16503(001)`, bare non-ZT `(N)`; `0` linked). Removed all hardcoded numbered-target numbers from `code/make_docs.py` so every summary, table, `VERDICT.json`, and `outputs/numbers.json` derive from the exact same computed dictionary, and added all 4 positive controls, 1 negative control (`DA2194`), zero-omission check, and summary-vs-detail parity check in `code/checks.py`.
2. **`SD2899` documentation completeness:** Added the literal filenames `BJ8703SD2899001-B.fits` and `BJ87003SD2899001.out` and BOTH numeric join totals (exact filename-stem join `15,679` common / `10,718` in batch; exposure-level alias join `15,680` common / `10,719` in batch) directly into `receipts/inventory_reconciliation.csv`, `receipts/sd2899_source_crosswalk.csv`, and `COLUMNS.md`.
3. **Refreshed live Gate V0 (`29 December 2026 UTC`) & dual drained cold replays:** Re-fetched all 24 pages (`10/10` SkyDex hunt entries, `llms.txt`, open & recent PRs; `0` competing reports) and re-verified under new Revision 4 pins while leaving `v1`, `v2`, and `v3` untouched.

## Revision 3 repairs (addressing ASTRA_R2 Section 8 conditions)

1. **`SD2899` source-level crosswalk (`receipts/sd2899_source_crosswalk.csv`):** Verified `12,114/12,114` identical Gaia DR2 IDs and `(RA, Dec, X, Y, mag)` rows between photometric `BJ8703SD2899001-B.fits` and image `BJ87003SD2899001.out`. Both literal filenames and the failed short-key FITS fetch remain preserved, and `VERDICT.json`, `REPORT.md`, `COLUMNS.md`, `receipts/inventory_reconciliation.csv`, and `receipts/sd2899_source_crosswalk.csv` report BOTH exact filename-stem (`15,679` common, `17` image-only, `1` photometry-only, `10,718` in batch) and exposure-level (`15,680` common, `16` image-only, `0` photometry-only, `10,719` in batch, counted once, no global zero-stripping rule) join units side by side.
2. **Delimited Protocol 3 numbered-`OBJECT` test & `ZT5711T1930001` flag (`receipts/t1930_horizons_check.csv`):** Separated `5,675` confirmed minor-planet target plates (`10,408` pairs) from `167` non-asteroid field annotation plates and `106` ambiguous parenthesized tokens (refined to zero lost links in Revision 4 above), marked the full all-plate Protocol 3 field test explicitly `incomplete_delimited_to_mpc_linked_subset_plus_t1930_horizons_check` (`4,068` MPC-linked plates / `6,912` linked pairs, max O-C `0.769024 deg`, leaving `953` partial plates with `1,379` untested pairs and `1,607` wholly unlinked confirmed minor-planet plates with `2,117` untested pairs), and verified + flagged **`ZT5711T1930001`** (`(171) Ophelia` `67.76 deg` & `(598) Octavia` `69.05 deg` vs `3.894 deg` bound, contrasting with `ZT5911T1930001` at `0.91` & `0.79 deg`) as `identity_status = target_field_mismatch` without asserting a swap, new date, or 25th proven transfer.
3. **Eliminated remaining ambiguities:** Exposed `BJ8603SD2800001` machine-readably as `date_moved_days = -1`, `date_basis = summer time crossed midnight`, `date_evidence = summer_time_crossed_midnight` (applied once, removing the hidden status-string rule in `schema.py`); qualified `2,123` exclusive `right_as_recorded` alongside `2,135` literal `status == 'right'`; documented `FILTER_O`/`FILTER` `none -> blank` normalization and CSV extraction workflow repair direction; aligned `62P` individual and median residuals consistently to `data/horizons_places.csv` (`+4.45, -2.92, +2.97`, median `+2.97 min`, noting unrounded Horizons `+4.45, -2.93, +2.96`, median `+2.96 min`); updated Gate V0 receipts and verifier to all **10** SkyDex hunt submissions (adding `poss1-blue-plate-timestamp-audit` and `hdap-heidelberg-catalogue-timing-audit`, plus `Xu et al. arXiv:2604.04714`); aligned `code/second_count.py` (removing `001` suffix omission and aligning 09 paired midpoint/start geometry with exact pair-key symmetric differences); and tightened `code/schema.py` published-position role checks to bind strictly to each row's selected clock and stated evidence role (requiring both `-E/2` and `+E/2` for `both ends`).

## Revision 2 repairs (addressing ASTRA_R1 audit conditions)

1. **Public inventories & FITS header reconciliation:** Added the 4 missing live public keys (`BJ8203SD1404001`, `YN8105Y2001`, `YN8105Y5001`, `YN8105Y6001`) to reach the exact 15,696 public image census (`receipts/inventory_reconciliation.csv`); documented the 15,680 photometric index join (`15,679` common, `17` image-only, `1` inaccessible photometry-only `BJ8703SD2899001`). Reconciled 1,158 live China-VO FITS primary headers (`receipts/header_normalization_log.csv`), repairing 965 comma-shifted `CD_PLA`/`OBJECT` fields (`SN2339`, `SN2893`, `SN3096`, `SN2771`, `SN2772`, `T2231`, etc.), 74 `FILTER_O`, and 6 compound `EXP_O` values (`SD2024`).
2. **Historical station `324` (Peking, Shaho) & pre-1968 BJ sites:** Re-queried JPL Horizons at `CENTER='324@399'` for `62P` (`DA33`, `DA35`, `DA39`: residuals `+4.45, -2.93, +2.96 min`), updated `provenance_code/2_published_positions/horizons_comets.py`, flagged all 216 pre-1968 BJ rows in `site_note`, and added site/pressure sensitivity tests.
3. **Strict physical output semantics & partition balance:** Separated `recorded_instant_ut` from physical `start_ut` and `middle_ut`; withheld disputed physical instants on all 186 `START_O_is = open` rows (with `rival_hypotheses_ut`); stopped marking 41 unknown-duration UT midpoints as `status = right` (retaining `middle_ut`, leaving `start_ut` blank); quarantined `N601..N603` on 31 October 1956 to eliminate the 4-minute `N603`/`N604` single-camera overlap; eliminated `T1293` prose double-counting; added orthogonal evidence columns (`clock_evidence`, `event_evidence`, `date_evidence`, `duration_status`, `identity_status`) and derived `usable_start_ut` / `usable_middle_ut` flags; balanced `VERDICT.json` partition counts to exact 0 deficit (`10,733 + 3,242 = 13,975`).
4. **Science reporting, ledger, guide, figures, & verifier:** Replaced hardcoded tutorial rows with programmatic extraction from `receipts/guide_example_100010654245248128.csv` (`-35.5 min` for `SN2833`); fixed `data/envelopes.csv` blinding labels on `SD2776/2777/2784`; fixed `code/predictions.py` (`1.2` bug, `1.3` `< 0.3 yr` cut, held-out Shanghai `D4` counts, `A9.6b` short-fail/long-untested reconciliation, `DA3718` pretest target separation); restricted Qingdao comet check to 11 qualifying direct links; standardized double-tube checks to exact integer seconds (`938/3/52`, `361 vs 16`); labeled association-weighted vs unique-line half-exposure motion; repaired all 7 SVGs; fixed `schema.together` so all 15,811 MPC associations are checked (no dict overwrite); enforced output physical/round-trip/partition invariants and negative damage tests in `schema.py` & `checks.py`; matched definitions and printed exact discordant keys in `second_count.py`; refreshed live Gate V0 with working Zenodo DOI queries.

## Earlier mistakes made and repaired (Revision 1 history)

- The first colour test found nothing because `.out` star lists swap `phot_r_mean_mag` and `phot_b_mean_mag` (Gaia DR2 BP/RP).
- Under the initial rule, 26 Purple Mountain plates had been reassigned by refraction alone; Amendment 4 returned them to open.
- "Shown on the plate" originally included series-agreement rows; it now requires per-plate evidence.
- Amendment 5 point 1 expected `DA2093`/`DA4138` own-header rejection (`>= 25`); both stayed at `15.3` and `14.9`.
- Amendment 9 repaired 16 telescope 09 plates, Qingdao/Xinglong comets, moved-clock null offsets (`17..41 min` / `37 min` instead of `8 h`), 2 daytime Shanghai plates, 3 colour-pair timing claims, telescope 09 second exposures, and 2 June 1986 wording.
- An initial light/dark polarity bug in `strips.py` affected `SN2893` and `SN2339` before `strips.py` was fixed (`>= 300` star matches on both signs, independent of asteroids) and re-run on new scans.
- The 79 reserved plates of Protocol 6 prediction 5 were reconstructed afterwards from the census order (Amendment 8).

## Protocol 3 telescope-by-year breakdown and delimited numbered-OBJECT check

Full table in `outputs/protocol3_by_year.csv` (38 telescope-years; note mixed transition years `1956` and `1957`, telescope 09 `1980` passing 10:1 by plate `35:1` but not by association `62:8`, `1983` `42:7` by plate, `1985` `10:2` with `0` qualifying orbit residuals, and `1959` telescope 10 residuals).

**Unified delimited Protocol 3 numbered-`OBJECT` census (full all-plate field test status: `incomplete_delimited_to_mpc_linked_subset_plus_t1930_horizons_check`):** Derived from ONE single `(filename, number)` key table across all 15,696 rows of `data/plates.csv` (`0` linked pairs omitted by classification; max linked O-C `0.769024 deg` on `ZT6111T2338001:(489)` across `6,940` candidate associations):

| Classification | Plates | Pairs | MPC-linked plates | MPC-linked pairs | Fully linked | Partial | Wholly unlinked | Unlinked pairs (on partial + wholly unlinked) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All raw parenthesized integers | 5,948 | 10,681 | 4,068 | 6,912 | 3,115 | 953 | 1,880 | 3,769 (1,379 + 2,390) |
| Confirmed minor-planet target | 5,675 | 10,408 | 4,068 | 6,912 | 3,115 | 953 | 1,607 | 3,496 (1,379 + 2,117) |
| Non-asteroid field annotation | 167 | 167 | 0 | 0 | 0 | 0 | 167 | 167 (0 + 167) |
| Ambiguous parenthesized token | 106 | 106 | 0 | 0 | 0 | 0 | 106 | 106 (0 + 106) |

Because `data/published_positions.csv` contains preselected in-field MPC associations, this residual subset tests only the `6,912` linked pairs (`4,068` plates) and leaves `1,379` pairs on `953` partially linked plates plus `2,117` pairs on `1,607` wholly unlinked confirmed minor-planet plates (and `106` ambiguous tokens) **untested**; it does **not** establish the full Protocol 3 all-plate field check. Directly evaluating `ZT5711T1930001` vs `ZT5911T1930001` against JPL Horizons (`receipts/t1930_horizons_check.csv`, `CENTER='330@399'`, UT JD `2436924.0654398`) demonstrates a real field discrepancy on **`ZT5711T1930001`**: `(171) Ophelia` lies `67.76 deg` and `(598) Octavia` lies `69.05 deg` from header centre `(160.608, -6.490)` (beyond the `3.894 deg` max SIP corner bound, contrasting with `0.91` and `0.79 deg` on `ZT5911T1930001`). `ZT5711T1930001` is flagged `identity_status = target_field_mismatch` in `outputs/plates_checked.csv` (its time remains withheld as impossible; no swap, new date, or 25th proven transfer is asserted).

| Tel | Year | Plates (A:B) | Assoc (A:B) | Qual A | Median dt_A (min) | 10:1 plate | 10:1 assoc | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 09 | 1964 | 34:1 | 149:5 | 116 | +0.90 +/- 0.67 | yes | yes | pass_plate_rule |
| 09 | 1965 | 77:2 | 176:2 | 135 | +0.64 +/- 0.65 | yes | yes | pass_plate_rule |
| 09 | 1966 | 6:0 | 17:0 | 14 | -0.11 +/- 3.96 | yes | yes | pass_plate_rule |
| 09 | 1972 | 16:1 | 52:1 | 47 | +1.17 +/- 1.24 | yes | yes | pass_plate_rule |
| 09 | 1973 | 29:0 | 44:0 | 27 | -1.04 +/- 0.31 | yes | yes | pass_plate_rule |
| 09 | 1974 | 13:0 | 29:0 | 26 | -0.46 +/- 0.88 | yes | yes | pass_plate_rule |
| 09 | 1975 | 41:1 | 198:1 | 168 | -0.32 +/- 0.51 | yes | yes | pass_plate_rule |
| 09 | 1977 | 7:0 | 7:0 | 2 | +0.45 +/- 0.94 | yes | yes | pass_plate_rule |
| 09 | 1978 | 35:0 | 77:0 | 59 | -0.26 +/- 0.94 | yes | yes | pass_plate_rule |
| 09 | 1979 | 28:1 | 62:5 | 62 | +1.09 +/- 0.82 | yes | yes | pass_plate_rule |
| 09 | 1980 | 35:1 | 62:8 | 50 | +0.22 +/- 0.81 | yes | no | pass_plate_rule_assoc_exception |
| 09 | 1981 | 48:1 | 97:6 | 92 | +0.18 +/- 0.49 | yes | yes | pass_plate_rule |
| 09 | 1982 | 34:1 | 77:4 | 74 | +1.29 +/- 0.68 | yes | yes | pass_plate_rule |
| 09 | 1983 | 42:7 | 102:7 | 99 | -0.42 +/- 0.43 | no | yes | exception_low_ratio_or_residuals |
| 09 | 1984 | 32:0 | 43:0 | 36 | +0.02 +/- 1.17 | yes | yes | pass_plate_rule |
| 09 | 1985 | 10:2 | 10:2 | 0 | - | no | no | exception_low_ratio_or_residuals |
| 10 | 1954 | 0:22 | 0:22 | 0 | - | no | no | pre_change_start_regime |
| 10 | 1955 | 0:76 | 0:87 | 0 | - | no | no | pre_change_start_regime |
| 10 | 1956 | 27:64 | 31:68 | 30 | -2.20 +/- 1.03 | no | no | transition_year_mixed |
| 10 | 1957 | 88:0 | 106:0 | 96 | -1.72 +/- 0.63 | yes | yes | pass_plate_rule |
| 10 | 1958 | 60:0 | 81:0 | 76 | -1.71 +/- 0.57 | yes | yes | pass_plate_rule |
| 10 | 1959 | 32:0 | 33:0 | 30 | -1.76 +/- 1.41 | yes | yes | exception_low_ratio_or_residuals |
| 11 | 1949 | 0:1 | 0:1 | 0 | - | no | no | pre_change_start_regime |
| 11 | 1950 | 0:60 | 0:67 | 0 | - | no | no | pre_change_start_regime |
| 11 | 1951 | 0:72 | 0:73 | 0 | - | no | no | pre_change_start_regime |
| 11 | 1952 | 0:9 | 0:11 | 0 | - | no | no | pre_change_start_regime |
| 11 | 1953 | 0:66 | 0:71 | 0 | - | no | no | pre_change_start_regime |
| 11 | 1954 | 0:24 | 0:24 | 0 | - | no | no | pre_change_start_regime |
| 11 | 1955 | 0:62 | 0:75 | 0 | - | no | no | pre_change_start_regime |
| 11 | 1956 | 0:62 | 0:80 | 0 | - | no | no | pre_change_start_regime |
| 11 | 1957 | 41:2 | 58:4 | 57 | -0.40 +/- 0.79 | yes | yes | transition_year_mixed |
| 11 | 1958 | 106:0 | 157:0 | 152 | -1.89 +/- 0.47 | yes | yes | pass_plate_rule |
| 11 | 1959 | 130:0 | 196:0 | 188 | -2.49 +/- 0.43 | yes | yes | pass_plate_rule |
| 11 | 1960 | 116:0 | 186:0 | 180 | -1.99 +/- 0.49 | yes | yes | pass_plate_rule |
| 11 | 1961 | 135:0 | 155:0 | 143 | -1.11 +/- 0.56 | yes | yes | pass_plate_rule |
| 11 | 1962 | 168:0 | 177:0 | 166 | -0.63 +/- 0.56 | yes | yes | pass_plate_rule |
| 11 | 1963 | 225:0 | 241:0 | 235 | -0.50 +/- 0.33 | yes | yes | pass_plate_rule |
| 11 | 1964 | 133:0 | 134:0 | 127 | -0.36 +/- 0.48 | yes | yes | pass_plate_rule |

## All 72 ledger entries

A = amendment; bare number = protocol. `Design` separates prospective tests from mixed/post-hoc rules and frequency questions. Because tests share underlying archive data, treat the counts (42 held, 18 missed, 12 not tested) as an audit trail rather than independent binomial trials.

| Where | Design | Prediction | Found | Result |
| --- | --- | --- | --- | --- |
| 1, 1 | prospective | at least 95 of 100 plates agree with their recorded year | 15558 of 15591 (99.8 per cent) | held |
| 1, 2 | prospective | plates whose file name and date disagree in the year contain at least 20 real errors, and star motions decide where they differ by 2 years or more | only 6 of 90 conflicts differ by >=2 years with err < 0.5 yr (4 fit date, 2 file name); selected subset cannot test >=20 total errors | not tested |
| 1, 3 | prospective | fewer than 1 in 100 flagged plates with formal error below 0.3 years turn out right on the envelope | 3 of 7 with err < 0.3 yr repeat recorded date (5 of 10 across all errors; an envelope repeating an error does not vindicate the plate) | missed |
| 2, D1 | prospective | Beijing (60/90 cm Schmidt): at least 95 per cent of the deciding plates accept BT | 1497 of 1559 (96.0 per cent) | held |
| 2, D1 | prospective | Beijing (60/90 cm Schmidt): of the plates that accept exactly one of UT and BT at least 90 per cent accept BT | 1497 of 1498 (99.9 per cent) | held |
| 2, D1 | prospective | Beijing (40 cm astrograph): at least 95 per cent of the deciding plates accept BT | 1587 of 1660 (95.6 per cent) | held |
| 2, D1 | prospective | Beijing (40 cm astrograph): of the plates that accept exactly one of UT and BT at least 90 per cent accept BT | 1587 of 1612 (98.4 per cent) | held |
| 2, D2 | prospective | Purple Mountain: at least 95 per cent of the deciding plates accept UT | 4114 of 4486 (91.7 per cent) | missed |
| 2, D2 | prospective | Purple Mountain: of the plates that accept exactly one of UT and BT at least 90 per cent accept UT | 4088 of 4128 (99.0 per cent) | held |
| 2, D3 | prospective | the Beijing/Xinglong plates that the Sun had put into UT: all usable ones accept UT, none accepts only BT | 19 of 22 (86.4 per cent) accept UT, 0 accept BT and not UT | missed |
| 2, D4 | prospective | Shanghai, V series 1962 to 1990 (held out from dev_list): at least 90 per cent of the plates that accept exactly one clock accept UT | 163 of 165 (98.8 per cent) held-out (210 of 214 incl. dev_list) | held |
| 2, D4 | prospective | Shanghai, S series 1986 to 1991 (held out from dev_list): at least 90 per cent of the plates that accept exactly one clock accept LST | 27 of 27 (100.0 per cent) held-out (35 of 35 incl. dev_list) | held |
| 2, D4 | prospective | Shanghai, 1.56 m telescope (held out from dev_list): at least 90 per cent of the plates that accept exactly one clock accept LST | 40 of 44 (90.9 per cent) held-out (56 of 60 incl. dev_list) | held |
| 2, D4 | prospective | Shanghai, G series 1960 to 1964 (held out from dev_list): at least 90 per cent of the plates that accept exactly one clock accept BT | 118 of 118 (100.0 per cent) held-out (148 of 148 incl. dev_list) | held |
| 2, F | prospective | drawn Xinglong plates that report: at least 80 per cent within 20 minutes of the pretest corrected time | 9 of 10 (90.0 per cent) | held |
| 2, F | prospective | none of them gives the recorded time read as UT | 0 of 10 | held |
| 2, F | prospective | the control plates of Purple Mountain that report give the recorded time | 6 of 6 (100.0 per cent) | held |
| 2, F | prospective | the same for drawn plates of Shanghai | no plate of Shanghai is large enough for the draw | not tested |
| 3 | mixed / post-hoc rule | telescope 09 (two 40 cm tubes), START is middle: median time error within 1 minute of zero | +0.25 +- 0.19 min | held |
| 3 | mixed / post-hoc rule | telescope 09: the time error is nearer to 0 than to half the exposure by more than 5 errors | +0.25 against 15 min | held |
| 3 | mixed / post-hoc rule | telescope 09 (two 40 cm tubes), START is start: median time error within 1 minute of zero | +0.26 +- 0.57 min | held |
| 3 | mixed / post-hoc rule | telescope 10 (N series), START is middle: median time error within 1 minute of zero | -1.79 +- 0.40 min | missed |
| 3 | mixed / post-hoc rule | telescope 10: the time error is nearer to 0 than to half the exposure by more than 5 errors | -1.79 against 10 min | held |
| 3 | mixed / post-hoc rule | telescope 10 (N series), START is start: median time error within 1 minute of zero | -2.20 +- 0.68 min | missed |
| 3 | mixed / post-hoc rule | telescope 11 (T series), START is middle: median time error within 1 minute of zero | -1.23 +- 0.18 min | missed |
| 3 | mixed / post-hoc rule | telescope 11: the time error is nearer to 0 than to half the exposure by more than 5 errors | -1.23 against 10 min | held |
| 3 | mixed / post-hoc rule | telescope 11 (T series), START is start: median time error within 1 minute of zero | -1.80 +- 0.56 min | missed |
| 3 | mixed / post-hoc rule | double camera: the pairs decide | 938 pairs share their middle, 3 their start, 52 neither (exact-second comparisons) | held |
| 4 | prospective | SD2800: middle of the exposure at 1986-06-04 23:46:22 + 7.5 min Beijing time | +0.8 min from the prediction, 5 asteroids | held |
| 4 | prospective | DA1884: middle of the exposure at 1979-05-27 00:45:12 + 4 min Beijing time | the plate gives no answer | not tested |
| 4 | prospective | DA1885: middle of the exposure at 1979-05-27 00:45:12 + 4 min Beijing time | -449204.5 min from the prediction, 1 asteroids | missed |
| 4 | prospective | DA2861: middle of the exposure at 1981-05-28 01:23:28 + 10 min Beijing time | +2.2 min from the prediction, 5 asteroids | held |
| 4 | prospective | DA2862: middle of the exposure at 1981-05-28 01:23:28 + 10 min Beijing time | +2.2 min from the prediction, 4 asteroids | held |
| 4 | prospective | DA1318: middle of the exposure at 1977-05-15 03:09:40 + 3 min Beijing time | the plate gives no answer | not tested |
| 4 | prospective | SD1782: middle of the exposure at 1983-04-16 03:48:00 + 7.5 min Beijing time | the plate gives no answer | not tested |
| 4 | prospective | SD2776: middle of the exposure at 1986-06-02 21:42:49 + 55 min Beijing time | -3.1 min from the prediction, 4 asteroids | held |
| A2, 1 | prospective | SN, 1964 to 1986: fraction below 0.35, slope within 0.25 of zero | 0.19 +- 0.01, slope -0.11, 2101 plates | held |
| A2, 2 | prospective | T from 2 April 1957: fraction below 0.35 | -0.04 +- 0.05, slope -0.23, 578 plates | held |
| A2, 2 | prospective | N from plate N604: fraction below 0.35 | 0.76 +- 0.2, slope 0.73, 237 plates | not tested |
| A2, 3 | prospective | T to 6 January 1957: fraction from 0.7 to 1.3 | 1.61 +- 0.16, slope 2.49, 192 plates | missed |
| A2, 3 | prospective | N to plate N600: fraction from 0.7 to 1.3 | 0.92 +- 0.2, slope 1.53, 168 plates | not tested |
| A2, 4 | prospective | cluster series I to IV: fraction from 0.7 to 1.3 | 0.83 +- 0.07, slope 0.95, 203 plates | held |
| 5, 1 | prospective | pulsating stars, Xinglong: best common shift within 20 min of -480 min, and at least 50 in ln L better than universal time | -499.5 +- 9.8 min, 205.0 better | held |
| 5, 2 | prospective | pulsating stars, Purple Mountain: best common shift within 20 min of zero, and at least 50 in ln L better than Beijing time | +27.6 +- 23.6 min, 48.7 better | missed |
| 5, 3 | prospective | Xinglong: with exchanged brightnesses the best shift stands out by less than one fifth of the true value | 29.4 against 125.5 | missed |
| 5, 3 | prospective | Purple Mountain: with exchanged brightnesses the best shift stands out by less than one fifth of the true value | 17.7 against 34.1 | missed |
| 5, 4 | prospective | light curves with plates of both observatories: corrected times better by at least 30 in ln L, and on at least 70 per cent of the stars | 169.0 better, 26 of 29 stars | held |
| A5, 1 | prospective | DA2093 and DA4138: with the header of the other plate the refraction of both is accepted | chi2 0.0 and 0.1 | held |
| A5, 1 | prospective | with their own headers at least one of the two is rejected (25 or more) | chi2 15.3 and 14.9 | missed |
| A5, 2 | prospective | the envelopes of SD1454 to SD1458 say 1982 | 4 of 4 (SD1458 has no envelope image) | held |
| A5, 3 | prospective | the envelopes of the plates with exchanged dates carry the recorded dates | 3 of 3 | held |
| A5, 4 | prospective | G63062 has an envelope of 1963 | the archive has no image of this envelope | not tested |
| A6 | prospective | SD1454: middle of the exposure at 1982-02-24 20:40:30 Beijing time | the plate gives no answer by the rule, its best night is the predicted one (-1.8 min) | not tested |
| A6 | prospective | SD1455: middle of the exposure at 1982-02-24 20:49:30 Beijing time | the plate gives no answer | not tested |
| A6 | prospective | DA2093: middle of the exposure at 1985-09-24 00:58:00 Beijing time | the plate gives no answer | not tested |
| A6 | prospective | DA4138: middle of the exposure at 1979-10-30 00:44:00 Beijing time | +0.7 min from the prediction, 4 asteroids | held |
| 6, 1 | mixed / post-hoc rule | filters: at least 95 per cent of the flagged plates pass the test of the four quarters | 50 of 52 (96.2 per cent) | held |
| 6, 2 | mixed / post-hoc rule | stretch of 21/22 January 1983: all plates inside fail, all comparison plates pass (controls on both sides) | 12 of 12 fail, 14 of 14 pass | held |
| 6, 2 | mixed / post-hoc rule | stretch of 11/12 September 1980: all plates inside fail, all comparison plates pass (preceding controls only) | 10 of 10 fail, 4 of 4 pass | held |
| 6, 3 | mixed / post-hoc rule | the envelopes of the two stretches say 103a-O and GG13 like the archive | 22 of 22 read | held |
| 6, 4 | mixed / post-hoc rule | exchanged neighbours with star times more than half an hour apart (only SD877 and SD878): chi2 lower by more than 9 with the record of the other plate | 90.8 becomes 3.5 | held |
| 6, 5 | prospective | plates whose star lists had not been read: at most 4 flagged | 0 of 77 | held |
| A7 | question | how many plates after midnight carry the date of the evening? (question without a prediction) | 2 of 54, 3.7 per cent (0.5 to 12.7) | not tested |
| A9, 6a | prospective | lines of asteroids on drawn scans of telescope 09: on every scan with two lines the middle lies nearer to START_O than to START_O + half the exposure, median within 4 min of START_O | 3 of 4 scans, median +3.8 min | missed |
| A9, 6b | prospective | short plates: at least half of the asteroids with a line show the second mark. Long plates: at most one in ten | short 4 of 11 (missed); long 0 of 0 (not tested) | missed |
| A9, 6c | prospective | at places moved by 5 arcmin fewer than 3 per cent show a line | 1 of 152 | held |
| A9, 7a | prospective | telescopes 10 and 11: the best minute lies nearer to the start before the change and nearer to the middle after it (0 middle, 1 start) | N after the change: 0.18 +- 0.17 (3 plates); N before the change: 0.74 +- 0.28 (1 plates); T before the change: 0.75 +- 0.31 (3 plates) | held |
| A9, 7b | prospective | the two groups differ by at least 3 times their joint error | 0.56 +- 0.27 | missed |
| A10, 8a | prospective | pixels along the paths of the asteroids, telescope 09: on every scan the best middle lies within 5 min of START_O and ln L of the middle is at least 4 above the start | middle at +0, -1, +6, +1, +0 min, ln L +87, +78, +56, +76, +40 | missed |
| A10, 8b | prospective | a second exposure raises ln L by at least 4 on every short scan and does not raise it on the long ones | short +50, +44, +21, long -25, -29 | held |
| A10, 8c | prospective | telescope 11: ln L of the middle minus the start sums up to less than -4 before the change and to more than +4 after it | before -32.9 (3 scans), after +16.7 (3 scans) | held |
| A10, 8d | prospective | on every scan ln L on the path is higher than on four paths beside it | 10 of 11 scans (not on T2249) | missed |
