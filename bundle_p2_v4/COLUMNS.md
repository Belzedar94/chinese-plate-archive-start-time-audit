# The tables

Missing values are empty. Times are in universal time as YYYY-MM-DDThh:mm:ss.

## `outputs/plates_checked.csv`

One line per plate of the reconciled 15,696-plate public archive.

- `filename, plate, observatory, site_note, telescope, object`: identifiers and site metadata (`plate` and `object` reconciled from live FITS primary headers where CSV extraction shifted commas; `site_note` flags pre-1968 Beijing plates where Xinglong vs Shaho dome assignment is uncertain).
- `recorded_date, recorded_START_O, recorded_EXP_O, recorded_filter, recorded_emulsion`: reconciled archive header values preserved alongside any replacement (note: on some plates whose primary FITS `FILTER_O`/`FILTER` card literally says `none`, such as 34 sampled controls including `DA30`, `DA31`, `DA33`, `DA35`, and `DA39`, the original CSV extraction normalized `none` to blank).
- `status`: classified timing/record status (`middle stored as start, duration unknown` is separated from `right`; literal `status == right` returns 2,135 rows, of which 2,123 are eligible `right_as_recorded` in the exclusive partition).
- `clock_of_START_O, clock_basis`: decided clock (`UT`, `BT`, `BT12`, `BT0`, `LST`, `LST-8`, or empty if undecided) and basis.
- `START_O_is, START_O_is_basis`: physical event stored in `START_O` (`start`, `middle`, `open`, or empty) and basis.
- `recorded_instant_ut`: clock-converted recorded instant in UT (populated for all 13,322 decided-clock plates, even when event or duration is unresolved).
- `start_ut, middle_ut`: **reconstructed physical start and middle of the exposure in UT** (blank on all `START_O_is = open` rows; `start_ut` blank when `START_O_is = middle` and duration is unknown).
- `start_ut_minus_START_O_min`: reconstructed `start_ut` minus `START_O` read as UT on `recorded_date` (blank whenever `start_ut` is blank).
- `rival_hypotheses_ut`: explicit labeled rival `(start, middle)` UT intervals on `START_O_is = open` rows (e.g. `N601..N603`, `T1293`).
- `date_moved_days, date_basis`: calendar date shift in days and basis (including `-1` / `summer time crossed midnight` on `BJ8603SD2800001`, applied once); unchecked post-midnight plates are explicitly flagged.
- `clock_evidence, event_evidence, date_evidence, duration_status, identity_status`: five orthogonal evidence/status dimensions separating per-plate proof, series assignment, date verification, duration parsing, and identity flags (including `target_field_mismatch` on `ZT5711T1930001`).
- `usable_start_ut, usable_middle_ut`: derived boolean flags (`yes`/`no`) requiring decided clock, non-open event, parsed duration where needed, non-suspect identity (or validated replacement), and non-open date.
- `confidence`: summary confidence tier compressing clock/event/date evidence for backward readability.
- `chi2_UT to chi2_LST`: differential refraction excess chi2 for each modeled clock (`< 9` accepted, `>= 25` rejected).
- `star_time_h, star_time_ranges_h, stars`: refraction-inferred midpoint sidereal time (best value and allowed ranges in hours) and star count.

## `outputs/clock_of_blocks.csv`

Refraction clock votes by observatory/series block.

- `share_of_deciding_plates`: fraction of deciding plates accepting the expected clock.
- `plates_that_accept_only_this_clock`: plates accepting this clock while rejecting all modeled alternatives.

## `outputs/protocol3_by_year.csv`

Protocol 3 telescope-by-year MPC association summary (38 telescope-years).

- `plates_A_middle, plates_B_start, associations_A_middle, associations_B_start`: plate-level and association-level counts for midpoint (`A`) vs start (`B`) matches.
- `qualifying_residuals_A, median_time_error_A_min, error_A_min, median_half_exp_A_min`: qualifying orbit residual count, median time error, MAD error, and median half-exposure.
- `passes_10to1_by_plate, passes_10to1_by_assoc, status`: explicit pass/exception status under both plate and association units.

## `outputs/asteroid_test.csv`

Blind moving-object searches on 33 scans.

- `lnl, second_night, best_scrambled`: best night score, runner-up night score, and best of 15 scrambled controls.
- `found_middle_ut, pretest_middle_ut, final_table_middle_ut`: recovered epoch separated cleanly from both the pretest target (preserving `DA3718` prospective miss) and the final post-scan table.
- `found_minus_pretest_min, found_minus_final_table_min, found_minus_recorded_min`: residuals in minutes against pretest, final-table, and recorded midpoints.
- `recorded_time_in_search_window`: `yes` or `no` (marks A6 star-year-prior scans whose recorded time lies outside the search window as untested instead of zero-match controls).
- `score_at_recorded_time, asteroids_at_recorded_time, score_at_pretest_time, asteroids_at_pretest_time`: score and object matches within +/-15 min at recorded (blank if outside window) and pretest midpoints.

## `outputs/lines_on_scans.csv`

Merged-spot trail test on telescope 09 scans (retained alongside its pixel replacement).

- `asteroids, lines, middle_after_START_O_min, second_marks`: known asteroids, matched trails, median midpoint offset, and second-exposure marks.
- `..._at_moved_places`: 5-arcmin displaced control counts.

## `outputs/best_minute_on_scans.csv`

Telescopes 10 and 11 best-minute scan test with archive date fixed.

- `score, best_scrambled, counts`: ln L, best of 15 scrambled controls, and acceptance flag (`>= 2` asteroids beating all scrambles).

## `outputs/shutter_from_pixels.csv`

Along-track pixel shutter test (12 scans: 1 development `SN3474` + 11 test scans).

- `middle_after_START_O_min, error_min, ln_l, ln_l_middle_minus_start`: best midpoint offset, uncertainty, total profile contrast, and middle-minus-start contrast.
- `ln_l_with_minus_without_second_exposure, ln_l_on_paths_beside`: gain from 10m trailing exposure after 20m pause, and four off-path control scores (+/-14 and +/-26 arcsec).

## `outputs/records_of_other_plates.csv`

24 suspect records of other plates organized by evidence tier (13 supplying replacement `start_ut`).

- `kind, record_belongs_to`: evidence class (`copied`, `exchanged, seen in the star motions`, `exchanged, seen in the star colours`) and proposed donor/partner.
- `refraction_chi2_with_own_record, refraction_chi2_with_the_other_record`: refraction chi2 under own vs partner record.
- `right_start_ut, right_start_from`: validated replacement start time and source (blank where timing stays open).

## `outputs/filters_checked.csv`

Effective colour term `k` on Xinglong 60/90 cm plates.

- `colour_term, error, four_quarters`: whole-plate and four-quarter slope `k` in `mag_plate = G + k (BP - RP)`.
- `stars_say, group`: anomalous effective colour direction (blank if consistent) and grouping.

## `outputs/years_from_star_motions.csv`

Plates whose Gaia DR2 proper-motion epoch disagrees with recorded date.

- `year_from_stars, error_years, explained_by`: proper-motion epoch, formal error, and explanation (blank for 13 unexplained plates).

## `outputs/pulsating_stars_curve.csv`

Full -720 to +720 min (289-step) mean-subtracted RR Lyrae ln L shift curves by observatory.

## `receipts/guide_example_100010654245248128.csv`

Programmatic extraction of all 8 rows and FITS SHA-256 from official user-guide source `100010654245248128.fits`.

## `receipts/inventory_reconciliation.csv`

Disposition of the 4 public keys reconciled into the 15,696-plate census plus literal photometric file `BJ8703SD2899001-B.fits` (exact-stem join: `15,679` common, `17` image-only, `1` photometry-only, `10,718` in batch; exposure-level join counting the demonstrated alias to `BJ87003SD2899001.out` once: `15,680` common, `16` image-only, `0` photometry-only, `10,719` in batch).

## `receipts/sd2899_source_crosswalk.csv`

Source-level proof of `12,114/12,114` identical Gaia DR2 IDs and `(RA, Dec, X, Y, mag)` rows between literal photometric file `BJ8703SD2899001-B.fits` and image file `BJ87003SD2899001.out`, recording both the short-key FITS warning status and both join totals (`15,679` / `10,718` exact-stem vs `15,680` / `10,719` exposure+alias).

## `receipts/t1930_horizons_check.csv`

Live JPL Horizons `CENTER=330@399` field check for `(171) Ophelia` and `(598) Octavia` on `ZT5711T1930001` (`67.76` & `69.05 deg` mismatch) vs `ZT5911T1930001` (`0.91` & `0.79 deg` in-field).

## `receipts/header_normalization_log.csv`

2,014 reconciled header cells across 1,025 plates restored from 1,158 live China-VO FITS primary headers.

## `receipts/gaia_colour_columns.csv`

8-star cross-check of archive `.out` `phot_r_mean_mag`/`phot_b_mean_mag` (DR2) against live Gaia DR3 BP/RP via VizieR `I/355`.

## `receipts/pages.csv, receipts/searches.csv`

Dated live Gate V0 page digests and API/web search receipts.

## `data/plates.csv`

Reconciled archive header table for all 15,696 public plates.

## `data/squeeze.csv, data/star_years.csv, data/star_colours.csv`

Precomputed shear, proper-motion epoch, and colour-term tables with star-list SHA-256 digests.

## `data/published_positions.csv, data/horizons_places.csv`

15,811 candidate MPC plate-position associations and topocentric JPL Horizons checks (including station `324` Shaho for `62P`).

## `data/trail_sources.csv, data/strips.npz, data/minute_test/, data/image_test/, data/star_lists/`

Saved scan spot tables, pixel strips, blind-search inputs, and 164 replay star lists.

## `data/envelopes.csv`

Envelope transcription log with JPEG SHA-256 digests and corrected blinding labels.

## `data/photometric_release.csv, data/pulsating/`

15,680-plate photometric release index and RR Lyrae star/point tables.
